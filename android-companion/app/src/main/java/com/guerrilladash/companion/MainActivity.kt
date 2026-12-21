package com.guerrilladash.companion

import android.Manifest
import android.app.Activity
import android.content.Intent
import android.net.Uri
import android.os.Build
import android.os.Bundle
import android.provider.Settings
import android.graphics.Color
import android.graphics.Typeface
import android.widget.Button
import android.widget.LinearLayout
import android.widget.ScrollView
import android.widget.TextView

class MainActivity : Activity() {
    private lateinit var status: TextView
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        window.statusBarColor = Color.rgb(9, 15, 20)
        window.navigationBarColor = Color.rgb(9, 15, 20)
        val page = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            setPadding(dp(22), dp(24), dp(22), dp(24))
            setBackgroundColor(Color.rgb(9, 15, 20))
        }
        val scroll = ScrollView(this).apply { addView(page) }
        fun heading(value: String, size: Float = 18f) = TextView(this).apply {
            text = value; textSize = size; setTextColor(Color.WHITE); typeface = Typeface.DEFAULT_BOLD
        }
        fun paragraph(value: String) = TextView(this).apply {
            text = value; textSize = 14f; setTextColor(Color.rgb(166,181,190))
            setPadding(0, dp(9), 0, dp(16)); setLineSpacing(dp(3).toFloat(), 1f)
        }
        page.addView(heading("GUERRILLA DASH", 26f))
        page.addView(TextView(this).apply {
            text = "TRIPPER COMPANION  •  VERSION 1.0"; textSize = 11f
            setTextColor(Color.rgb(66,205,232)); setPadding(0, dp(5), 0, dp(24))
        })
        page.addView(heading("RIDE DISPLAY MODE"))
        page.addView(paragraph("Keeps the phone display rendering while reducing its physical brightness to minimum. This is an experiment to see whether the official Royal Enfield casting session stays active when the screen would otherwise time out."))
        page.addView(Button(this).apply {
            text = "START RIDE DISPLAY MODE"; isAllCaps = false
            setOnClickListener { startRideMode() }
        }, LinearLayout.LayoutParams(-1, dp(56)))
        page.addView(Button(this).apply {
            text = "STOP & RESTORE DISPLAY"; isAllCaps = false
            setOnClickListener { stopRideMode() }
        }, LinearLayout.LayoutParams(-1, dp(52)))
        status = TextView(this).apply {
            textSize = 14f; setTextColor(Color.rgb(66,205,232))
            setPadding(0, dp(20), 0, dp(16)); text = "Status: not running"
        }
        page.addView(status)
        page.addView(heading("HOW TO USE", 16f))
        page.addView(paragraph("1. While stationary, connect the phone to the Tripper and start navigation in the official Royal Enfield app.\n\n2. Return here and tap START. Grant Modify system settings permission if requested.\n\n3. Switch back to the RE app. The phone panel should become very dim while remaining awake.\n\n4. Stop this mode after testing to restore your previous display settings."))
        page.addView(heading("IMPORTANT LIMITATIONS", 16f))
        page.addView(paragraph("This is not a true Android lock and does not disable touch. It cannot access or take over the RE app's private casting session. If the RE app itself stops its stream when the display dims, this companion cannot force it to continue. Accidental touches are possible. Never operate the phone while riding."))
        setContentView(scroll)
        refreshStatus()
        if (Build.VERSION.SDK_INT >= 33 && checkSelfPermission(Manifest.permission.POST_NOTIFICATIONS) != android.content.pm.PackageManager.PERMISSION_GRANTED) {
            requestPermissions(arrayOf(Manifest.permission.POST_NOTIFICATIONS), 41)
        }
    }
    private fun startRideMode() {
        if (!Settings.System.canWrite(this)) {
            startActivity(Intent(Settings.ACTION_MANAGE_WRITE_SETTINGS, Uri.parse("package:$packageName")))
            status.text = "Grant Modify system settings, then tap Start again."
            return
        }
        val i = Intent(this, RideModeService::class.java).setAction(RideModeService.ACTION_START)
        if (Build.VERSION.SDK_INT >= 26) startForegroundService(i) else startService(i)
        status.text = "Starting ride display mode…"
    }
    private fun stopRideMode() {
        stopService(Intent(this, RideModeService::class.java))
        status.text = "Stopped. Previous display settings restored."
    }
    private fun refreshStatus() {
        if (getSharedPreferences(RideModeService.PREFS, MODE_PRIVATE).getBoolean("active", false))
            status.text = "Status: ride display mode is active"
    }
    private fun dp(v: Int) = (v * resources.displayMetrics.density).toInt()
}
