/*
 * Copyright (c) Meta Platforms, Inc. and affiliates.
 * All rights reserved.
 *
 * This source code is licensed under the license found in the
 * LICENSE file in the root directory of this source tree.
 */

// CapturePreviewScreen - Shared preview/share for captures
//
// One preview surface for both photos (Stream.capturePhoto) and recorded videos. Captures aren't
// written straight to the gallery — Share hands the capture to the system share sheet (which
// includes "Save to Photos"), and Close discards it. The recorded video temp file is deleted by
// the caller (CameraViewModel.dismissCapturePreview) when this is dismissed.
//
// For photos this screen also lets you enroll the face into the roster: type a name and a
// description, then press the single Save button.

package com.meta.wearable.dat.externalsampleapps.cameraaccess.ui

import android.content.Context
import android.content.Intent
import android.graphics.Bitmap
import android.net.Uri
import android.os.SystemClock
import android.util.Log
import android.widget.MediaController
import android.widget.Toast
import android.widget.VideoView
import androidx.compose.foundation.Image
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.imePadding
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.Close
import androidx.compose.material.icons.filled.Share
import androidx.compose.material3.Button
import androidx.compose.material3.Checkbox
import androidx.compose.material3.Icon
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.OutlinedTextFieldDefaults
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.asImageBitmap
import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.platform.testTag
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.compose.ui.viewinterop.AndroidView
import androidx.compose.ui.window.Dialog
import androidx.compose.ui.window.DialogProperties
import androidx.core.content.FileProvider
import com.meta.wearable.dat.externalsampleapps.cameraaccess.R
import com.meta.wearable.dat.externalsampleapps.cameraaccess.camera.CapturePreview
import java.io.File
import java.io.FileOutputStream
import java.io.IOException

private const val TAG = "CapturePreviewScreen"

@Composable
fun CapturePreviewScreen(
    preview: CapturePreview,
    onDismiss: () -> Unit,
    modifier: Modifier = Modifier,
) {
    val context = LocalContext.current

    Dialog(
        onDismissRequest = onDismiss,
        properties = DialogProperties(usePlatformDefaultWidth = false),
    ) {
        Box(modifier = modifier.fillMaxSize().background(Color.Black.copy(alpha = 0.92f))) {
            // The whole content scrolls, so the Save button can never be pushed off-screen by the photo
            // or by the keyboard.
            Column(
                modifier =
                    Modifier.fillMaxSize()
                        .verticalScroll(rememberScrollState())
                        .imePadding()
                        .padding(start = 24.dp, end = 24.dp, top = 72.dp, bottom = 32.dp),
                horizontalAlignment = Alignment.CenterHorizontally,
                verticalArrangement = Arrangement.Top,
            ) {
                // Photo / video (shorter than before so the fields and Save button stay visible).
                Box(
                    modifier = Modifier.fillMaxWidth().height(300.dp).clip(RoundedCornerShape(12.dp)),
                    contentAlignment = Alignment.Center,
                ) {
                    when (preview) {
                        is CapturePreview.Photo ->
                            Image(
                                bitmap = preview.bitmap.asImageBitmap(),
                                contentDescription = stringResource(R.string.captured_photo),
                                modifier = Modifier.fillMaxSize(),
                                contentScale = ContentScale.Fit,
                            )
                        is CapturePreview.Video -> VideoPreview(uri = preview.uri)
                    }
                }

                val appContext = LocalContext.current
                var faceText by remember(preview) { mutableStateOf("") }
                var faceReady by remember(preview) { mutableStateOf(false) }
                var faceThumb by remember(preview) { mutableStateOf<android.graphics.Bitmap?>(null) }
                var useAsPhoto by remember(preview) { mutableStateOf(true) }
                var nameInput by remember(preview) { mutableStateOf("") }
                var descInput by remember(preview) { mutableStateOf("") }

                LaunchedEffect(preview) {
                    if (preview is CapturePreview.Photo) {
                        faceReady = false
                        FaceEmbedder.lastEmbedding = null
                        faceText = "Detecting..."
                        FaceDetectorHelper.detectFaces(
                            preview.bitmap,
                            onResult = { faces ->
                                if (faces.isEmpty()) {
                                    faceText = "0 face(s) found"
                                } else {
                                    try {
                                        val crop = FaceEmbedder.cropFace(preview.bitmap, faces[0])
                                        if (crop == null) {
                                            faceText = "Face too small to match"
                                        } else {
                                            val emb = FaceEmbedder.embed(appContext, crop)
                                            FaceEmbedder.lastEmbedding = emb
                                            faceThumb = RosterStore.makeThumbnail(preview.bitmap, faces[0])
                                            faceReady = true
                                            val (person, score) = RosterStore.match(appContext, emb)
                                            if (person != null) {
                                                DisplayHelper.show(person.name, person.description, person.bitmap)
                                            } else {
                                                DisplayHelper.clear()
                                            }
                                            faceText =
                                                if (person != null) {
                                                    "${person.name}\n${person.description}"
                                                } else {
                                                    "No match (best %.2f, roster: %d)"
                                                        .format(score, RosterStore.count(appContext))
                                                }
                                        }
                                    } catch (e: Exception) {
                                        faceText = "Embedding failed: ${e.message}"
                                    }
                                }
                            },
                            onError = { faceText = "Detection failed" },
                        )
                    } else {
                        faceText = ""
                    }
                }

                // Result of the match, centred and large, right under the photo.
                if (faceText.isNotEmpty()) {
                    Text(
                        text = faceText,
                        color = Color.White,
                        fontSize = 22.sp,
                        fontWeight = FontWeight.SemiBold,
                        textAlign = TextAlign.Center,
                        modifier = Modifier.fillMaxWidth().padding(top = 16.dp),
                    )
                }

                // Shows exactly the photo that Save will store (and send to the glasses lens).
                faceThumb?.let { t ->
                    Text(
                        text = "Photo that will be saved:",
                        color = Color.LightGray,
                        fontSize = 13.sp,
                        modifier = Modifier.padding(top = 12.dp),
                    )
                    Image(
                        bitmap = t.asImageBitmap(),
                        contentDescription = null,
                        modifier = Modifier.padding(top = 4.dp).size(96.dp).clip(RoundedCornerShape(12.dp)),
                    )
                }

                if (preview is CapturePreview.Photo) {
                    val fieldColors =
                        OutlinedTextFieldDefaults.colors(
                            focusedTextColor = Color.White,
                            unfocusedTextColor = Color.White,
                            focusedLabelColor = Color.White,
                            unfocusedLabelColor = Color.LightGray,
                        )
                    OutlinedTextField(
                        value = nameInput,
                        onValueChange = { nameInput = it },
                        label = { Text("Name") },
                        singleLine = true,
                        colors = fieldColors,
                        modifier = Modifier.fillMaxWidth().padding(top = 16.dp),
                    )
                    OutlinedTextField(
                        value = descInput,
                        onValueChange = { descInput = it },
                        label = { Text("Description") },
                        singleLine = true,
                        colors = fieldColors,
                        modifier = Modifier.fillMaxWidth().padding(top = 8.dp),
                    )
                    Text(
                        text = "Only enroll people who have agreed to it.",
                        color = Color.LightGray,
                        fontSize = 13.sp,
                        modifier = Modifier.padding(top = 8.dp),
                    )

                    // Choose whether this photo becomes the one shown on the glasses for this person.
                    Row(
                        verticalAlignment = Alignment.CenterVertically,
                        modifier = Modifier.fillMaxWidth().padding(top = 8.dp),
                    ) {
                        Checkbox(checked = useAsPhoto, onCheckedChange = { useAsPhoto = it })
                        Text(
                            text = "Use this photo as the display photo",
                            color = Color.White,
                            fontSize = 14.sp,
                        )
                    }

                    // One button: saves the face + name + description to the roster and closes this screen.
                    Button(
                        onClick = {
                            val emb = FaceEmbedder.lastEmbedding
                            if (emb != null && nameInput.isNotBlank()) {
                                val thumb = faceThumb
                                RosterStore.enroll(
                                    appContext, nameInput.trim(), descInput.trim(), emb, thumb,
                                    replacePhoto = useAsPhoto,
                                )
                                Toast.makeText(appContext, "Saved ${nameInput.trim()}", Toast.LENGTH_SHORT)
                                    .show()
                                onDismiss()
                            } else {
                                Toast.makeText(appContext, "Need a face and a name", Toast.LENGTH_SHORT).show()
                            }
                        },
                        enabled = faceReady && nameInput.isNotBlank(),
                        modifier = Modifier.fillMaxWidth().padding(top = 16.dp).testTag("save_face_button"),
                    ) {
                        Text("Save")
                    }
                }

                // Share (secondary action).
                Column(
                    modifier = Modifier.padding(top = 28.dp),
                    horizontalAlignment = Alignment.CenterHorizontally,
                    verticalArrangement = Arrangement.spacedBy(8.dp),
                ) {
                    CircleButton(
                        onClick = { shareCapture(context, preview) },
                        modifier = Modifier.size(52.dp).testTag("share_button"),
                    ) {
                        Icon(
                            imageVector = Icons.Filled.Share,
                            contentDescription = stringResource(R.string.share),
                            tint = Color.Black,
                        )
                    }
                    Text(text = stringResource(R.string.share), color = Color.White)
                }
            }

            CircleButton(
                onClick = onDismiss,
                modifier =
                    Modifier.align(Alignment.TopEnd)
                        .padding(20.dp)
                        .size(44.dp)
                        .testTag("close_preview_button"),
            ) {
                Icon(
                    imageVector = Icons.Filled.Close,
                    contentDescription = stringResource(R.string.close_preview),
                    tint = Color.Black,
                )
            }
        }
    }
}

@Composable
private fun VideoPreview(uri: Uri, modifier: Modifier = Modifier) {
    AndroidView(
        modifier = modifier.fillMaxSize(),
        factory = { context ->
            VideoView(context).apply {
                val controller = MediaController(context)
                controller.setAnchorView(this)
                setMediaController(controller)
                setVideoURI(uri)
                setOnPreparedListener { start() }
            }
        },
        onRelease = { videoView -> videoView.stopPlayback() },
    )
}

private fun shareCapture(context: Context, preview: CapturePreview) {
    val uri: Uri?
    val mimeType: String
    when (preview) {
        is CapturePreview.Photo -> {
            uri = savePhotoToCache(context, preview.bitmap)
            mimeType = "image/png"
        }
        is CapturePreview.Video -> {
            uri = preview.uri
            mimeType = "video/mp4"
        }
    }
    if (uri == null) return

    val sendIntent =
        Intent(Intent.ACTION_SEND).apply {
            type = mimeType
            putExtra(Intent.EXTRA_STREAM, uri)
            addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION)
        }
    val chooser =
        Intent.createChooser(sendIntent, context.getString(R.string.share)).apply {
            addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)
        }
    context.startActivity(chooser)
}

private fun savePhotoToCache(context: Context, bitmap: Bitmap): Uri? {
    return try {
        val imagesFolder = File(context.cacheDir, "images").apply { mkdirs() }
        // Unique per share so a rapid second share can't overwrite a file a previous receiver is still
        // reading through its content URI.
        val file = File(imagesFolder, "shared_image_${SystemClock.elapsedRealtime()}.png")
        FileOutputStream(file).use { output -> bitmap.compress(Bitmap.CompressFormat.PNG, 90, output) }
        FileProvider.getUriForFile(context, "${context.packageName}.fileprovider", file)
    } catch (e: IOException) {
        Log.e(TAG, "Failed to write photo for sharing", e)
        null
    }
}