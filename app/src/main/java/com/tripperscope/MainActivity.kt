package com.tripperscope
import android.Manifest
import android.app.Activity
import android.content.*
import android.content.pm.PackageManager
import android.net.ConnectivityManager
import android.net.NetworkCapabilities
import android.net.wifi.WifiManager
import android.os.*
import android.widget.*
import androidx.core.content.FileProvider
import org.json.JSONObject
import java.io.File
import java.text.SimpleDateFormat
import java.util.*
import java.util.zip.ZipEntry
import java.util.zip.ZipOutputStream
class MainActivity:Activity(){
 private lateinit var output:TextView; private lateinit var status:TextView; private lateinit var latest:JSONObject
 private val events=mutableListOf<String>()
 private fun stamp()=SimpleDateFormat("yyyy-MM-dd'T'HH:mm:ss.SSSXXX",Locale.US).format(Date())
 override fun onCreate(savedInstanceState:Bundle?){super.onCreate(savedInstanceState)
  val root=LinearLayout(this).apply{orientation=LinearLayout.VERTICAL;setPadding(24,24,24,20);setBackgroundColor(0xFF101820.toInt())}
  root.addView(TextView(this).apply{text="TRIPPERSCOPE";textSize=25f;setTextColor(0xFF66E0D0.toInt())})
  status=TextView(this).apply{text="PASSIVE MODE";setTextColor(0xFFB9C7D0.toInt());setPadding(0,10,0,14)};root.addView(status)
  root.addView(TextView(this).apply{text="Read-only phone and bike Wi-Fi diagnostics. No VPN capture, packet injection or interference with REAutoShare.";setTextColor(0xFFE6EDF3.toInt())})
  fun button(s:String,a:()->Unit)=Button(this).apply{text=s;setOnClickListener{a()}}
  root.addView(button("RUN PASSIVE CHECK"){collect(false)})
  root.addView(button("RUN STANDALONE CHECK"){collect(true)})
  root.addView(button("EXPORT REPORT ZIP"){if(::latest.isInitialized)exportReport()})
  output=TextView(this).apply{textSize=12f;setTextColor(0xFFB9C7D0.toInt());setPadding(0,14,0,14)}
  root.addView(ScrollView(this).apply{addView(output)},LinearLayout.LayoutParams(-1,0,1f));setContentView(root);collect(false)
 }
 private fun collect(standalone:Boolean){
  val d=JSONObject().put("app","TripperScope").put("version","1.0").put("timestamp",stamp()).put("mode",if(standalone)"standalone" else "passive")
  d.put("device",JSONObject().put("manufacturer",Build.MANUFACTURER).put("model",Build.MODEL).put("android",Build.VERSION.RELEASE).put("sdk",Build.VERSION.SDK_INT))
  val bm=getSystemService(BATTERY_SERVICE) as BatteryManager
  val b=JSONObject().put("percent",bm.getIntProperty(BatteryManager.BATTERY_PROPERTY_CAPACITY)).put("status",bm.getIntProperty(BatteryManager.BATTERY_PROPERTY_STATUS))
  if(Build.VERSION.SDK_INT>=21)b.put("batterySaver",(getSystemService(POWER_SERVICE) as PowerManager).isPowerSaveMode)
  if(Build.VERSION.SDK_INT>=29)b.put("thermalStatus",(getSystemService(POWER_SERVICE) as PowerManager).currentThermalStatus)
  d.put("battery",b)
  val cm=getSystemService(CONNECTIVITY_SERVICE) as ConnectivityManager;val n=cm.activeNetwork
  val caps=if(n!=null)cm.getNetworkCapabilities(n)else null;val lp=if(n!=null)cm.getLinkProperties(n)else null
  val net=JSONObject().put("hasNetwork",n!=null).put("wifiTransport",caps?.hasTransport(NetworkCapabilities.TRANSPORT_WIFI)?:false).put("validatedInternet",caps?.hasCapability(NetworkCapabilities.NET_CAPABILITY_VALIDATED)?:false).put("interface",lp?.interfaceName?:JSONObject.NULL).put("addresses",lp?.linkAddresses?.map{it.address.hostAddress}?:emptyList<String>()).put("routes",lp?.routes?.map{it.destination.toString()+" via "+(it.gateway?.hostAddress?:"direct")}?:emptyList<String>()).put("dns",lp?.dnsServers?.map{it.hostAddress}?:emptyList<String>())
  if(caps?.hasTransport(NetworkCapabilities.TRANSPORT_WIFI)==true){val wi=(applicationContext.getSystemService(WIFI_SERVICE) as WifiManager).connectionInfo;val ok=checkSelfPermission(Manifest.permission.ACCESS_FINE_LOCATION)==PackageManager.PERMISSION_GRANTED;net.put("ssid",if(ok)wi.ssid else "permission_not_granted").put("bssid",if(ok)wi.bssid else "permission_not_granted").put("rssiDbm",wi.rssi).put("linkSpeedMbps",wi.linkSpeed).put("frequencyMHz",wi.frequency)}
  d.put("network",net).put("remoteUdpPortTests","NOT_RUN: safe build does not send unknown protocol payloads.").put("safety","No VPN capture, packet injection or binding to bike ports 2000/5000.")
  latest=d;events.add(stamp()+" collected "+if(standalone)"standalone" else "passive");status.text="REPORT UPDATED • "+if(standalone)"STANDALONE" else "PASSIVE";output.text=d.toString(2)
 }
 private fun exportReport(){val dir=File(cacheDir,"reports").apply{mkdirs()};val f=File(dir,"TripperScope-"+SimpleDateFormat("yyyyMMdd-HHmmss",Locale.US).format(Date())+".zip")
  ZipOutputStream(f.outputStream()).use{z->z.putNextEntry(ZipEntry("report.json"));z.write(latest.toString(2).toByteArray());z.closeEntry();z.putNextEntry(ZipEntry("events.txt"));z.write(events.joinToString("\n").toByteArray());z.closeEntry();z.putNextEntry(ZipEntry("README.txt"));z.write("Read-only diagnostic snapshot. No packet capture or injection. UDP reachability is not guessed.\n".toByteArray());z.closeEntry()}
  val u=FileProvider.getUriForFile(this,"com.tripperscope.files",f);startActivity(Intent.createChooser(Intent(Intent.ACTION_SEND).apply{type="application/zip";putExtra(Intent.EXTRA_STREAM,u);addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION)},"Share TripperScope report"))
 }
}