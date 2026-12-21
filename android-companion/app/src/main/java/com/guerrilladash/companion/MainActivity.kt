package com.guerrilladash.companion

import android.app.Activity
import android.content.Intent
import android.media.MediaCodecList
import android.net.Uri
import android.os.Bundle
import android.view.Gravity
import android.widget.*
import android.graphics.Color
import android.graphics.Typeface

class MainActivity : Activity() {
    private val prefs by lazy { getSharedPreferences("dash_settings", MODE_PRIVATE) }
    private lateinit var codecStatus: TextView

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        window.statusBarColor = Color.rgb(8, 14, 20)
        window.navigationBarColor = Color.rgb(8, 14, 20)
        val root = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            setPadding(dp(20), dp(24), dp(20), dp(24))
            setBackgroundColor(Color.rgb(8, 14, 20))
        }
        val scroll = ScrollView(this).apply { addView(root) }
        fun text(s: String, size: Float, color: Int, bold: Boolean = false) = TextView(this).apply {
            text=s; textSize=size; setTextColor(color)
            if (bold) typeface=Typeface.DEFAULT_BOLD
            setPadding(0, dp(7), 0, dp(7))
        }
        fun button(s: String, action: () -> Unit) = Button(this).apply {
            text=s; isAllCaps=false; setOnClickListener { action() }
        }
        root.addView(text("GUERRILLA DASH", 27f, Color.WHITE, true))
        root.addView(text("TRIPPER COMPANION  •  DEVELOPMENT BUILD", 11f, Color.rgb(61,205,230), true))
        root.addView(text("NAVIGATION", 16f, Color.WHITE, true))
        root.addView(text("Open Google Maps to choose a destination. Turn-by-turn map projection to the Tripper is not connected yet.", 14f, Color.LTGRAY))
        root.addView(button("OPEN GOOGLE MAPS") {
            val i=Intent(Intent.ACTION_VIEW, Uri.parse("google.navigation:q="))
            i.setPackage("com.google.android.apps.maps")
            runCatching { startActivity(i) }.onFailure {
                startActivity(Intent(Intent.ACTION_VIEW, Uri.parse("https://maps.google.com")))
            }
        }, LinearLayout.LayoutParams(-1, dp(52)))

        root.addView(text("VIDEO CODEC", 16f, Color.WHITE, true).apply { setPadding(0, dp(22), 0, dp(4)) })
        root.addView(text("Choose the encoder format for the future Tripper stream. H.264 is the compatible default; H.265 is experimental and will only work if the receiver and HEVC RTP path support it.", 14f, Color.LTGRAY))
        val group=RadioGroup(this).apply { orientation=RadioGroup.VERTICAL }
        val h264=RadioButton(this).apply { id=1001; text="H.264 / AVC — Recommended"; setTextColor(Color.WHITE); textSize=15f }
        val h265=RadioButton(this).apply { id=1002; text="H.265 / HEVC — Experimental"; setTextColor(Color.WHITE); textSize=15f }
        group.addView(h264); group.addView(h265)
        group.check(if (prefs.getString("codec","H264")=="H265") 1002 else 1001)
        group.setOnCheckedChangeListener { _, id -> prefs.edit().putString("codec", if(id==1002) "H265" else "H264").apply(); updateCodecStatus() }
        root.addView(group)
        codecStatus=text("",13f,Color.rgb(61,205,230))
        root.addView(codecStatus)
        updateCodecStatus()

        root.addView(text("RIDE CONNECTION", 16f, Color.WHITE, true).apply { setPadding(0, dp(22), 0, dp(4)) })
        root.addView(text("Tripper: not connected",14f,Color.LTGRAY))
        root.addView(button("CHECK AVAILABLE VIDEO ENCODERS") { showEncoders() })
        root.addView(text("MEDIA & CALLS",16f,Color.WHITE,true).apply { setPadding(0,dp(22),0,dp(4)) })
        root.addView(text("Media session controls, caller details and call actions will be enabled after notification-listener and phone permissions are implemented. This build does not claim these controls are live.",14f,Color.LTGRAY))
        root.addView(button("OPEN NOTIFICATION ACCESS SETTINGS") {
            startActivity(Intent("android.settings.ACTION_NOTIFICATION_LISTENER_SETTINGS"))
        })
        root.addView(text("BACKGROUND / SCREEN-OFF STREAMING",16f,Color.WHITE,true).apply { setPadding(0,dp(22),0,dp(4)) })
        root.addView(text("The display-dimming workaround has been removed. A real screen-off stream requires the Tripper transport, RTP packetizer and foreground connection service; those are not yet integrated in this build.",14f,Color.LTGRAY))
        root.addView(text("Development milestone: native app foundation and codec preference. Not yet a functional Tripper projection app.",12f,Color.rgb(255,190,90),true).apply { setPadding(0,dp(22),0,dp(8)) })
        setContentView(scroll)
    }

    private fun updateCodecStatus() {
        val codec=prefs.getString("codec","H264") ?: "H264"
        val mime=if(codec=="H265") "video/hevc" else "video/avc"
        val found=MediaCodecList(MediaCodecList.REGULAR_CODECS).codecInfos
            .filter { it.isEncoder && it.supportedTypes.any { t -> t.equals(mime,true) } }
        codecStatus.text="$codec selected • ${found.size} matching encoder(s) detected on this phone. Receiver compatibility is not verified."
    }

    private fun showEncoders() {
        val infos=MediaCodecList(MediaCodecList.REGULAR_CODECS).codecInfos.filter { it.isEncoder }
        val lines=infos.joinToString("\n") { it.name + " — " + it.supportedTypes.joinToString() }
        android.app.AlertDialog.Builder(this).setTitle("Available encoders")
            .setMessage(if(lines.isBlank()) "No encoders reported" else lines)
            .setPositiveButton("Close", null).show()
    }
    private fun dp(v:Int)= (v*resources.displayMetrics.density).toInt()
}