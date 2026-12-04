package com.meta.wearable.dat.externalsampleapps.cameraaccess.ui

import android.content.Context
import android.graphics.Bitmap
import android.os.Handler
import android.os.Looper
import android.os.SystemClock
import android.util.Log
import android.view.PixelCopy
import android.view.Surface
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.setValue
import kotlin.coroutines.resume
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.currentCoroutineContext
import kotlinx.coroutines.delay
import kotlinx.coroutines.isActive
import kotlinx.coroutines.suspendCancellableCoroutine
import kotlinx.coroutines.withContext

object LiveRecognizer {
    // Same person must be seen this many frames in a row before the name is shown.
    // Lower = faster but a bit less safe. (Was 3.)
    private const val STREAK_NEEDED = 2

    // Short pause between frames. The real pace is set by how long detection + matching take.
    // (Was 500 ms.)
    private const val LOOP_DELAY_MS = 100L

    var text by mutableStateOf("")
    private val handler = Handler(Looper.getMainLooper())

    // Copies the current video frame into [bmp] (reused every time, so no new bitmap per frame).
    private suspend fun grab(surface: Surface, bmp: Bitmap): Boolean =
        suspendCancellableCoroutine { cont ->
            try {
                PixelCopy.request(surface, bmp, { result ->
                    if (cont.isActive) {
                        cont.resume(result == PixelCopy.SUCCESS)
                    }
                }, handler)
            } catch (e: Exception) {
                if (cont.isActive) cont.resume(false)
            }
        }

    private suspend fun faces(bmp: Bitmap) =
        suspendCancellableCoroutine<List<android.graphics.Rect>> { cont ->
            FaceDetectorHelper.detectFaces(
                bmp,
                onResult = { if (cont.isActive) cont.resume(it) },
                onError = { if (cont.isActive) cont.resume(emptyList()) }
            )
        }

    suspend fun run(context: Context, surface: Surface, viewW: Int, viewH: Int) {
        if (viewW <= 0 || viewH <= 0) return
        // The glasses' stream is only about 504 px wide, so 512 loses nothing and is faster than 640.
        val bw = 512
        val bh = (bw.toFloat() * viewH / viewW).toInt().coerceAtLeast(1)
        // Load the face model once up front, off the main thread.
        withContext(Dispatchers.Default) {
            try {
                FaceEmbedder.warmUp(context)
            } catch (e: Exception) {
                Log.w("RecogTiming", "warmUp failed: ${e.message}")
            }
        }
        val bmp = Bitmap.createBitmap(bw, bh, Bitmap.Config.ARGB_8888)
        var failures = 0
        var candidate: String? = null
        var streak = 0
        var shownAt = 0L
        // Person whose name was just cleared. Not shown again until their face leaves the frame.
        var dismissedName: String? = null

        while (currentCoroutineContext().isActive && surface.isValid) {
            // Recognition is off: do nothing.
            if (!RecognitionControl.active) {
                candidate = null
                streak = 0
                shownAt = 0L
                dismissedName = null
                text = ""
                delay(300)
                continue
            }

            // A name is on the lens: leave it there, then clear it and keep scanning.
            if (shownAt != 0L) {
                if (System.currentTimeMillis() - shownAt >= RecognitionControl.SHOW_NAME_MS) {
                    dismissedName = candidate
                    shownAt = 0L
                    streak = 0
                    DisplayHelper.clear()
                    text = ""
                } else {
                    delay(LOOP_DELAY_MS)
                    continue
                }
            }

            try {
                val t0 = SystemClock.elapsedRealtime()
                val grabbed = grab(surface, bmp)
                val t1 = SystemClock.elapsedRealtime()
                if (!grabbed) {
                    // A failed frame breaks consecutiveness; never reuse an earlier candidate.
                    candidate = null
                    streak = 0
                    failures++
                    if (failures >= 3) text = "Frame copy failed"
                } else {
                    failures = 0
                    val found = faces(bmp)
                    val t2 = SystemClock.elapsedRealtime()
                    val biggest = found.maxByOrNull { it.width() * it.height() }
                    if (biggest == null) {
                        // Nobody in view: forget the last person so they can be recognized again.
                        candidate = null
                        streak = 0
                        dismissedName = null
                        DisplayHelper.clear()
                        text = ""
                    } else {
                        // Heavy work (crop + embedding + roster match) runs off the main thread.
                        val result =
                            withContext(Dispatchers.Default) {
                                val crop = FaceEmbedder.cropFace(bmp, biggest)
                                if (crop == null) null
                                else RosterStore.match(context, FaceEmbedder.embed(context, crop))
                            }
                        val t3 = SystemClock.elapsedRealtime()
                        Log.d(
                            "RecogTiming",
                            "grab=${t1 - t0}ms detect=${t2 - t1}ms embed+match=${t3 - t2}ms total=${t3 - t0}ms"
                        )
                        if (result == null) {
                            // A rejected crop must also break the confirmation streak.
                            candidate = null
                            streak = 0
                            DisplayHelper.clear()
                            text = "Face too small"
                        } else {
                            val (person, score) = result
                            val name = person?.name
                            if (person != null && name == dismissedName) {
                                // Same person still standing there after the name was cleared.
                                text = ""
                            } else {
                                if (name != null && name == candidate) streak++
                                else {
                                    candidate = name
                                    streak = 1
                                }
                                if (person != null && streak >= STREAK_NEEDED) {
                                    DisplayHelper.show(person.name, person.description, person.bitmap)
                                    shownAt = System.currentTimeMillis()
                                    text = "${person.name}\n${person.description}"
                                } else if (person == null) {
                                    DisplayHelper.clear()
                                    text = "Unknown (best %.2f)".format(score)
                                } else {
                                    text = "Checking..."
                                }
                            }
                        }
                    }
                }
            } catch (e: Exception) {
                text = "Error: ${e.message}"
            }
            delay(LOOP_DELAY_MS)
        }
        text = ""
    }
}