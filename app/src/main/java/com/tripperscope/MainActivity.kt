package com.tripperscope

import android.Manifest
import android.app.Activity
import android.content.Intent
import android.content.pm.PackageManager
import android.net.ConnectivityManager
import android.net.NetworkCapabilities
import android.net.wifi.WifiManager
import android.os.BatteryManager
import android.os.Build
import android.os.Bundle
import android.os.PowerManager
import android.widget.Button
import android.widget.LinearLayout
import android.widget.ScrollView
import android.widget.TextView
import androidx.core.content.FileProvider
import org.json.JSONObject
import java.io.File
import java.text.SimpleDateFormat
import java.util.Date
import java.util.Locale
import java.util.zip.ZipEntry
import java.util.zip.ZipOutputStream

class MainActivity : Activity() {
    private lateinit var output: TextView
    private lateinit var status: TextView
    private var latest: JSONObject? = null
    private val events = mutableListOf<String>()

    private fun stamp() = SimpleDateFormat("yyyy-MM-dd'T'HH:mm:ss.SSSXXX", Locale.US).format(Date())

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        try {
            val root = LinearLayout(this).apply {
                orientation = LinearLayout.VERTICAL
                setPadding(24, 24, 24, 20)
                setBackgroundColor(0xFF101820.toInt())
            }
            root.addView(TextView(this).apply {
                text = "TRIPPERSCOPE"
                textSize = 25f
                setTextColor(0xFF66E0D0.toInt())
            })
            status = TextView(this).apply {
                text = "READY • PASSIVE MODE"
                setTextColor(0xFFB9C7D0.toInt())
                setPadding(0, 10, 0, 14)
            }
            root.addView(status)
            root.addView(TextView(this).apply {
                text = "Read-only phone and bike Wi-Fi diagnostics. No VPN capture, packet injection or interference with REAutoShare."
                setTextColor(0xFFE6EDF3.toInt())
            })
            root.addView(makeButton("RUN PASSIVE CHECK") { collect(false) })
            root.addView(makeButton("RUN STANDALONE CHECK") { collect(true) })
            root.addView(makeButton("EXPORT REPORT ZIP") { exportReport() })
            output = TextView(this).apply {
                text = "App ready. Connect to the bike Wi-Fi, then tap RUN PASSIVE CHECK."
                textSize = 12f
                setTextColor(0xFFB9C7D0.toInt())
                setPadding(0, 14, 0, 14)
            }
            root.addView(ScrollView(this).apply { addView(output) },
                LinearLayout.LayoutParams(-1, 0, 1f))
            setContentView(root)
        } catch (e: Exception) {
            showError("Startup", e)
        }
    }

    private fun makeButton(label: String, action: () -> Unit) =
        Button(this).apply {
            text = label
            setOnClickListener {
                try { action() } catch (e: Exception) { showError(label, e) }
            }
        }

    private fun collect(standalone: Boolean) {
        status.text = "COLLECTING…"
        val d = JSONObject()
            .put("app", "TripperScope")
            .put("version", "1.0.1")
            .put("timestamp", stamp())
            .put("mode", if (standalone) "standalone" else "passive")
        d.put("device", JSONObject()
            .put("manufacturer", Build.MANUFACTURER)
            .put("model", Build.MODEL)
            .put("android", Build.VERSION.RELEASE)
            .put("sdk", Build.VERSION.SDK_INT))

        val battery = JSONObject()
        try {
            val bm = getSystemService(BATTERY_SERVICE) as BatteryManager
            battery.put("percent", bm.getIntProperty(BatteryManager.BATTERY_PROPERTY_CAPACITY))
            battery.put("status", bm.getIntProperty(BatteryManager.BATTERY_PROPERTY_STATUS))
        } catch (e: Exception) {
            battery.put("error", e.javaClass.simpleName + ": " + (e.message ?: ""))
        }
        try {
            val pm = getSystemService(POWER_SERVICE) as PowerManager
            battery.put("batterySaver", pm.isPowerSaveMode)
            if (Build.VERSION.SDK_INT >= 29) battery.put("thermalStatus", pm.currentThermalStatus)
        } catch (e: Exception) {
            battery.put("powerInfoError", e.javaClass.simpleName)
        }
        d.put("battery", battery)

        val net = JSONObject()
        try {
            val cm = getSystemService(CONNECTIVITY_SERVICE) as ConnectivityManager
            val n = cm.activeNetwork
            val caps = if (n != null) cm.getNetworkCapabilities(n) else null
            val lp = if (n != null) cm.getLinkProperties(n) else null
            net.put("hasNetwork", n != null)
            net.put("wifiTransport", caps?.hasTransport(NetworkCapabilities.TRANSPORT_WIFI) ?: false)
            net.put("validatedInternet", caps?.hasCapability(NetworkCapabilities.NET_CAPABILITY_VALIDATED) ?: false)
            net.put("interface", lp?.interfaceName ?: JSONObject.NULL)
            net.put("addresses", lp?.linkAddresses?.map { it.address.hostAddress } ?: emptyList<String>())
            net.put("routes", lp?.routes?.map { it.destination.toString() + " via " + (it.gateway?.hostAddress ?: "direct") } ?: emptyList<String>())
            net.put("dns", lp?.dnsServers?.map { it.hostAddress } ?: emptyList<String>())

            if (caps?.hasTransport(NetworkCapabilities.TRANSPORT_WIFI) == true) {
                try {
                    val hasLocation = checkSelfPermission(Manifest.permission.ACCESS_FINE_LOCATION) == PackageManager.PERMISSION_GRANTED
                    if (hasLocation) {
                        val wi = (applicationContext.getSystemService(WIFI_SERVICE) as WifiManager).connectionInfo
                        net.put("ssid", wi.ssid ?: JSONObject.NULL)
                        net.put("bssid", wi.bssid ?: JSONObject.NULL)
                        net.put("rssiDbm", wi.rssi)
                        net.put("linkSpeedMbps", wi.linkSpeed)
                        net.put("frequencyMHz", wi.frequency)
                    } else {
                        net.put("wifiDetails", "Skipped: location permission not granted; no permission prompt required.")
                    }
                } catch (e: Exception) {
                    net.put("wifiDetailsError", e.javaClass.simpleName + ": " + (e.message ?: ""))
                }
            }
        } catch (e: Exception) {
            net.put("networkError", e.javaClass.simpleName + ": " + (e.message ?: ""))
        }
        d.put("network", net)
        d.put("remoteUdpPortTests", "NOT_RUN: no unknown protocol payloads are sent.")
        d.put("safety", "No VPN capture, packet injection or binding to bike ports 2000/5000.")

        latest = d
        events.add(stamp() + " collected " + if (standalone) "standalone" else "passive")
        status.text = "REPORT UPDATED • " + if (standalone) "STANDALONE" else "PASSIVE"
        output.text = d.toString(2)
    }

    private fun exportReport() {
        val report = latest
        if (report == null) {
            status.text = "RUN A CHECK BEFORE EXPORT"
            output.text = "Tap RUN PASSIVE CHECK first. No report has been collected yet."
            return
        }
        val dir = File(cacheDir, "reports").apply { mkdirs() }
        val file = File(dir, "TripperScope-" + SimpleDateFormat("yyyyMMdd-HHmmss", Locale.US).format(Date()) + ".zip")
        ZipOutputStream(file.outputStream()).use { zip ->
            zip.putNextEntry(ZipEntry("report.json"))
            zip.write(report.toString(2).toByteArray())
            zip.closeEntry()
            zip.putNextEntry(ZipEntry("events.txt"))
            zip.write(events.joinToString("\n").toByteArray())
            zip.closeEntry()
            zip.putNextEntry(ZipEntry("README.txt"))
            zip.write("Read-only diagnostic snapshot. No packet capture or injection. UDP reachability is not guessed.\n".toByteArray())
            zip.closeEntry()
        }
        val uri = FileProvider.getUriForFile(this, "com.tripperscope.files", file)
        val send = Intent(Intent.ACTION_SEND).apply {
            type = "application/zip"
            putExtra(Intent.EXTRA_STREAM, uri)
            addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION)
        }
        startActivity(Intent.createChooser(send, "Share TripperScope report"))
    }

    private fun showError(where: String, error: Exception) {
        val detail = where + " failed: " + error.javaClass.name + "\n" + (error.message ?: "No message")
        if (::status.isInitialized) status.text = "ERROR • " + where
        if (::output.isInitialized) output.text = detail
        android.util.Log.e("TripperScope", detail, error)
    }
}
