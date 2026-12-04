package com.meta.wearable.dat.externalsampleapps.cameraaccess.ui

import android.content.Context
import android.graphics.Bitmap
import android.graphics.BitmapFactory
import android.graphics.Rect
import android.util.Base64
import java.io.ByteArrayOutputStream
import org.json.JSONArray
import org.json.JSONObject

object RosterStore {
    class Person(
        val name: String,
        val description: String,
        val embeddings: MutableList<FloatArray>,
        // Small face thumbnail (JPEG, base64). Stored inside the same encrypted roster data.
        var photoB64: String? = null,
    ) {
        private var cached: Bitmap? = null
        private var cachedFrom: String? = null

        /** Decoded thumbnail, or null if this person has no photo. Decoded once and kept. */
        val bitmap: Bitmap?
            get() {
                val b64 = photoB64 ?: return null
                if (cached == null || cachedFrom != b64) {
                    cached =
                        try {
                            val bytes = Base64.decode(b64, Base64.NO_WRAP)
                            BitmapFactory.decodeByteArray(bytes, 0, bytes.size)
                        } catch (e: Exception) {
                            null
                        }
                    cachedFrom = b64
                }
                return cached
            }
    }

    // Provisional operating threshold inherited from the prototype.
    // The CP4 policy study tests sensitivity; it does not calibrate real face distributions.
    var threshold = 0.60f

    private val people = mutableListOf<Person>()
    private var loaded = false

    private fun load(context: Context) {
        if (loaded) return
        loaded = true
        val stored = context.getSharedPreferences("roster", Context.MODE_PRIVATE)
            .getString("data", null) ?: return
        val raw = try { RosterCrypto.decrypt(stored) } catch (e: Exception) { stored }
        val arr = try { JSONArray(raw) } catch (e: Exception) { return }
        for (i in 0 until arr.length()) {
            val o = arr.getJSONObject(i)
            val embs = mutableListOf<FloatArray>()
            val ea = o.getJSONArray("embeddings")
            for (j in 0 until ea.length()) {
                val v = ea.getJSONArray(j)
                embs.add(FloatArray(v.length()) { k -> v.getDouble(k).toFloat() })
            }
            val photo = o.optString("photo", "").ifEmpty { null }
            people.add(Person(o.getString("name"), o.getString("description"), embs, photo))
        }
    }

    private fun save(context: Context) {
        val arr = JSONArray()
        for (p in people) {
            val o = JSONObject()
            o.put("name", p.name)
            o.put("description", p.description)
            p.photoB64?.let { o.put("photo", it) }
            val ea = JSONArray()
            for (e in p.embeddings) {
                val v = JSONArray()
                for (x in e) v.put(x.toDouble())
                ea.put(v)
            }
            o.put("embeddings", ea)
            arr.put(o)
        }
        context.getSharedPreferences("roster", Context.MODE_PRIVATE)
            .edit().putString("data", RosterCrypto.encrypt(arr.toString())).apply()
    }

    /**
     * Builds a small square face thumbnail (about 200x200) from [src], around the [face] rectangle.
     * Returns null if the rectangle is unusable.
     */
    fun makeThumbnail(src: Bitmap, face: Rect, size: Int = 200): Bitmap? {
        return try {
            val margin = (maxOf(face.width(), face.height()) * 0.35f).toInt()
            val left = (face.left - margin).coerceAtLeast(0)
            val top = (face.top - margin).coerceAtLeast(0)
            val right = (face.right + margin).coerceAtMost(src.width)
            val bottom = (face.bottom + margin).coerceAtMost(src.height)
            val w = right - left
            val h = bottom - top
            if (w <= 0 || h <= 0) return null
            val side = minOf(w, h)
            val square = Bitmap.createBitmap(src, left + (w - side) / 2, top + (h - side) / 2, side, side)
            Bitmap.createScaledBitmap(square, size, size, true)
        } catch (e: Exception) {
            null
        }
    }

    private fun encodePhoto(photo: Bitmap): String {
        val out = ByteArrayOutputStream()
        photo.compress(Bitmap.CompressFormat.JPEG, 75, out)
        return Base64.encodeToString(out.toByteArray(), Base64.NO_WRAP)
    }

    /** [photo] is optional: pass the thumbnail from makeThumbnail() to store it with the person. */
    fun enroll(
        context: Context,
        name: String,
        description: String,
        emb: FloatArray,
        photo: Bitmap? = null,
        // For a person who is already in the roster: only replace their display photo if true.
        replacePhoto: Boolean = true,
    ) {
        load(context)
        val existing = people.firstOrNull { it.name.equals(name, ignoreCase = true) }
        if (existing != null) {
            existing.embeddings.add(emb)
            if (photo != null && (replacePhoto || existing.photoB64 == null)) {
                existing.photoB64 = encodePhoto(photo)
            }
        } else {
            people.add(
                Person(name, description, mutableListOf(emb), photo?.let { encodePhoto(it) })
            )
        }
        save(context)
    }

    fun count(context: Context): Int { load(context); return people.size }

    fun clear(context: Context) {
        people.clear()
        save(context)
    }
    fun all(context: Context): List<Person> {
        load(context)
        return people.toList()
    }

    fun delete(context: Context, name: String) {
        load(context)
        people.removeAll { it.name.equals(name, ignoreCase = true) }
        save(context)
    }
    /** Returns (person or null if below threshold, best score). */
    fun match(context: Context, emb: FloatArray): Pair<Person?, Float> {
        load(context)
        var best: Person? = null
        var bestScore = -1f
        for (p in people) for (e in p.embeddings) {
            if (e.size != emb.size) continue
            val s = FaceEmbedder.similarity(e, emb)
            if (s > bestScore) { bestScore = s; best = p }
        }
        return if (best != null && bestScore >= threshold) Pair(best, bestScore)
        else Pair(null, bestScore)
    }
}
