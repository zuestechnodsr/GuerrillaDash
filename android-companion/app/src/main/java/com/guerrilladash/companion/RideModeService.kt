package com.guerrilladash.companion

import android.app.Notification
import android.app.NotificationChannel
import android.app.NotificationManager
import android.app.PendingIntent
import android.app.Service
import android.content.Context
import android.content.Intent
import android.os.Build
import android.os.IBinder
import android.os.PowerManager
import android.provider.Settings

class RideModeService : Service() {
    private var wakeLock: PowerManager.WakeLock? = null
    override fun onBind(intent: Intent?): IBinder? = null
    override fun onStartCommand(intent: Intent?, flags: Int, startId: Int): Int {
        if (intent?.action == ACTION_STOP) {
            restoreSettings(); stopForeground(STOP_FOREGROUND_REMOVE); stopSelf()
            return START_NOT_STICKY
        }
        createChannel()
        startForeground(NOTIFICATION_ID, buildNotification())
        if (!Settings.System.canWrite(this)) { stopSelf(); return START_NOT_STICKY }
        saveOriginalSettingsIfNeeded()
        applyDimMode()
        acquireDimWakeLock()
        getSharedPreferences(PREFS, MODE_PRIVATE).edit().putBoolean("active", true).apply()
        return START_STICKY
    }
    private fun saveOriginalSettingsIfNeeded() {
        val p = getSharedPreferences(PREFS, MODE_PRIVATE)
        if (p.getBoolean("saved", false)) return
        p.edit()
            .putInt("brightness", Settings.System.getInt(contentResolver, Settings.System.SCREEN_BRIGHTNESS, 128))
            .putInt("brightnessMode", Settings.System.getInt(contentResolver, Settings.System.SCREEN_BRIGHTNESS_MODE, Settings.System.SCREEN_BRIGHTNESS_MODE_AUTOMATIC))
            .putInt("timeout", Settings.System.getInt(contentResolver, Settings.System.SCREEN_OFF_TIMEOUT, 60000))
            .putBoolean("saved", true).apply()
    }
    private fun applyDimMode() {
        Settings.System.putInt(contentResolver, Settings.System.SCREEN_BRIGHTNESS_MODE, Settings.System.SCREEN_BRIGHTNESS_MODE_MANUAL)
        Settings.System.putInt(contentResolver, Settings.System.SCREEN_BRIGHTNESS, 1)
        Settings.System.putInt(contentResolver, Settings.System.SCREEN_OFF_TIMEOUT, 86400000)
    }
    @Suppress("DEPRECATION")
    private fun acquireDimWakeLock() {
        if (wakeLock?.isHeld == true) return
        val pm = getSystemService(Context.POWER_SERVICE) as PowerManager
        wakeLock = pm.newWakeLock(PowerManager.SCREEN_DIM_WAKE_LOCK or PowerManager.ACQUIRE_CAUSES_WAKEUP, "GuerrillaDash:RideDisplay").apply {
            setReferenceCounted(false); acquire()
        }
    }
    private fun restoreSettings() {
        val p = getSharedPreferences(PREFS, MODE_PRIVATE)
        if (p.getBoolean("saved", false) && Settings.System.canWrite(this)) runCatching {
            Settings.System.putInt(contentResolver, Settings.System.SCREEN_BRIGHTNESS, p.getInt("brightness", 128))
            Settings.System.putInt(contentResolver, Settings.System.SCREEN_BRIGHTNESS_MODE, p.getInt("brightnessMode", Settings.System.SCREEN_BRIGHTNESS_MODE_AUTOMATIC))
            Settings.System.putInt(contentResolver, Settings.System.SCREEN_OFF_TIMEOUT, p.getInt("timeout", 60000))
        }
        p.edit().putBoolean("active", false).putBoolean("saved", false).apply()
        runCatching { if (wakeLock?.isHeld == true) wakeLock?.release() }; wakeLock = null
    }
    private fun createChannel() {
        if (Build.VERSION.SDK_INT >= 26) {
            val channel = NotificationChannel(CHANNEL_ID, "Ride display mode", NotificationManager.IMPORTANCE_LOW)
            getSystemService(NotificationManager::class.java).createNotificationChannel(channel)
        }
    }
    private fun buildNotification(): Notification {
        val open = PendingIntent.getActivity(this, 1, Intent(this, MainActivity::class.java), PendingIntent.FLAG_UPDATE_CURRENT or PendingIntent.FLAG_IMMUTABLE)
        val stop = PendingIntent.getService(this, 2, Intent(this, RideModeService::class.java).setAction(ACTION_STOP), PendingIntent.FLAG_UPDATE_CURRENT or PendingIntent.FLAG_IMMUTABLE)
        val b = if (Build.VERSION.SDK_INT >= 26) Notification.Builder(this, CHANNEL_ID) else Notification.Builder(this)
        return b.setSmallIcon(android.R.drawable.ic_lock_idle_lock)
            .setContentTitle("Guerrilla Dash ride mode active")
            .setContentText("Display dimmed. Tap Stop to restore settings.")
            .setContentIntent(open).setOngoing(true)
            .addAction(android.R.drawable.ic_menu_close_clear_cancel, "Stop & restore", stop).build()
    }
    override fun onDestroy() { restoreSettings(); super.onDestroy() }
    companion object {
        const val ACTION_START = "com.guerrilladash.companion.START"
        const val ACTION_STOP = "com.guerrilladash.companion.STOP"
        const val PREFS = "ride_mode_settings"
        private const val CHANNEL_ID = "ride_display"
        private const val NOTIFICATION_ID = 7104
    }
}
