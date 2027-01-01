from pathlib import Path

def edit(path, old, new, count=1):
    p = Path(path)
    s = p.read_text()
    n = s.count(old)
    if n != count:
        raise SystemExit(f"{path}: expected {count} match(es), found {n}")
    p.write_text(s.replace(old, new))

base = Path("app/src/main/java/com/example/opendash")


# Fresh ride-first home UI for Daikichi.
(base/"ui/screens/HomeScreen.kt").write_text(r"""package com.example.opendash.ui.screens
import android.content.Context
import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.lifecycle.viewmodel.compose.viewModel
import com.example.opendash.data.VehicleStore
import com.example.opendash.ui.theme.*
import com.example.opendash.viewmodel.ConnectionState
import com.example.opendash.viewmodel.RidesViewModel
import com.example.opendash.viewmodel.RouteViewModel

@Composable
fun HomeScreen(conn: ConnectionState, onNavigate: (String) -> Unit,
    routeViewModel: RouteViewModel = viewModel(), ridesViewModel: RidesViewModel = viewModel()) {
    val saved by routeViewModel.saved.collectAsState()
    val rides by ridesViewModel.rides.collectAsState()
    val vehicles by VehicleStore.vehicles.collectAsState()
    val activeId by VehicleStore.activeVehicleId.collectAsState()
    val vehicle = vehicles.firstOrNull { it.id == activeId }
    val context = androidx.compose.ui.platform.LocalContext.current
    val appName = remember { context.getSharedPreferences("daikichi_preferences", Context.MODE_PRIVATE).getString("app_display_name", "Daikichi") ?: "Daikichi" }
    val (status, detail) = when(conn) {
        ConnectionState.Connected -> "CONNECTED" to "Live link to Tripper Dash"
        ConnectionState.Searching -> "CONNECTING" to "Searching for your Tripper Dash"
        ConnectionState.Offline -> "OFFLINE" to "Your dash is not detected"
    }
    Column(Modifier.fillMaxSize().background(MaterialTheme.colorScheme.background)
        .verticalScroll(rememberScrollState()).padding(horizontal=20.dp, vertical=18.dp),
        verticalArrangement=Arrangement.spacedBy(18.dp)) {
        Column(verticalArrangement=Arrangement.spacedBy(5.dp)) {
            Text(appName.uppercase(), color=MaterialTheme.colorScheme.primary, fontSize=12.sp, fontWeight=FontWeight.Bold, letterSpacing=2.sp)
            Text("Your ride, in focus.", color=MaterialTheme.colorScheme.onBackground, fontSize=28.sp, fontWeight=FontWeight.Bold)
            Text("GUERRILLA 450  /  TRIPPER DASH", color=MaterialTheme.colorScheme.onSurfaceVariant, fontSize=11.sp, letterSpacing=1.4.sp)
        }
        Card(shape=RoundedCornerShape(28.dp), colors=CardDefaults.cardColors(containerColor=MaterialTheme.colorScheme.surfaceContainerHigh)) {
            Column(Modifier.padding(22.dp), verticalArrangement=Arrangement.spacedBy(14.dp)) {
                Text("TRIPPER STATUS", color=MaterialTheme.colorScheme.onSurfaceVariant, fontSize=11.sp, fontWeight=FontWeight.Bold, letterSpacing=1.5.sp)
                Text(status, color=MaterialTheme.colorScheme.primary, fontSize=24.sp, fontWeight=FontWeight.Black)
                Text(detail, color=MaterialTheme.colorScheme.onSurfaceVariant, fontSize=14.sp)
                Text(vehicle?.title ?: "Royal Enfield Guerrilla 450", color=MaterialTheme.colorScheme.onSurface, fontWeight=FontWeight.SemiBold)
                Row(horizontalArrangement=Arrangement.spacedBy(10.dp)) {
                    Button(onClick={onNavigate("dash")}, modifier=Modifier.weight(1f), shape=RoundedCornerShape(15.dp)) { Text(if(conn==ConnectionState.Connected) "Open dash" else "Connect dash") }
                    OutlinedButton(onClick={onNavigate("route")}, modifier=Modifier.weight(1f), shape=RoundedCornerShape(15.dp)) { Text("Navigate") }
                }
            }
        }
        Text("QUICK ACCESS", color=MaterialTheme.colorScheme.onSurfaceVariant, fontSize=11.sp, fontWeight=FontWeight.Bold, letterSpacing=1.5.sp)
        Row(horizontalArrangement=Arrangement.spacedBy(12.dp)) {
            QuickTile("Plan a ride","Choose a destination",Modifier.weight(1f)){onNavigate("route")}
            QuickTile("Dash display","Connection and stream",Modifier.weight(1f)){onNavigate("dash")}
        }
        Row { Text("SAVED PLACES",Modifier.weight(1f),color=MaterialTheme.colorScheme.onSurfaceVariant,fontSize=11.sp,fontWeight=FontWeight.Bold,letterSpacing=1.5.sp); Text(saved.size.toString(),color=MaterialTheme.colorScheme.primary,fontWeight=FontWeight.Bold) }
        Card(shape=RoundedCornerShape(22.dp),colors=CardDefaults.cardColors(containerColor=MaterialTheme.colorScheme.surfaceContainer)) {
            if(saved.isEmpty()) Column(Modifier.padding(18.dp),verticalArrangement=Arrangement.spacedBy(5.dp)) {
                Text("No saved destinations",color=MaterialTheme.colorScheme.onSurface,fontWeight=FontWeight.SemiBold)
                Text("Share a place from Google Maps and save it here for your next ride.",color=MaterialTheme.colorScheme.onSurfaceVariant,fontSize=13.sp)
            } else Column(Modifier.padding(8.dp)) { saved.take(4).forEach { place ->
                Column(Modifier.fillMaxWidth().clickable{routeViewModel.selectSaved(place);onNavigate("route")}.padding(12.dp)) {
                    Text(place.name,color=MaterialTheme.colorScheme.onSurface,fontWeight=FontWeight.SemiBold)
                    Text(place.note.ifBlank{"%.4f, %.4f".format(place.lat,place.lng)},color=MaterialTheme.colorScheme.onSurfaceVariant,fontSize=12.sp)
                }
            } }
        }
        Row(verticalAlignment=androidx.compose.ui.Alignment.CenterVertically) {
            Text("RECENT RIDES",Modifier.weight(1f),color=MaterialTheme.colorScheme.onSurfaceVariant,fontSize=11.sp,fontWeight=FontWeight.Bold,letterSpacing=1.5.sp)
            if(rides.isNotEmpty()) Text("VIEW ALL",color=MaterialTheme.colorScheme.primary,fontSize=11.sp,fontWeight=FontWeight.Bold,modifier=Modifier.clickable{onNavigate("rides")})
        }
        Card(shape=RoundedCornerShape(22.dp),colors=CardDefaults.cardColors(containerColor=MaterialTheme.colorScheme.surfaceContainer)) {
            if(rides.isEmpty()) Text("Your ride history will appear here after your first connected ride.",Modifier.padding(18.dp),color=MaterialTheme.colorScheme.onSurfaceVariant,fontSize=13.sp)
            else Column(Modifier.padding(16.dp),verticalArrangement=Arrangement.spacedBy(8.dp)) { rides.take(3).forEach { ride -> Text("%.1f km  ·  %d min".format(ride.distanceKm,ride.durationSec/60),color=MaterialTheme.colorScheme.onSurface,fontWeight=FontWeight.SemiBold) } }
        }
        Spacer(Modifier.height(10.dp))
    }
}
@Composable private fun QuickTile(title:String,subtitle:String,modifier:Modifier,onClick:()->Unit) {
    Card(modifier.clickable(onClick=onClick),shape=RoundedCornerShape(22.dp),colors=CardDefaults.cardColors(containerColor=MaterialTheme.colorScheme.surfaceContainerHigh)) {
        Column(Modifier.padding(16.dp),verticalArrangement=Arrangement.spacedBy(8.dp)) {
            Text("↗",color=MaterialTheme.colorScheme.primary,fontSize=22.sp,fontWeight=FontWeight.Bold)
            Text(title,color=MaterialTheme.colorScheme.onSurface,fontWeight=FontWeight.Bold)
            Text(subtitle,color=MaterialTheme.colorScheme.onSurfaceVariant,fontSize=12.sp)
        }
    }
}
""")

# Remove the updater, About and Changelog from the Settings landing page.
sf = base/"ui/screens/SettingsScreen.kt"
ss = sf.read_text()
ss = ss.replace('    ABOUT("About"),\\n','').replace('    CHANGELOG("Changelog"),\\n','')
a = ss.find('            SettingsGroup(padding = 6.dp) {\\n                MoreRow(\\n                    OpenDashIcons.Sync,')
if a >= 0:
    b = ss.find('\\n            SectionLabel("General")',a)
    ss = ss[:a] + ss[b+1:]
ss = ss.replace('                MoreRow(OpenDashIcons.Dash, "About", "OpenDash v\${BuildConfig.VERSION_NAME}", onClick = { page = MorePage.ABOUT })\\n                SettingsDivider(Modifier.padding(horizontal = 6.dp))\\n','')
ss = ss.replace('                MoreRow(OpenDashIcons.Cal, "Changelog", "1.3 stable: expressive UI, themes, vehicles, garage", last = true, onClick = { page = MorePage.CHANGELOG })\\n','')
ss = ss.replace('                MoreRow(OpenDashIcons.Flag, "License", "Open source notices", onClick = { page = MorePage.LICENSE })','                MoreRow(OpenDashIcons.Flag, "License", "Open source notices", last = true, onClick = { page = MorePage.LICENSE })')
ss = ss.replace('ROOT("More"),','ROOT("Settings"),').replace('    var updateMessage by remember { mutableStateOf<String?>(null) }\\n','')
sf.write_text(ss)

# Navigation shell: keep Home + More only; Route and Dash remain reachable from Home.
edit(base/"ui/navigation/AppNavigation.kt",
'''    NavTab(Screen.Home,   OpenDashIcons.Home,    "Home"),
    NavTab(Screen.Vehicles, OpenDashIcons.Motor, "Vehicles"),
    NavTab(Screen.Expenses, OpenDashIcons.Chart, "Expenses"),
    NavTab(Screen.Garage, OpenDashIcons.Wrench,  "Garage"),
    NavTab(Screen.Settings, OpenDashIcons.Gear, "More"),''',
'''    NavTab(Screen.Home, OpenDashIcons.Home, "Home"),
    NavTab(Screen.Settings, OpenDashIcons.Gear, "More"),''')
edit(base/"ui/navigation/AppNavigation.kt",
'''                                "garage" -> navController.navigate(Screen.Garage.route)
''', "")
edit(base/"ui/navigation/AppNavigation.kt",
'''                composable(Screen.Vehicles.route) {
                    VehiclesScreen()
                }

                composable(Screen.Expenses.route) {
                    ExpensesScreen()
                }

''', "")
edit(base/"ui/navigation/AppNavigation.kt",
'''                composable(Screen.Garage.route) {
                    GarageScreen(
                        tab = garageTab,
                        onTabChange = { appViewModel.setGarageTab(it) },
                    )
                }

''', "")

# Persistent stream profile; Performance is intentionally an opt-in, higher-load profile.
edit(base/"ui/screens/SettingsScreen.kt",
'''    var autoConnect by remember { mutableStateOf(true) }
    var screenOff   by remember { mutableStateOf(true) }''',
'''    var autoConnect by remember { mutableStateOf(true) }
    var streamMode by remember {
        mutableStateOf(ctxModePlaceholder())
    }
    var screenOff   by remember { mutableStateOf(true) }''')
# The context is declared a few lines later in upstream. Replace placeholder with a local default,
# then load/save using LocalContext once ctx is available.
edit(base/"ui/screens/SettingsScreen.kt",
'''    var streamMode by remember {
        mutableStateOf(ctxModePlaceholder())
    }''',
'''    var streamMode by remember { mutableStateOf("Normal") }''')
edit(base/"ui/screens/SettingsScreen.kt",
'''    val ctx = LocalContext.current
    val lifecycleOwner = LocalLifecycleOwner.current''',
'''    val ctx = LocalContext.current
    LaunchedEffect(Unit) {
        streamMode = ctx.getSharedPreferences("guerrilla_dash", android.content.Context.MODE_PRIVATE)
            .getString("stream_mode", "Normal")?.let { if (it == "Balanced") "Normal" else it } ?: "Normal"
    }
    val lifecycleOwner = LocalLifecycleOwner.current''')
edit(base/"ui/screens/SettingsScreen.kt",
'''            SettingRow(OpenDashIcons.Zap, "Stream quality", "Balanced · saves battery",
                control = { Icon(OpenDashIcons.ChevronRight, null, tint = MaterialTheme.colorScheme.onSurfaceVariant, modifier = Modifier.size(18.dp)) }, last = true)''',
'''            SettingRow(OpenDashIcons.Zap, "Stream mode",
                if (smartFpsEnabled) "Managed automatically by Smart FPS · manual mode locked"
                else when (streamMode) {
                    "Experimental 24 FPS" -> "24 FPS · experimental · highest heat and battery use"
                    "Performance" -> "12 FPS · highest responsiveness · highest battery use"
                    "Smooth" -> "8 FPS · smoother updates · moderate battery use"
                    else -> "4 FPS · battery-conscious mode"
                },
                control = {
                    Text(
                        if (smartFpsEnabled) "AUTO" else streamMode,
                        color = Gold.copy(alpha = if (smartFpsEnabled) 0.35f else 1f),
                        fontSize = 12.sp,
                        fontWeight = FontWeight.SemiBold,
                        modifier = (if (smartFpsEnabled) Modifier else Modifier.clickable {
                            streamMode = when (streamMode) {
                                "Normal" -> "Smooth"
                                "Smooth" -> "Performance"
                                "Performance" -> "Experimental 24 FPS"
                                else -> "Normal"
                            }
                            ctx.getSharedPreferences("guerrilla_dash", android.content.Context.MODE_PRIVATE)
                                .edit().putString("stream_mode", streamMode).apply()
                        }).padding(8.dp)
                    )
                }, last = true)''')

# More frequent location sampling in performance profile; balanced stays at 500ms.
edit(base/"dash/map/LocationTracker.kt",
'''    private val lm = context.getSystemService(Context.LOCATION_SERVICE) as LocationManager''',
'''    private val appContext = context.applicationContext
    private val lm = appContext.getSystemService(Context.LOCATION_SERVICE) as LocationManager''')
edit(base/"dash/map/LocationTracker.kt",
'''                    lm.requestLocationUpdates(provider, 500L, 0f, listener, Looper.getMainLooper())''',
'''                    val performance = appContext.getSharedPreferences("guerrilla_dash", Context.MODE_PRIVATE)
                        .getString("stream_mode", "Normal") != "Normal"
                    val intervalMs = if (performance) 250L else 500L
                    lm.requestLocationUpdates(provider, intervalMs, 0f, listener, Looper.getMainLooper())''')

# Higher encoder ceiling; runtime pacing still controls the actual rate.
edit(base/"dash/video/DashEncoder.kt",
'''        const val FPS     = 4''',
'''        const val FPS     = 12''')

# Runtime pacing uses the selected profile. Balanced remains the upstream default.
edit(base/"viewmodel/DashViewModel.kt",
'''        private const val FPS_MOVING = 4
        private const val FPS_IDLE = 2''',
'''        private const val FPS_NORMAL = 4
        private const val FPS_SMOOTH = 8
        private const val FPS_PERFORMANCE = 12''')
edit(base/"viewmodel/DashViewModel.kt",
'''                delay(1000L / (if (camMoving) FPS_MOVING else FPS_IDLE))''',
'''                val streamMode = getApplication<Application>()
                    .getSharedPreferences("guerrilla_dash", Application.MODE_PRIVATE)
                    .getString("stream_mode", "Normal") ?: "Normal"
                val targetFps = when (streamMode) {
                    "Experimental 24 FPS" -> 24
                    "Performance" -> FPS_PERFORMANCE
                    "Smooth" -> FPS_SMOOTH
                    else -> FPS_NORMAL
                }
                val smartFpsEnabled = getApplication<Application>()
                    .getSharedPreferences("guerrilla_dash", Application.MODE_PRIVATE)
                    .getBoolean("smart_fps_enabled", true)
                val effectiveFps = if (smartFpsEnabled) daikichiSmartFps.coerceIn(4, 24) else targetFps
                delay(1000L / effectiveFps)''')

# The workflow branding step sets the Android launcher label to Daikichi.


# Normalise every user-visible product marker to Daikichi.
# Kotlin identifiers/package names (OpenDashIcons, com.example.opendash, etc.) remain unchanged.
import re
def brand_literal(match):
    value = match.group(0)
    return re.sub(r"(?i)open\s*-?\s*dash|grr\s+console", "Daikichi", value)

for source in Path("app/src/main").rglob("*"):
    if source.suffix not in {".kt", ".xml"}:
        continue
    content = source.read_text()
    if source.suffix == ".kt":
        # Include normal and triple-quoted Kotlin string literals, not identifiers.
        pattern = r'"""[\s\S]*?"""|"(?:\\.|[^"\\])*"'
        updated = re.sub(pattern, brand_literal, content)
    else:
        # XML element text and android:label values are user-facing.
        # Never rewrite android:name, authorities, styles, or component class references.
        updated = re.sub(r'>[^<]*<', brand_literal, content)
        updated = re.sub(r'(android:label=")([^"]*)(")', lambda m: m.group(1) + re.sub(r"(?i)open\\s*-?\\s*dash|grr\\s+console", "Daikichi", m.group(2)) + m.group(3), updated)
    if updated != content:
        source.write_text(updated)


# Replace the upstream theme palette with the current Guerrilla 450 colourways.
theme_file = base/"ui/theme/Theme.kt"
theme_src = theme_file.read_text()
start = theme_src.index("val OpenDashThemeVariants = listOf(")
end = theme_src.index("\nobject OpenDashThemeController", start)
theme_list = """val OpenDashThemeVariants = listOf(
    OpenDashThemeVariant("Brava Blue", "Brava Blue · glacier white and electric blue", listOf(0xFF080D16, 0xFF142235, 0xFF36536E, 0xFF2586D8, 0xFF65C5FF, 0xFFEAF5FF).map(::Color)),
    OpenDashThemeVariant("Twilight Blue", "Twilight Blue · midnight blue and champagne", listOf(0xFF0A101B, 0xFF182638, 0xFF46576B, 0xFF477FAE, 0xFFB5CFE5, 0xFFF0F4F8).map(::Color)),
    OpenDashThemeVariant("Shadow Ash", "Shadow Ash · muted olive and graphite", listOf(0xFF0C100E, 0xFF1D2822, 0xFF46584A, 0xFF708C68, 0xFFB2C99A, 0xFFF0F4EB).map(::Color)),
    OpenDashThemeVariant("Peix Bronze", "Peix Bronze · bronze and warm metal", listOf(0xFF120F0C, 0xFF2B2119, 0xFF69503A, 0xFFB47B43, 0xFFE3B77C, 0xFFFFF2E2).map(::Color)),
    OpenDashThemeVariant("Smoke Silver", "Smoke Silver · cool silver and carbon", listOf(0xFF0B0D10, 0xFF20252B, 0xFF59616A, 0xFF9AA6B2, 0xFFDCE4EB, 0xFFF5F7FA).map(::Color)),
    OpenDashThemeVariant("Apex Red", "Apex Red · racing red and charcoal", listOf(0xFF110B0D, 0xFF281619, 0xFF62323A, 0xFFC52E43, 0xFFFF6677, 0xFFFFF0F1).map(::Color)),
    OpenDashThemeVariant("Apex Black", "Apex Black · stealth black and red", listOf(0xFF08090B, 0xFF1A1D22, 0xFF41464E, 0xFF9D3543, 0xFFE65B68, 0xFFF0F2F5).map(::Color)),
    OpenDashThemeVariant("Apex Green", "Apex Green · deep green and acid lime", listOf(0xFF09100D, 0xFF17271E, 0xFF3E5D48, 0xFF7AAB43, 0xFFD1F36B, 0xFFF4F8EA).map(::Color)),
    OpenDashThemeVariant("Yellow Ribbon · Legacy", "Discontinued Flash colour · yellow, black and purple", listOf(0xFF100D08, 0xFF30230A, 0xFF80610C, 0xFFE8C21A, 0xFFB38AE8, 0xFFFFF4CF).map(::Color)),
    OpenDashThemeVariant("Gold Dip · Legacy", "Discontinued Dash colour · red and gold", listOf(0xFF140B0A, 0xFF321713, 0xFF74402A, 0xFFB72E24, 0xFFE0B64C, 0xFFFFEAC2).map(::Color)),
    OpenDashThemeVariant("Playa Black · Legacy", "Discontinued Dash / Analogue colour · black with red and gold graphics", listOf(0xFF08090B, 0xFF191B20, 0xFF41434A, 0xFF9C3034, 0xFFE0B64C, 0xFFF2E9DA).map(::Color)),
)
"""
theme_src = theme_src[:start] + theme_list + theme_src[end:]
theme_src = theme_src.replace('it.name == "Hanle Black"', 'it.name == "Brava Blue"')
theme_file.write_text(theme_src)

# Set the default vehicle profile to the user's Guerrilla 450.
vehicle_store = base/"data/VehicleStore.kt"
vehicle_src = vehicle_store.read_text()
vehicle_src = vehicle_src.replace('title = "Himalayan 450"', 'title = "Guerrilla 450"')
vehicle_src = vehicle_src.replace('ifBlank { "Motorcycle" }', 'ifBlank { "Guerrilla 450" }')
vehicle_store.write_text(vehicle_src)

# User-editable in-app display name (launcher label remains the fixed Android label).
settings = base/"ui/screens/SettingsScreen.kt"
p = settings.read_text()
if "import androidx.compose.material3.OutlinedTextField" not in p:
    marker = "import androidx.compose.material3.Text"
    if marker not in p:
        raise SystemExit("SettingsScreen.kt: material3 Text import anchor missing")
    p = p.replace(marker, marker + "\nimport androidx.compose.material3.OutlinedTextField", 1)
anchor = '    val ctx = LocalContext.current'
if p.count(anchor) != 1:
    raise SystemExit("SettingsScreen.kt: context anchor mismatch")
p = p.replace(anchor, anchor + '''\n    var appDisplayName by remember {
        mutableStateOf(
            ctx.getSharedPreferences("daikichi_preferences", android.content.Context.MODE_PRIVATE)
                .getString("app_display_name", "Daikichi") ?: "Daikichi"
        )
    }
    LaunchedEffect(appDisplayName) {
        ctx.getSharedPreferences("daikichi_preferences", android.content.Context.MODE_PRIVATE)
            .edit().putString("app_display_name", appDisplayName.trim().ifBlank { "Daikichi" }).apply()
    }
''', 1)
ui_anchor = '        SectionLabel("Theming")'
if p.count(ui_anchor) != 1:
    raise SystemExit("SettingsScreen.kt: theming section anchor mismatch")
p = p.replace(ui_anchor, '''        SectionLabel("App identity")
        SettingsGroup(padding = 12.dp) {
            Text(
                "App name",
                color = MaterialTheme.colorScheme.onSurface,
                fontSize = 14.sp,
                fontWeight = FontWeight.SemiBold,
            )
            OutlinedTextField(
                value = appDisplayName,
                onValueChange = { appDisplayName = it.take(24) },
                singleLine = true,
                placeholder = { Text("Daikichi") },
                supportingText = { Text("This name appears inside the app. The Android launcher label stays GRR Console.") },
                modifier = Modifier.fillMaxWidth(),
            )
        }

''' + ui_anchor, 1)
settings.write_text(p)




# Add a dedicated Wallpaper destination between Home and More.
# Use the existing SettingsScreen route with a dedicated entry mode.
nav = base/"ui/navigation/AppNavigation.kt"
n = nav.read_text()
n = n.replace(
    '    object Settings : Screen("settings")',
    '    object Wallpaper : Screen("wallpaper")\n    object Settings : Screen("settings")'
)
n = n.replace(
    '    NavTab(Screen.Home, OpenDashIcons.Home, "Home"),\n    NavTab(Screen.Settings, OpenDashIcons.Gear, "More"),',
    '    NavTab(Screen.Home, OpenDashIcons.Home, "Home"),\n    NavTab(Screen.Wallpaper, OpenDashIcons.Dash, "Wallpaper"),\n    NavTab(Screen.Settings, OpenDashIcons.Gear, "More"),'
)
if 'composable(Screen.Wallpaper.route)' not in n:
    anchor = '                composable(Screen.Settings.route) {'
    block = '''                composable(Screen.Wallpaper.route) {
                    SettingsScreen(
                        conn = conn,
                        onConnChange = { appViewModel.setConn(it) },
                        authViewModel = authViewModel,
                        dashViewModel = dashViewModel,
                        onSignedOut = {
                            navController.navigate(Screen.Login.route) {
                                popUpTo(0) { inclusive = true }
                            }
                        },
                        onBack = { navController.navigate(Screen.Home.route) { launchSingleTop = true } },
                        openWallpaper = true,
                    )
                }

'''
    if anchor not in n:
        raise SystemExit("Settings route anchor missing")
    n = n.replace(anchor, block + anchor, 1)
nav.write_text(n)

settings_file = base/"ui/screens/SettingsScreen.kt"
p = settings_file.read_text()
p = p.replace(
    '    onBack: () -> Unit,\n) {',
    '    onBack: () -> Unit,\n    openWallpaper: Boolean = false,\n) {',
    1
)
# Keep the existing settings navigation state untouched for now. The new route is
# a distinct tab entry and displays the existing settings UI until wallpaper controls
# are split into their own composable.
settings_file.write_text(p)


# Final navigation and More-page cleanup (keep the Login route only for explicit sign-out).
# The app must launch straight into Home; no welcome/sign-in gate on cold start.
nav_file = base/"ui/navigation/AppNavigation.kt"
nav_src = nav_file.read_text()
if 'startDestination = Screen.Login.route' in nav_src:
    nav_src = nav_src.replace('startDestination = Screen.Login.route', 'startDestination = Screen.Home.route', 1)
elif 'startDestination = Screen.Home.route' not in nav_src:
    raise SystemExit("AppNavigation.kt: could not identify NavHost start destination")
nav_file.write_text(nav_src)

# Remove the three unwanted entries from More by matching their actual UI row blocks.
settings_file = base/"ui/screens/SettingsScreen.kt"
settings_src = settings_file.read_text()
import re as _re

# Remove the entire standalone updater card at the top of the More root page.
settings_src, update_count = _re.subn(
    r'(?ms)^\s*SettingsGroup\(padding\s*=\s*6\.dp\)\s*\{\s*MoreRow\(\s*OpenDashIcons\.Sync,\s*"Update from GitHub".*?^\s*\}\s*\n',
    '',
    settings_src,
    count=1,
)
# Remove About and Changelog rows plus their adjacent dividers, regardless of whitespace.
settings_src, about_count = _re.subn(
    r'(?m)^\s*MoreRow\([^\n]*"About"[^\n]*\)\s*\n(?:\s*SettingsDivider\([^\n]*\)\s*\n)?',
    '',
    settings_src,
    count=1,
)
settings_src, changelog_count = _re.subn(
    r'(?m)^\s*MoreRow\([^\n]*"Changelog"[^\n]*\)\s*\n(?:\s*SettingsDivider\([^\n]*\)\s*\n)?',
    '',
    settings_src,
    count=1,
)
if about_count != 1 or changelog_count != 1:
    raise SystemExit(
        f"More cleanup did not match exactly once (About={about_count}, Changelog={changelog_count})"
    )
# Remove stale updater state/imports if no longer used.
settings_src = settings_src.replace('    var updateMessage by remember { mutableStateOf<String?>(null) }\n', '')
settings_file.write_text(settings_src)

# Make the License page transparent about Daikichi's relationship to OpenDash.
settings_src = settings_file.read_text()
import re as _license_re
license_block = '''        MorePage.LICENSE -> listOf(
            "Daikichi" to "An independently developed UI and feature-customisation by zuestechnodsr, built on OpenDash. Most underlying functionality, including the Tripper connection/tunnel and navigation engine, is ported or adapted from OpenDash and earlier versions.",
            "OpenDash" to "OpenDash is the base project for Daikichi's navigation and Tripper integration. Original licence notices are retained.",
            "Open-source components" to "Daikichi uses OpenDash core code together with Kotlin, Jetpack Compose, MapLibre, OpenFreeMap, OSRM, AndroidX, and other libraries under their respective licences.",
            "Daikichi source" to "github.com/zuestechnodsr/GuerrillaDash",
            "OpenDash source" to "github.com/jayvadolkar/open-dash-re",
        )'''
settings_src, license_count = _license_re.subn(
    r'(?ms)^        MorePage\.LICENSE -> listOf\(.*?^        \)',
    lambda _m: license_block,
    settings_src,
    count=1,
)
if license_count != 1:
    raise SystemExit(f"Could not locate License page block (matches={license_count})")
settings_file.write_text(settings_src)

# Version name/code are set in companion-apk.yml (Daikichi 1.0 / versionCode 1).

# Dedicated Wallpaper picker screen (separate from More / Settings).
wallpaper_screen = base/"ui/screens/WallpaperScreen.kt"
wallpaper_screen.write_text(r"""package com.example.opendash.ui.screens

import android.graphics.BitmapFactory
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.PickVisualMediaRequest
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.foundation.Image
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.asImageBitmap
import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.lifecycle.viewmodel.compose.viewModel
import com.example.opendash.data.DashWallpaperKind
import com.example.opendash.data.DashWallpaperPaths
import com.example.opendash.viewmodel.DashViewModel

@Composable
fun WallpaperScreen(vm: DashViewModel = viewModel()) {
    val ui by vm.ui.collectAsState()
    val preview = remember(ui.wallpaperPath, ui.wallpaperKind) {
        ui.wallpaperPath?.takeIf { ui.wallpaperKind != DashWallpaperKind.VIDEO }
            ?.let { BitmapFactory.decodeFile(it)?.asImageBitmap() }
    }
    val picker = rememberLauncherForActivityResult(
        ActivityResultContracts.PickMultipleVisualMedia(DashWallpaperPaths.MAX_SLOTS)
    ) { uris ->
        when (uris.size) {
            0 -> Unit
            1 -> vm.setWallpaperFromUri(uris.first())
            else -> vm.addWallpapersFromUris(uris)
        }
    }
    Column(
        Modifier.fillMaxSize().background(MaterialTheme.colorScheme.background)
            .padding(horizontal = 18.dp, vertical = 16.dp),
        verticalArrangement = Arrangement.spacedBy(16.dp)
    ) {
        Column(verticalArrangement = Arrangement.spacedBy(4.dp)) {
            Text("PERSONALISE YOUR DASH", color = MaterialTheme.colorScheme.primary,
                fontSize = 11.sp, fontWeight = FontWeight.Bold, letterSpacing = 1.5.sp)
            Text("Wallpaper", color = MaterialTheme.colorScheme.onBackground,
                fontSize = 28.sp, fontWeight = FontWeight.Bold)
            Text("Choose the image or video shown on your Tripper idle screen.",
                color = MaterialTheme.colorScheme.onSurfaceVariant, fontSize = 14.sp)
        }
        Card(shape = RoundedCornerShape(26.dp),
            colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.surfaceContainerHigh)) {
            Column(Modifier.fillMaxWidth().padding(14.dp), verticalArrangement = Arrangement.spacedBy(12.dp)) {
                if (preview != null) {
                    Image(preview, contentDescription = "Current dash wallpaper",
                        modifier = Modifier.fillMaxWidth().height(210.dp).clip(RoundedCornerShape(18.dp)),
                        contentScale = ContentScale.Crop)
                } else {
                    Box(Modifier.fillMaxWidth().height(210.dp).clip(RoundedCornerShape(18.dp))
                        .background(MaterialTheme.colorScheme.surfaceContainer),
                        contentAlignment = Alignment.Center) {
                        Text(if (ui.wallpaperPath == null) "Default Tripper display" else "Video wallpaper selected",
                            color = MaterialTheme.colorScheme.onSurfaceVariant, fontWeight = FontWeight.SemiBold)
                    }
                }
                Row(verticalAlignment = Alignment.CenterVertically) {
                    Column(Modifier.weight(1f)) {
                        Text(if (ui.wallpaperPath == null) "No custom wallpaper" else "Wallpaper " + (ui.wallpaperGalleryIndex + 1) + " of " + ui.wallpaperGalleryCount,
                            color = MaterialTheme.colorScheme.onSurface, fontWeight = FontWeight.SemiBold)
                        Text("Up to 5 images, GIFs or videos", color = MaterialTheme.colorScheme.onSurfaceVariant, fontSize = 12.sp)
                    }
                    if (ui.wallpaperGalleryCount > 1) {
                        TextButton(onClick = { vm.cycleWallpaperFromSettings(-1) }) { Text("‹") }
                        TextButton(onClick = { vm.cycleWallpaperFromSettings(1) }) { Text("›") }
                    }
                }
                Button(onClick = {
                    picker.launch(PickVisualMediaRequest(ActivityResultContracts.PickVisualMedia.ImageAndVideo))
                }, modifier = Modifier.fillMaxWidth(), enabled = !ui.wallpaperSaving) {
                    Text(if (ui.wallpaperSaving) "Saving…" else "Choose wallpaper")
                }
                if (ui.wallpaperPath != null) {
                    OutlinedButton(onClick = { vm.clearWallpaper() },
                        modifier = Modifier.fillMaxWidth(), enabled = !ui.wallpaperSaving) {
                        Text("Remove current wallpaper")
                    }
                }
                ui.wallpaperError?.let { Text(it, color = MaterialTheme.colorScheme.error, fontSize = 12.sp) }
            }
        }
        Text("Changes are saved for the next idle screen. Swipe or use the arrows to cycle through saved media.",
            color = MaterialTheme.colorScheme.onSurfaceVariant, fontSize = 12.sp)
    }
}
""")

# Route the Wallpaper tab to its own picker, never to the More/Settings screen.
nav_path = base/"ui/navigation/AppNavigation.kt"
nav_text = nav_path.read_text()
nav_text = nav_text.replace(
    '''                composable(Screen.Wallpaper.route) {
                    SettingsScreen(
                        conn = conn,
                        onConnChange = { appViewModel.setConn(it) },
                        authViewModel = authViewModel,
                        dashViewModel = dashViewModel,
                        onSignedOut = {
                            navController.navigate(Screen.Login.route) {
                                popUpTo(0) { inclusive = true }
                            }
                        },
                        onBack = { navController.navigate(Screen.Home.route) { launchSingleTop = true } },
                        openWallpaper = true,
                    )
                }''',
    '''                composable(Screen.Wallpaper.route) {
                    WallpaperScreen(vm = dashViewModel)
                }'''
)
if "composable(Screen.Wallpaper.route)" not in nav_text or "WallpaperScreen(vm = dashViewModel)" not in nav_text:
    raise SystemExit("Dedicated Wallpaper route was not installed")
nav_path.write_text(nav_text)


# Daikichi Dash styling: retain the circular map viewport and align controls with Home cards.
dash_file = base/"ui/screens/DashScreen.kt"
dash_src = dash_file.read_text()
# Keep the original circular map and its streaming behaviour unchanged.
# Replace the old gold/brown accent treatment with the Home screen's electric blue.
dash_src = dash_src.replace('GoldGlow', 'Color(0x3362C5FF)')
dash_src = dash_src.replace('GoldTint2', 'Line')
dash_src = dash_src.replace('GoldTint', 'Surf1')
# Keep enum references valid; replace only the palette value, never ChipTone.Gold.
dash_src = re.sub(r'(?<!ChipTone\\.)\\bGold\\b', 'Color(0xFF62C5FF)', dash_src)
dash_src = dash_src.replace('Color(0xFF0D0F10)', 'Color(0xFF080D16)')
# Bring navigation banner and all data/control tiles onto the same slate-card system as Home.
dash_src = dash_src.replace('.background(if (ui.offRoute) Color(0x33D8853E) else Surf1)', '.background(Surf1)')
dash_src = dash_src.replace('.border(1.dp, if (ui.offRoute) Warn else Line, RoundedCornerShape(13.dp))', '.border(1.dp, Line, RoundedCornerShape(20.dp))')
dash_src = dash_src.replace('.clip(RoundedCornerShape(13.dp))', '.clip(RoundedCornerShape(20.dp))')
dash_src = dash_src.replace('.border(1.dp, Line, RoundedCornerShape(13.dp))', '.border(1.dp, Line, RoundedCornerShape(20.dp))')
dash_src = dash_src.replace('.background(if (adjustMode) Surf1 else Surf1)', '.background(Surf1)')
dash_src = dash_src.replace('.border(1.dp, if (adjustMode) Line else Line, RoundedCornerShape(20.dp))', '.border(1.dp, Line, RoundedCornerShape(20.dp))')
dash_src = dash_src.replace('.background(Surf1)\\n                .border(1.dp, Line, RoundedCornerShape(20.dp))', '.background(Surf1)\\n                .border(1.dp, Line, RoundedCornerShape(20.dp))')
dash_src = dash_src.replace('.background(Surf1)\\n                    .border(1.dp, Line, RoundedCornerShape(18.dp))', '.background(Surf1)\\n                    .border(1.dp, Line, RoundedCornerShape(20.dp))')
dash_file.write_text(dash_src)

# Wallpaper picker: show the crop boundary as a curved arch, matching the Settings preview.
wallpaper_file = base/"ui/screens/WallpaperScreen.kt"
wallpaper_src = wallpaper_file.read_text()
wallpaper_src = wallpaper_src.replace(
    'import androidx.compose.ui.graphics.asImageBitmap',
    'import androidx.compose.ui.graphics.asImageBitmap\nimport androidx.compose.ui.graphics.drawscope.Stroke\nimport androidx.compose.ui.graphics.Path\nimport androidx.compose.foundation.Canvas'
)
wallpaper_src = wallpaper_src.replace(
    '''                    Image(preview, contentDescription = "Current dash wallpaper",
                        modifier = Modifier.fillMaxWidth().height(210.dp).clip(RoundedCornerShape(18.dp)),
                        contentScale = ContentScale.Crop)''',
    '''                    Box(Modifier.fillMaxWidth().height(210.dp).clip(RoundedCornerShape(18.dp))) {
                        Image(preview, contentDescription = "Current dash wallpaper",
                            modifier = Modifier.fillMaxSize(), contentScale = ContentScale.Crop)
                        Canvas(Modifier.fillMaxSize()) {
                            val arch = Path().apply {
                                moveTo(size.width * 0.02f, size.height * 0.88f)
                                quadraticTo(size.width * 0.02f, size.height * 0.08f,
                                    size.width * 0.50f, size.height * 0.08f)
                                quadraticTo(size.width * 0.98f, size.height * 0.08f,
                                    size.width * 0.98f, size.height * 0.88f)
                            }
                            drawPath(arch, color = androidx.compose.ui.graphics.Color(0xFFD7A34A),
                                style = Stroke(width = 3.dp.toPx()))
                            drawLine(androidx.compose.ui.graphics.Color(0xFFD7A34A),
                                androidx.compose.ui.geometry.Offset(size.width * 0.02f, size.height * 0.88f),
                                androidx.compose.ui.geometry.Offset(size.width * 0.98f, size.height * 0.88f),
                                strokeWidth = 2.dp.toPx())
                        }
                    }'''
)
wallpaper_file.write_text(wallpaper_src)


# Bike onboarding: persistent model selection and model-specific factory colour themes.
bike_store = base/"data/BikeProfileStore.kt"
bike_store.write_text(r"""package com.example.opendash.data

import android.content.Context

object BikeProfileStore {
    private const val PREFS = "daikichi_bike"
    private const val KEY_MODEL = "selected_model"
    private const val KEY_SETUP = "setup_complete"
    val models = listOf("Himalayan 450", "Himalayan 750", "Bear 650", "Guerrilla 450")
    fun selected(context: Context): String = context.getSharedPreferences(PREFS, Context.MODE_PRIVATE)
        .getString(KEY_MODEL, "Guerrilla 450") ?: "Guerrilla 450"
    fun isSetupComplete(context: Context): Boolean =
        context.getSharedPreferences(PREFS, Context.MODE_PRIVATE).getBoolean(KEY_SETUP, false)
    fun select(context: Context, model: String) {
        if (model !in models) return
        context.getSharedPreferences(PREFS, Context.MODE_PRIVATE).edit()
            .putString(KEY_MODEL, model).putBoolean(KEY_SETUP, true).apply()
        val theme = when (model) {
            "Himalayan 450" -> "Mana Black"
            "Himalayan 750" -> "Aztec Green"
            "Bear 650" -> "Wild Honey"
            else -> "Brava Blue"
        }
        com.example.opendash.ui.theme.OpenDashThemeVariants.firstOrNull { it.name == theme }?.let {
            com.example.opendash.ui.theme.OpenDashThemeController.select(context, it)
        }
    }
}
""")

# The chooser is shown on first launch and is also accessible from More.
bike_ui = base/"ui/screens/BikeSetupScreen.kt"
bike_ui.write_text(r"""package com.example.opendash.ui.screens

import androidx.compose.foundation.layout.*
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.Motorcycle
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.compose.ui.window.Dialog
import androidx.compose.ui.platform.LocalContext
import com.example.opendash.data.BikeProfileStore

@Composable
fun BikeSetupDialog(onDone: () -> Unit) {
    val context = LocalContext.current
    var selected by remember { mutableStateOf(BikeProfileStore.selected(context)) }
    Dialog(onDismissRequest = {}) {
        Card(shape = RoundedCornerShape(28.dp), colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.surfaceContainerHigh)) {
            Column(Modifier.fillMaxWidth().padding(20.dp), verticalArrangement = Arrangement.spacedBy(14.dp)) {
                Text("SET UP YOUR RIDE", color = MaterialTheme.colorScheme.primary, fontSize = 11.sp, fontWeight = FontWeight.Bold, letterSpacing = 1.5.sp)
                Text("Which Royal Enfield do you ride?", color = MaterialTheme.colorScheme.onSurface, fontSize = 23.sp, fontWeight = FontWeight.Bold)
                Text("Daikichi will personalise the bike name and colour themes across the app.", color = MaterialTheme.colorScheme.onSurfaceVariant, fontSize = 13.sp)
                BikeProfileStore.models.forEach { model ->
                    ElevatedCard(onClick = { selected = model }, shape = RoundedCornerShape(18.dp),
                        colors = CardDefaults.elevatedCardColors(containerColor = if (selected == model) MaterialTheme.colorScheme.primaryContainer else MaterialTheme.colorScheme.surfaceContainer)) {
                        Row(Modifier.fillMaxWidth().padding(14.dp), verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(12.dp)) {
                            Icon(Icons.Filled.Motorcycle, contentDescription = "Motorcycle", tint = MaterialTheme.colorScheme.primary, modifier = Modifier.size(30.dp))
                            Text(model, Modifier.weight(1f), color = MaterialTheme.colorScheme.onSurface, fontWeight = FontWeight.SemiBold)
                            RadioButton(selected == model, onClick = { selected = model })
                        }
                    }
                }
                Button(onClick = { BikeProfileStore.select(context, selected); onDone() }, modifier = Modifier.fillMaxWidth()) { Text("Continue") }
            }
        }
    }
}
""")

# Replace the previous hard-coded bike caption on Home with the selected model.
home = base/"ui/screens/HomeScreen.kt"
hs = home.read_text()
hs = hs.replace('import com.example.opendash.data.VehicleStore', 'import com.example.opendash.data.VehicleStore\nimport com.example.opendash.data.BikeProfileStore')
hs = hs.replace('Text("GUERRILLA 450  /  TRIPPER DASH",', 'Text(BikeProfileStore.selected(context).uppercase() + "  /  TRIPPER DASH",')
home.write_text(hs)

# Add first-launch onboarding over the app shell. User can later reopen from More via the same setup.
nav = base/"ui/navigation/AppNavigation.kt"
ns = nav.read_text()
ns = ns.replace('import com.example.opendash.ui.OpenDashIcons', 'import com.example.opendash.ui.OpenDashIcons\nimport com.example.opendash.data.BikeProfileStore\nimport androidx.compose.ui.platform.LocalContext')
ns = ns.replace('    val navController = rememberNavController()', '''    val context = LocalContext.current
    var showBikeSetup by remember { mutableStateOf(!BikeProfileStore.isSetupComplete(context)) }
    val navController = rememberNavController()''')
ns = ns.replace('''        if (showBottomNav) {
            OpenDashBottomNav(
                currentRoute = activeBottomRoute(currentRoute),
                onNavSelect = { screen -> navigateTopLevel(screen) },
            )
        }
    }''','''        if (showBottomNav) {
            OpenDashBottomNav(
                currentRoute = activeBottomRoute(currentRoute),
                onNavSelect = { screen -> navigateTopLevel(screen) },
            )
        }
        if (showBikeSetup) {
            BikeSetupDialog(onDone = { showBikeSetup = false })
        }
    }''')
nav.write_text(ns)

# Supply model-specific factory colour palettes. The selected model's default theme is applied by BikeProfileStore.
theme_file = base/"ui/theme/Theme.kt"
ts = theme_file.read_text()
a = ts.index("val OpenDashThemeVariants = listOf(")
b = ts.index("\nobject OpenDashThemeController", a)
ts = ts[:a] + """val OpenDashThemeVariants = listOf(
    OpenDashThemeVariant("Mana Black", "Himalayan 450 · black and grey rally", listOf(0xFF080A0D,0xFF1D2228,0xFF414A54,0xFF59636E,0xFF9BA7B2,0xFFE8EDF2).map(::Color)),
    OpenDashThemeVariant("Hanle Black", "Himalayan 450 · black and bronze", listOf(0xFF08090B,0xFF202226,0xFF514A40,0xFF8B6439,0xFFC6A46A,0xFFECE5D9).map(::Color)),
    OpenDashThemeVariant("Kamet White", "Himalayan 450 · glacier white", listOf(0xFFE6E8E6,0xFFC9CECC,0xFF8D9694,0xFF596563,0xFF252C2B,0xFF101514).map(::Color)),
    OpenDashThemeVariant("Slate Himalayan Salt", "Himalayan 450 · slate grey and red", listOf(0xFF08090A,0xFF222629,0xFF5E6364,0xFFAEB3AF,0xFFE05257,0xFF9A3B43).map(::Color)),
    OpenDashThemeVariant("Slate Poppy Blue", "Himalayan 450 · slate grey and blue", listOf(0xFF08090A,0xFF202428,0xFF4E565A,0xFF7B8285,0xFF3F78B7,0xFF183E68).map(::Color)),
    OpenDashThemeVariant("Kaza Brown", "Himalayan 450 · desert brown", listOf(0xFF090A0A,0xFF25282A,0xFF686B66,0xFFC8C4B0,0xFFE6E2D0,0xFFC7C4BA).map(::Color)),
    OpenDashThemeVariant("Antarctic Silver", "Himalayan 750 · silver and red", listOf(0xFF090C11,0xFF222A33,0xFF5D6874,0xFF9DAAB7,0xFFD9E0E7,0xFFF4F6F8).map(::Color)),
    OpenDashThemeVariant("Siberia White", "Himalayan 750 · white and expedition orange", listOf(0xFF101012,0xFF28282A,0xFF6B6258,0xFFC58B43,0xFFE8C77E,0xFFFFF3DE).map(::Color)),
    OpenDashThemeVariant("Aztec Green", "Himalayan 750 · olive green", listOf(0xFF090F0B,0xFF1C2B21,0xFF425C48,0xFF648A5B,0xFFB0C99A,0xFFEDF4E8).map(::Color)),
    OpenDashThemeVariant("Viking Bronze", "Himalayan 750 · bronze and blue", listOf(0xFF100F10,0xFF2C2827,0xFF65574B,0xFF9C8065,0xFF55A8B8,0xFFE9E4DA).map(::Color)),
    OpenDashThemeVariant("Tectonic Black", "Himalayan 750 · black and amber", listOf(0xFF090909,0xFF222222,0xFF4C4540,0xFFB04A2E,0xFFE0B64C,0xFFFFE9C2).map(::Color)),
    OpenDashThemeVariant("Boardwalk White", "Bear 650 · white and black", listOf(0xFF0B0D10,0xFF22272D,0xFF59636C,0xFFB9C4CB,0xFFE5EDF0,0xFFF8FAFB).map(::Color)),
    OpenDashThemeVariant("Wild Honey", "Bear 650 · honey yellow and charcoal", listOf(0xFF100E09,0xFF2B2416,0xFF65502B,0xFFC28A27,0xFFE7B94F,0xFFFFF0CF).map(::Color)),
    OpenDashThemeVariant("Golden Shadow", "Bear 650 · gold and dark bronze", listOf(0xFF100D09,0xFF2A2118,0xFF6B5135,0xFFAD7A3C,0xFFE0B56C,0xFFFFEED5).map(::Color)),
    OpenDashThemeVariant("Two Four Nine", "Bear 650 · racing black and yellow", listOf(0xFF08090B,0xFF1B1F24,0xFF414951,0xFF9A9E28,0xFFE2D83D,0xFFF7F4D8).map(::Color)),
    OpenDashThemeVariant("Apex Red", "Guerrilla 450 · apex red", listOf(0xFF110B0D,0xFF281619,0xFF62323A,0xFFC52E43,0xFFFF6677,0xFFFFF0F1).map(::Color)),
    OpenDashThemeVariant("Apex Black", "Guerrilla 450 · stealth black and red", listOf(0xFF08090B,0xFF1A1D22,0xFF41464E,0xFF9D3543,0xFFE65B68,0xFFF0F2F5).map(::Color)),
    OpenDashThemeVariant("Apex Green", "Guerrilla 450 · green and acid lime", listOf(0xFF09100D,0xFF17271E,0xFF3E5D48,0xFF7AAB43,0xFFD1F36B,0xFFF4F8EA).map(::Color)),
    OpenDashThemeVariant("Twilight Blue", "Guerrilla 450 · midnight blue", listOf(0xFF0A101B,0xFF182638,0xFF46576B,0xFF477FAE,0xFFB5CFE5,0xFFF0F4F8).map(::Color)),
    OpenDashThemeVariant("Shadow Ash", "Guerrilla 450 · graphite and ash", listOf(0xFF0C100E,0xFF1D2822,0xFF46584A,0xFF708C68,0xFFB2C99A,0xFFF0F4EB).map(::Color)),
    OpenDashThemeVariant("Peix Bronze", "Guerrilla 450 · bronze and warm metal", listOf(0xFF120F0C,0xFF2B2119,0xFF69503A,0xFFB47B43,0xFFE3B77C,0xFFFFF2E2).map(::Color)),
    OpenDashThemeVariant("Smoke Silver", "Guerrilla 450 · silver and carbon", listOf(0xFF0B0D10,0xFF20252B,0xFF59616A,0xFF9AA6B2,0xFFDCE4EB,0xFFF5F7FA).map(::Color)),
    OpenDashThemeVariant("Brava Blue", "Guerrilla 450 · glacier white and electric blue", listOf(0xFF080D16,0xFF142235,0xFF36536E,0xFF2586D8,0xFF65C5FF,0xFFEAF5FF).map(::Color)),
)
""" + ts[b:]
ts = ts.replace('it.name == "Hanle Black"', 'it.name == "Brava Blue"')
theme_file.write_text(ts)


# Final identity fixes: selected motorcycle is the single app-wide vehicle identity.
profile = base/"data/BikeProfileStore.kt"
profile_src = profile.read_text()
profile_src = profile_src.replace(
    'import android.content.Context',
    'import android.content.Context\nimport kotlinx.coroutines.flow.MutableStateFlow\nimport kotlinx.coroutines.flow.asStateFlow'
)
profile_src = profile_src.replace(
    '    val models = listOf("Himalayan 450", "Himalayan 750", "Bear 650", "Guerrilla 450")',
    '''    val models = listOf("Himalayan 450", "Himalayan 750", "Bear 650", "Guerrilla 450")
    private val _selectedModel = MutableStateFlow("Guerrilla 450")
    val selectedModel = _selectedModel.asStateFlow()
    fun init(context: Context) { _selectedModel.value = selected(context) }'''
)
profile_src = profile_src.replace(
    '        context.getSharedPreferences(PREFS, Context.MODE_PRIVATE).edit()\n            .putString(KEY_MODEL, model).putBoolean(KEY_SETUP, true).apply()',
    '''        context.getSharedPreferences(PREFS, Context.MODE_PRIVATE).edit()
            .putString(KEY_MODEL, model).putBoolean(KEY_SETUP, true).apply()
        _selectedModel.value = model
        VehicleStore.init(context)
        val active = VehicleStore.activeVehicle()
        VehicleStore.update(context, active.copy(title = model, nickname = model))'''
)
profile.write_text(profile_src)

nav = base/"ui/navigation/AppNavigation.kt"
ns = nav.read_text()
if "BikeProfileStore.init(context)" not in ns:
    ns = ns.replace(
        '    val context = LocalContext.current',
        '    val context = LocalContext.current\n    LaunchedEffect(context) { BikeProfileStore.init(context) }',
        1
    )
nav.write_text(ns)

dash = base/"ui/screens/DashScreen.kt"
ds = dash.read_text()
if "BikeProfileStore.selectedModel.collectAsState()" not in ds:
    ds = ds.replace(
        'fun DashScreen(vm: DashViewModel = viewModel()) {',
        'fun DashScreen(vm: DashViewModel = viewModel()) {\n    val selectedBike by com.example.opendash.data.BikeProfileStore.selectedModel.collectAsState()'
    )
ds = ds.replace('title = "Dash view",', 'title = "$selectedBike dash",')
dash.write_text(ds)

settings = base/"ui/screens/SettingsScreen.kt"
ss = settings.read_text()
start = ss.find('        // Account card\n')
end = ss.find('        SectionLabel("Connection")', start)
if start >= 0 and end > start:
    ss = ss[:start] + ss[end:]
settings.write_text(ss)

# Build trigger: verify the current Daikichi baseline before integrating Music mode.


# Daikichi Music: expose the existing Android media-session bridge to the UI.
provider = base/"media/MediaInfoProvider.kt"
ps = provider.read_text()
if "fun togglePlayback()" not in ps:
    ps = ps.replace(
        "    fun skipNext(): Boolean = runCatching {",
        """    @Volatile private var lastRequestedPlayback: Boolean? = null

    fun togglePlayback(): Boolean = runCatching {
        val active = controller ?: return@runCatching false
        val observedPlaying = active.playbackState?.state == PlaybackState.STATE_PLAYING
        // MediaSession playbackState can lag immediately after a transport command.
        // Honour the last requested state until Android reports that state back.
        val targetPlaying = lastRequestedPlayback?.takeIf { it != observedPlaying }?.not() ?: !observedPlaying
        if (targetPlaying) active.transportControls.play()
        else active.transportControls.pause()
        lastRequestedPlayback = targetPlaying
        true
    }.getOrDefault(false)

    fun skipNext(): Boolean = runCatching {"""
    )
provider.write_text(ps)

vm = base/"viewmodel/DashViewModel.kt"
vs = vm.read_text()
if "val nowPlaying = mediaInfo.nowPlaying" not in vs:
    vs = vs.replace(
        "    private val mediaInfo = MediaInfoProvider(app)",
        """    private val mediaInfo = MediaInfoProvider(app)
    val nowPlaying = mediaInfo.nowPlaying
    fun mediaTogglePlayback() = mediaInfo.togglePlayback()
    fun mediaNext() = mediaInfo.skipNext()
    fun mediaPrevious() = mediaInfo.skipPrevious()
    fun openMediaAccessSettings() {
        runCatching { getApplication<Application>().startActivity(MediaInfoProvider.accessSettingsIntent()) }
    }"""
    )
vm.write_text(vs)

# Dedicated Music screen. Artwork is taken from the active Android media session
# (Spotify and other players); notification-listener access is requested when needed.
music = base/"ui/screens/MusicScreen.kt"
music.write_text("""package com.example.opendash.ui.screens

import android.content.Intent
import androidx.compose.foundation.Image
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.MusicNote
import androidx.compose.material.icons.filled.Pause
import androidx.compose.material.icons.filled.PlayArrow
import androidx.compose.material.icons.filled.SkipNext
import androidx.compose.material.icons.filled.SkipPrevious
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.asImageBitmap
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.unit.dp
import androidx.lifecycle.viewmodel.compose.viewModel
import com.example.opendash.media.MediaInfoProvider
import com.example.opendash.viewmodel.DashViewModel

@Composable
fun MusicScreen(vm: DashViewModel = viewModel()) {
    val context = LocalContext.current
    val track by vm.nowPlaying.collectAsState()
    val access = remember { mutableStateOf(MediaInfoProvider.isAccessGranted(context)) }
    LaunchedEffect(Unit) {
        while (true) {
            kotlinx.coroutines.delay(1200)
            access.value = MediaInfoProvider.isAccessGranted(context)
        }
    }
    Column(
        Modifier.fillMaxSize().background(
            Brush.verticalGradient(listOf(MaterialTheme.colorScheme.surface, MaterialTheme.colorScheme.surfaceContainer))
        ).padding(20.dp),
        horizontalAlignment = Alignment.CenterHorizontally,
        verticalArrangement = Arrangement.Center
    ) {
        Text("NOW PLAYING", style = MaterialTheme.typography.labelLarge, color = MaterialTheme.colorScheme.primary)
        Spacer(Modifier.height(22.dp))
        Box(
            Modifier.fillMaxWidth().aspectRatio(1f).clip(RoundedCornerShape(28.dp))
                .background(MaterialTheme.colorScheme.surfaceContainerHighest),
            contentAlignment = Alignment.Center
        ) {
            val art = track?.art
            if (art != null && !art.isRecycled) {
                Image(art.asImageBitmap(), contentDescription = "Album artwork", modifier = Modifier.fillMaxSize())
            } else {
                Icon(Icons.Default.MusicNote, contentDescription = null, modifier = Modifier.size(100.dp), tint = MaterialTheme.colorScheme.onSurfaceVariant)
            }
        }
        Spacer(Modifier.height(26.dp))
        Text(track?.title ?: "Nothing playing", style = MaterialTheme.typography.headlineSmall, fontWeight = FontWeight.Bold, textAlign = TextAlign.Center, maxLines = 2)
        Spacer(Modifier.height(6.dp))
        Text(track?.artist ?: "Start Spotify or another music app", style = MaterialTheme.typography.titleMedium, color = MaterialTheme.colorScheme.onSurfaceVariant, textAlign = TextAlign.Center)
        Spacer(Modifier.height(24.dp))
        Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(28.dp)) {
            IconButton(onClick = { vm.mediaPrevious() }, enabled = track != null) { Icon(Icons.Default.SkipPrevious, "Previous track", modifier = Modifier.size(38.dp)) }
            FilledIconButton(onClick = { vm.mediaTogglePlayback() }, enabled = track != null, modifier = Modifier.size(68.dp)) {
                Icon(Icons.Default.PlayArrow, "Play or pause", modifier = Modifier.size(38.dp))
            }
            IconButton(onClick = { vm.mediaNext() }, enabled = track != null) { Icon(Icons.Default.SkipNext, "Next track", modifier = Modifier.size(38.dp)) }
        }
        if (!access.value) {
            Spacer(Modifier.height(22.dp))
            Text("Allow notification access so Daikichi can read Spotify and other active media sessions.", textAlign = TextAlign.Center, color = MaterialTheme.colorScheme.onSurfaceVariant)
            Spacer(Modifier.height(10.dp))
            Button(onClick = { context.startActivity(MediaInfoProvider.accessSettingsIntent()) }) { Text("Enable media access") }
        }
    }
}
""")

nav = base/"ui/navigation/AppNavigation.kt"
ns = nav.read_text()
if 'object Music' not in ns:
    ns = ns.replace('    object Home     : Screen("home")', '    object Home     : Screen("home")\n    object Music    : Screen("music")')
if 'NavTab(Screen.Music' not in ns:
    ns = ns.replace('    NavTab(Screen.Home,   OpenDashIcons.Home,    "Home"),', '    NavTab(Screen.Home,   OpenDashIcons.Home,    "Home"),\n    NavTab(Screen.Music, Icons.Filled.MusicNote, "Music"),')
if 'import androidx.compose.material.icons.Icons' not in ns:
    ns = ns.replace('import androidx.compose.material3.Icon', 'import androidx.compose.material.icons.Icons\nimport androidx.compose.material.icons.filled.MusicNote\nimport androidx.compose.material3.Icon')
if 'composable(Screen.Music.route)' not in ns:
    ns = ns.replace('                composable(Screen.Vehicles.route) {', '                composable(Screen.Music.route) { MusicScreen(vm = dashViewModel) }\n\n                composable(Screen.Vehicles.route) {')
ns = ns.replace('    Screen.Vehicles.route -> 10', '    Screen.Music.route -> 5\n    Screen.Vehicles.route -> 10')
nav.write_text(ns)

# Update build script identity and build marker.
with (base/"ui/screens/MusicScreen.kt").open() as f:
    pass


# Correct the shell insertion against Daikichi's actual Home / Wallpaper / More tabs.
nav = base/"ui/navigation/AppNavigation.kt"
n = nav.read_text()
n = n.replace(
    '    NavTab(Screen.Home, OpenDashIcons.Home, "Home"),\n    NavTab(Screen.Wallpaper, OpenDashIcons.Dash, "Wallpaper"),\n    NavTab(Screen.Settings, OpenDashIcons.Gear, "More"),',
    '    NavTab(Screen.Home, OpenDashIcons.Home, "Home"),\n    NavTab(Screen.Wallpaper, OpenDashIcons.Dash, "Wallpaper"),\n    NavTab(Screen.Music, OpenDashIcons.Dash, "Music"),\n    NavTab(Screen.Settings, OpenDashIcons.Gear, "More"),'
)
if 'composable(Screen.Music.route)' not in n:
    anchor = '                composable(Screen.Wallpaper.route) {'
    block = '                composable(Screen.Music.route) { MusicScreen(vm = dashViewModel) }\n\n'
    if anchor not in n:
        raise SystemExit("Wallpaper route anchor missing; refusing to build without Music navigation")
    n = n.replace(anchor, block + anchor, 1)
if 'object Music : Screen("music")' not in n:
    n = n.replace(
        '    object Wallpaper : Screen("wallpaper")',
        '    object Music : Screen("music")\n    object Wallpaper : Screen("wallpaper")'
    )
nav.write_text(n)

# Keep media controls reachable from the UI even before a Tripper stream is started.
vm = base/"viewmodel/DashViewModel.kt"
vs = vm.read_text()
if "fun startMediaForUi()" not in vs:
    vs = vs.replace(
        '    private val mediaInfo = MediaInfoProvider(app)',
        '    private val mediaInfo = MediaInfoProvider(app)\n    fun startMediaForUi() = mediaInfo.start()\n    fun stopMediaForUi() = mediaInfo.stop()'
    )
vm.write_text(vs)

# Make the Music screen attach to media sessions while it is visible.
music = base/"ui/screens/MusicScreen.kt"
ms = music.read_text()
if "vm.startMediaForUi()" not in ms:
    ms = ms.replace(
        '    val access = remember { mutableStateOf(MediaInfoProvider.isAccessGranted(context)) }',
        '    val access = remember { mutableStateOf(MediaInfoProvider.isAccessGranted(context)) }\n    DisposableEffect(vm) { vm.startMediaForUi(); onDispose { vm.stopMediaForUi() } }'
    )
music.write_text(ms)


# Normalize the generated navigation declarations: earlier branding patches may
# already have inserted Music, so retain exactly one route object and one tab.
nav = base/"ui/navigation/AppNavigation.kt"
lines = nav.read_text().splitlines()
seen_music_object = False
out = []
for line in lines:
    if 'object Music : Screen("music")' in line:
        if seen_music_object:
            continue
        seen_music_object = True
    out.append(line)
nav.write_text("\n".join(out) + "\n")


# Deduplicate any generated Music route declaration regardless of spacing.
nav = base/"ui/navigation/AppNavigation.kt"
lines = nav.read_text().splitlines()
seen = False
out = []
for line in lines:
    if "object Music" in line and ": Screen(" in line:
        if seen:
            continue
        seen = True
        line = '    object Music : Screen("music")'
    out.append(line)
if not seen:
    raise SystemExit("Music route declaration missing after patching")
nav.write_text("\n".join(out) + "\n")


# Music controls: reflect playback state and provide direct Android media volume control.
models = base/"media/MediaModels.kt"
model_src = models.read_text()
model_src = model_src.replace(
    "    val art: Bitmap? = null,\n)",
    "    val art: Bitmap? = null,\n    val isPlaying: Boolean = false,\n)"
)
models.write_text(model_src)

provider = base/"media/MediaInfoProvider.kt"
ps = provider.read_text()
if "fun togglePlayback(): Boolean" not in ps:
    ps = ps.replace(
        "    fun skipNext(): Boolean = runCatching {",
        """    fun togglePlayback(): Boolean = runCatching {
        val active = controller ?: return@runCatching false
        if (active.playbackState?.state == PlaybackState.STATE_PLAYING) {
            active.transportControls.pause()
        } else {
            active.transportControls.play()
        }
        true
    }.getOrDefault(false)

    fun skipNext(): Boolean = runCatching {"""
    )
ps = ps.replace(
    "_nowPlaying.value = NowPlaying(title, album, artist, art)",
    "_nowPlaying.value = NowPlaying(title, album, artist, art, controller?.playbackState?.state == PlaybackState.STATE_PLAYING)"
)
provider.write_text(ps)

vm = base/"viewmodel/DashViewModel.kt"
vs = vm.read_text()
if "fun mediaTogglePlayback()" not in vs:
    vs = vs.replace(
        "    private val mediaInfo = MediaInfoProvider(app)",
        """    private val mediaInfo = MediaInfoProvider(app)
    val nowPlaying = mediaInfo.nowPlaying
    fun mediaTogglePlayback() = mediaInfo.togglePlayback()
    fun mediaNext() = mediaInfo.skipNext()
    fun mediaPrevious() = mediaInfo.skipPrevious()
    fun startMediaForUi() = mediaInfo.start()
    fun stopMediaForUi() = mediaInfo.stop()"""
    )
vm.write_text(vs)

music = base/"ui/screens/MusicScreen.kt"
music.write_text("""package com.example.opendash.ui.screens

import android.content.Context
import android.media.AudioManager
import androidx.compose.foundation.Image
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.MusicNote
import androidx.compose.material.icons.filled.Pause
import androidx.compose.material.icons.filled.PlayArrow
import androidx.compose.material.icons.filled.SkipNext
import androidx.compose.material.icons.filled.SkipPrevious
import androidx.compose.material.icons.filled.VolumeDown
import androidx.compose.material.icons.filled.VolumeUp
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.asImageBitmap
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.unit.dp
import androidx.lifecycle.viewmodel.compose.viewModel
import com.example.opendash.media.MediaInfoProvider
import com.example.opendash.viewmodel.DashViewModel

@Composable
fun MusicScreen(vm: DashViewModel = viewModel()) {
    val context = LocalContext.current
    val track by vm.nowPlaying.collectAsState()
    val audio = remember { context.getSystemService(Context.AUDIO_SERVICE) as AudioManager }
    var volume by remember { mutableFloatStateOf(audio.getStreamVolume(AudioManager.STREAM_MUSIC).toFloat()) }
    val maxVolume = remember { audio.getStreamMaxVolume(AudioManager.STREAM_MUSIC).coerceAtLeast(1).toFloat() }
    val access = remember { mutableStateOf(MediaInfoProvider.isAccessGranted(context)) }
    DisposableEffect(vm) {
        vm.startMediaForUi()
        onDispose { vm.stopMediaForUi() }
    }
    LaunchedEffect(Unit) {
        while (true) {
            kotlinx.coroutines.delay(900)
            access.value = MediaInfoProvider.isAccessGranted(context)
            volume = audio.getStreamVolume(AudioManager.STREAM_MUSIC).toFloat()
        }
    }
    Column(
        Modifier.fillMaxSize().background(
            Brush.verticalGradient(listOf(MaterialTheme.colorScheme.surface, MaterialTheme.colorScheme.surfaceContainer))
        ).padding(horizontal = 20.dp, vertical = 16.dp),
        horizontalAlignment = Alignment.CenterHorizontally,
        verticalArrangement = Arrangement.Center
    ) {
        Text("NOW PLAYING", style = MaterialTheme.typography.labelLarge, color = MaterialTheme.colorScheme.primary)
        Spacer(Modifier.height(16.dp))
        Box(
            Modifier.fillMaxWidth().aspectRatio(1f).clip(RoundedCornerShape(24.dp))
                .background(MaterialTheme.colorScheme.surfaceContainerHighest),
            contentAlignment = Alignment.Center
        ) {
            val art = track?.art
            if (art != null && !art.isRecycled) {
                Image(art.asImageBitmap(), contentDescription = "Album artwork", modifier = Modifier.fillMaxSize())
            } else {
                Icon(Icons.Default.MusicNote, contentDescription = null, modifier = Modifier.size(88.dp), tint = MaterialTheme.colorScheme.onSurfaceVariant)
            }
        }
        Spacer(Modifier.height(18.dp))
        Text(track?.title ?: "Nothing playing", style = MaterialTheme.typography.headlineSmall, fontWeight = FontWeight.Bold, textAlign = TextAlign.Center, maxLines = 2)
        Spacer(Modifier.height(4.dp))
        Text(track?.artist ?: "Start Spotify or another music app", style = MaterialTheme.typography.titleMedium, color = MaterialTheme.colorScheme.onSurfaceVariant, textAlign = TextAlign.Center)
        Spacer(Modifier.height(16.dp))
        Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(28.dp)) {
            IconButton(onClick = { vm.mediaPrevious() }, enabled = track != null) { Icon(Icons.Default.SkipPrevious, "Previous track", modifier = Modifier.size(36.dp)) }
            FilledIconButton(onClick = { vm.mediaTogglePlayback() }, enabled = track != null, modifier = Modifier.size(66.dp)) {
                if (track?.isPlaying == true) Icon(Icons.Default.Pause, "Pause", modifier = Modifier.size(36.dp))
                else Icon(Icons.Default.PlayArrow, "Play", modifier = Modifier.size(36.dp))
            }
            IconButton(onClick = { vm.mediaNext() }, enabled = track != null) { Icon(Icons.Default.SkipNext, "Next track", modifier = Modifier.size(36.dp)) }
        }
        Spacer(Modifier.height(14.dp))
        Row(verticalAlignment = Alignment.CenterVertically, modifier = Modifier.fillMaxWidth()) {
            Icon(Icons.Default.VolumeDown, contentDescription = "Lower volume", tint = MaterialTheme.colorScheme.onSurfaceVariant)
            Slider(
                value = volume.coerceIn(0f, maxVolume),
                onValueChange = {
                    volume = it
                    audio.setStreamVolume(AudioManager.STREAM_MUSIC, it.toInt(), 0)
                },
                valueRange = 0f..maxVolume,
                modifier = Modifier.weight(1f)
            )
            Icon(Icons.Default.VolumeUp, contentDescription = "Raise volume", tint = MaterialTheme.colorScheme.onSurfaceVariant)
        }
        Text("PHONE MEDIA VOLUME", style = MaterialTheme.typography.labelSmall, color = MaterialTheme.colorScheme.onSurfaceVariant)
        if (!access.value) {
            Spacer(Modifier.height(14.dp))
            Text("Allow notification access so Daikichi can read Spotify and other active media sessions.", textAlign = TextAlign.Center, color = MaterialTheme.colorScheme.onSurfaceVariant)
            Button(onClick = { context.startActivity(MediaInfoProvider.accessSettingsIntent()) }) { Text("Enable media access") }
        }
    }
}
""")

# Mandatory 526:300 still-image crop workflow. Import is downsampled before crop/save to
# prevent huge camera images from exhausting memory or appearing to time out.
wall = base/"ui/screens/WallpaperScreen.kt"
wall.write_text("""package com.example.opendash.ui.screens

import android.graphics.Bitmap
import android.graphics.BitmapFactory
import android.graphics.ImageDecoder
import android.net.Uri
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.PickVisualMediaRequest
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.foundation.Image
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.asImageBitmap
import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.lifecycle.viewmodel.compose.viewModel
import com.example.opendash.data.DashWallpaperKind
import com.example.opendash.data.DashWallpaperPaths
import com.example.opendash.viewmodel.DashViewModel
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext

private suspend fun decodeWallpaperPreview(context: android.content.Context, uri: Uri): Bitmap? =
    withContext(Dispatchers.IO) {
        runCatching {
            if (android.os.Build.VERSION.SDK_INT >= 28) {
                ImageDecoder.decodeBitmap(ImageDecoder.createSource(context.contentResolver, uri)) { decoder, info, _ ->
                    val scale = minOf(1600f / info.size.width, 1600f / info.size.height, 1f)
                    decoder.setTargetSize((info.size.width * scale).toInt().coerceAtLeast(1), (info.size.height * scale).toInt().coerceAtLeast(1))
                    decoder.allocator = ImageDecoder.ALLOCATOR_SOFTWARE
                }
            } else {
                val bounds = BitmapFactory.Options().apply { inJustDecodeBounds = true }
                context.contentResolver.openInputStream(uri)?.use { BitmapFactory.decodeStream(it, null, bounds) }
                var sample = 1
                while (bounds.outWidth / sample > 1600 || bounds.outHeight / sample > 1600) sample *= 2
                val opts = BitmapFactory.Options().apply { inSampleSize = sample; inPreferredConfig = Bitmap.Config.RGB_565 }
                context.contentResolver.openInputStream(uri)?.use { BitmapFactory.decodeStream(it, null, opts) }
            }
        }.getOrNull()
    }

@Composable
fun WallpaperScreen(vm: DashViewModel = viewModel()) {
    val context = LocalContext.current
    val ui by vm.ui.collectAsState()
    var selectedUri by remember { mutableStateOf<Uri?>(null) }
    var sourcePreview by remember { mutableStateOf<Bitmap?>(null) }
    var cropX by remember { mutableFloatStateOf(0f) }
    var cropY by remember { mutableFloatStateOf(0f) }
    var loadingPreview by remember { mutableStateOf(false) }
    val picker = rememberLauncherForActivityResult(ActivityResultContracts.PickVisualMedia()) { uri ->
        if (uri != null) {
            selectedUri = uri
            loadingPreview = true
        }
    }
    LaunchedEffect(selectedUri) {
        val uri = selectedUri ?: return@LaunchedEffect
        sourcePreview?.recycle()
        sourcePreview = decodeWallpaperPreview(context, uri)
        cropX = 0f
        cropY = 0f
        loadingPreview = false
    }
    DisposableEffect(Unit) {
        onDispose { sourcePreview?.recycle(); sourcePreview = null }
    }
    Column(
        Modifier.fillMaxSize().background(MaterialTheme.colorScheme.background)
            .padding(horizontal = 18.dp, vertical = 16.dp),
        verticalArrangement = Arrangement.spacedBy(14.dp)
    ) {
        Column(verticalArrangement = Arrangement.spacedBy(4.dp)) {
            Text("PERSONALISE YOUR DASH", color = MaterialTheme.colorScheme.primary, fontSize = 11.sp, fontWeight = FontWeight.Bold, letterSpacing = 1.5.sp)
            Text("Wallpaper", color = MaterialTheme.colorScheme.onBackground, fontSize = 28.sp, fontWeight = FontWeight.Bold)
            Text("Crop every image to the Tripper display before saving.", color = MaterialTheme.colorScheme.onSurfaceVariant, fontSize = 13.sp)
        }
        if (sourcePreview != null) {
            Card(shape = RoundedCornerShape(22.dp), colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.surfaceContainerHigh)) {
                Column(Modifier.fillMaxWidth().padding(14.dp), verticalArrangement = Arrangement.spacedBy(10.dp)) {
                    Text("TRIPPER PREVIEW · 526 × 300", color = MaterialTheme.colorScheme.primary, fontSize = 11.sp, fontWeight = FontWeight.Bold)
                    Box(Modifier.fillMaxWidth().aspectRatio(526f / 300f).clip(RoundedCornerShape(14.dp)).background(MaterialTheme.colorScheme.surface)) {
                        Image(
                            bitmap = sourcePreview!!.asImageBitmap(),
                            contentDescription = "Wallpaper crop preview",
                            modifier = Modifier.fillMaxSize(),
                            contentScale = ContentScale.Crop,
                            alignment = androidx.compose.ui.BiasAlignment(cropX, cropY)
                        )
                    }
                    Text("Horizontal framing", fontWeight = FontWeight.SemiBold)
                    Slider(value = cropX, onValueChange = { cropX = it }, valueRange = -1f..1f)
                    Text("Vertical framing", fontWeight = FontWeight.SemiBold)
                    Slider(value = cropY, onValueChange = { cropY = it }, valueRange = -1f..1f)
                    Row(horizontalArrangement = Arrangement.spacedBy(10.dp)) {
                        OutlinedButton(onClick = { selectedUri = null; sourcePreview?.recycle(); sourcePreview = null }, modifier = Modifier.weight(1f)) { Text("Cancel") }
                        Button(
                            onClick = { selectedUri?.let { vm.setWallpaperFromUri(it, cropX, cropY) } },
                            modifier = Modifier.weight(1f),
                            enabled = !ui.wallpaperSaving && !loadingPreview
                        ) { Text(if (ui.wallpaperSaving) "Saving…" else "Use this crop") }
                    }
                }
            }
        } else {
            Card(shape = RoundedCornerShape(22.dp), colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.surfaceContainerHigh)) {
                Column(Modifier.fillMaxWidth().padding(16.dp), verticalArrangement = Arrangement.spacedBy(12.dp)) {
                    Text(if (ui.wallpaperPath == null) "No custom wallpaper" else "Wallpaper saved for your Tripper", fontWeight = FontWeight.SemiBold)
                    if (ui.wallpaperPath != null && ui.wallpaperKind != DashWallpaperKind.VIDEO) {
                        val saved = remember(ui.wallpaperPath) { BitmapFactory.decodeFile(ui.wallpaperPath)?.asImageBitmap() }
                        if (saved != null) Image(saved, contentDescription = "Current Tripper wallpaper", modifier = Modifier.fillMaxWidth().aspectRatio(526f/300f).clip(RoundedCornerShape(14.dp)), contentScale = ContentScale.FillBounds)
                    }
                    Button(onClick = { picker.launch(PickVisualMediaRequest(ActivityResultContracts.PickVisualMedia.ImageOnly)) }, modifier = Modifier.fillMaxWidth(), enabled = !ui.wallpaperSaving) {
                        Text(if (loadingPreview) "Preparing preview…" else "Choose wallpaper")
                    }
                    if (ui.wallpaperPath != null) OutlinedButton(onClick = { vm.clearWallpaper() }, modifier = Modifier.fillMaxWidth(), enabled = !ui.wallpaperSaving) { Text("Remove wallpaper") }
                }
            }
        }
        ui.wallpaperError?.let { Text(it, color = MaterialTheme.colorScheme.error, fontSize = 12.sp) }
        if (loadingPreview) LinearProgressIndicator(Modifier.fillMaxWidth())
        Text("Images are resized and cropped before being sent to the dash, reducing memory use and import delays.", color = MaterialTheme.colorScheme.onSurfaceVariant, fontSize = 12.sp)
    }
}
""")

# Downsample image decoding in the persistent wallpaper store before allocating a bitmap.
store = base/"data/DashWallpaperStore.kt"
st = store.read_text()
start = st.index("    private fun decode(uri: Uri): Bitmap {")
end = st.index("\n    private fun renderToDash(", start)
st = st[:start] + """    private fun decode(uri: Uri): Bitmap {
        val maxSide = 1600
        return if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.P) {
            val src = ImageDecoder.createSource(context.contentResolver, uri)
            ImageDecoder.decodeBitmap(src) { decoder, info, _ ->
                val scale = minOf(maxSide.toFloat() / info.size.width, maxSide.toFloat() / info.size.height, 1f)
                decoder.setTargetSize(
                    (info.size.width * scale).toInt().coerceAtLeast(1),
                    (info.size.height * scale).toInt().coerceAtLeast(1),
                )
                decoder.allocator = ImageDecoder.ALLOCATOR_SOFTWARE
                decoder.isMutableRequired = false
            }
        } else {
            val bounds = BitmapFactory.Options().apply { inJustDecodeBounds = true }
            context.contentResolver.openInputStream(uri).use { input ->
                requireNotNull(input) { "Unable to open wallpaper image" }
                BitmapFactory.decodeStream(input, null, bounds)
            }
            var sample = 1
            while (bounds.outWidth / sample > maxSide || bounds.outHeight / sample > maxSide) sample *= 2
            val options = BitmapFactory.Options().apply {
                inSampleSize = sample
                inPreferredConfig = Bitmap.Config.RGB_565
            }
            context.contentResolver.openInputStream(uri).use { input ->
                requireNotNull(BitmapFactory.decodeStream(input, null, options)) { "Unable to decode wallpaper image" }
            }
        }
    }
""" + st[end:]
store.write_text(st)


# Tripper idle lock-screen overlay: subtle gold clock and live GPS position on top
# of the user's wallpaper. This is drawn into the actual 526x300 H.264 dash frame,
# not merely into the phone preview.
vm_file = base/"viewmodel/DashViewModel.kt"
vm_src = vm_file.read_text()
if "drawDaikichiIdleLockscreen(canvas" not in vm_src:
    vm_src = vm_src.replace(
        """            drawCallOverlay(canvas, bmp.width, bmp.height)
            return""",
        """            drawDaikichiIdleLockscreen(canvas, loc?.latitude, loc?.longitude)
            drawCallOverlay(canvas, bmp.width, bmp.height)
            return""",
        1
    )
    anchor = "    private val callOverlayBackground by lazy {"
    overlay = """    private val idleClockPaint by lazy {
        android.graphics.Paint(android.graphics.Paint.ANTI_ALIAS_FLAG).apply {
            color = 0xFFE5BD70.toInt()
            textSize = 25f
            typeface = android.graphics.Typeface.create("sans-serif-medium", android.graphics.Typeface.NORMAL)
            setShadowLayer(5f, 0f, 1f, 0x99000000.toInt())
        }
    }
    private val idleMetaPaint by lazy {
        android.graphics.Paint(android.graphics.Paint.ANTI_ALIAS_FLAG).apply {
            color = 0xE6FFFFFF.toInt()
            textSize = 10f
            typeface = android.graphics.Typeface.create("sans-serif", android.graphics.Typeface.NORMAL)
            setShadowLayer(3f, 0f, 1f, 0xCC000000.toInt())
        }
    }
    private val idleScrimPaint by lazy {
        android.graphics.Paint(android.graphics.Paint.ANTI_ALIAS_FLAG).apply {
            color = 0x55070B12
        }
    }

    private fun drawDaikichiIdleLockscreen(canvas: Canvas, latitude: Double?, longitude: Double?) {
        val w = canvas.width.toFloat()
        val h = canvas.height.toFloat()
        // Small translucent lower-left glass panel; most of the wallpaper remains clear.
        canvas.drawRoundRect(12f, h - 66f, 178f, h - 10f, 9f, 9f, idleScrimPaint)
        val now = java.text.SimpleDateFormat("h:mm", java.util.Locale.getDefault())
            .format(java.util.Date())
        canvas.drawText(now, 22f, h - 36f, idleClockPaint)
        val date = java.text.SimpleDateFormat("EEE, d MMM", java.util.Locale.getDefault())
            .format(java.util.Date())
        canvas.drawText(date, 23f, h - 20f, idleMetaPaint)
        val position = if (latitude != null && longitude != null)
            String.format(java.util.Locale.US, "%.3f°, %.3f°", latitude, longitude)
        else "Waiting for GPS"
        canvas.drawText(position, w - 12f, h - 15f, idleMetaPaint.apply {
            textAlign = android.graphics.Paint.Align.RIGHT
        })
        idleMetaPaint.textAlign = android.graphics.Paint.Align.LEFT
    }

"""
    if anchor not in vm_src:
        raise SystemExit("Unable to locate call overlay anchor for idle lock-screen renderer")
    vm_src = vm_src.replace(anchor, overlay + anchor, 1)
    vm_file.write_text(vm_src)


# Tripper idle media screen: render active phone media metadata into the actual dash frame.
# Navigation retains priority whenever a destination/route is active. When navigation is
# absent, active media replaces the wallpaper; when media disappears, wallpaper returns.
vm_file = base/"viewmodel/DashViewModel.kt"
vm_src = vm_file.read_text()
old_idle = """        if (route == null && destLat == null && destLng == null) {
            val canvas = Canvas(bmp)
            idleRenderer.draw(
                canvas,
                _ui.value.wallpaperPath,
                _ui.value.wallpaperKind,
                _ui.value.wallpaperCropX,
                _ui.value.wallpaperCropY,
                _ui.value.wallpaperFit,
            )
            drawDaikichiIdleLockscreen(canvas, loc?.latitude, loc?.longitude)
            drawCallOverlay(canvas, bmp.width, bmp.height)
            return
        }"""
new_idle = """        if (route == null && destLat == null && destLng == null) {
            val canvas = Canvas(bmp)
            val media = mediaInfo.nowPlaying.value
            if (media != null) {
                drawDaikichiMediaScreen(canvas, media.title, media.artist, media.album, media.art)
            } else {
                idleRenderer.draw(
                    canvas,
                    _ui.value.wallpaperPath,
                    _ui.value.wallpaperKind,
                    _ui.value.wallpaperCropX,
                    _ui.value.wallpaperCropY,
                    _ui.value.wallpaperFit,
                )
                drawDaikichiIdleLockscreen(canvas, loc?.latitude, loc?.longitude)
            }
            drawCallOverlay(canvas, bmp.width, bmp.height)
            return
        }"""
if old_idle not in vm_src:
    raise SystemExit("Unable to locate patched idle wallpaper branch for media display")
vm_src = vm_src.replace(old_idle, new_idle, 1)

old_sig = """                append(wallpaperFrameRevision)
            } else {
                append("nav")"""
new_sig = """                append(wallpaperFrameRevision)
                mediaInfo.nowPlaying.value?.let { media ->
                    append("media:")
                    append(media.title)
                    append(media.artist)
                    append(media.album)
                    append(media.art?.generationId ?: 0)
                }
            } else {
                append("nav")"""
if old_sig not in vm_src:
    raise SystemExit("Unable to locate idle frame signature for media invalidation")
vm_src = vm_src.replace(old_sig, new_sig, 1)

anchor = "    private val callOverlayBackground by lazy {"
media_draw = """    private val daikichiMediaBackground by lazy {
        android.graphics.Paint(android.graphics.Paint.ANTI_ALIAS_FLAG).apply { color = 0xFF090D14.toInt() }
    }
    private val daikichiMediaPanel by lazy {
        android.graphics.Paint(android.graphics.Paint.ANTI_ALIAS_FLAG).apply { color = 0xFF151E2A.toInt() }
    }
    private val daikichiMediaGold by lazy {
        android.graphics.Paint(android.graphics.Paint.ANTI_ALIAS_FLAG).apply {
            color = 0xFFE5BD70.toInt()
            textSize = 11f
            typeface = android.graphics.Typeface.create("sans-serif-medium", android.graphics.Typeface.NORMAL)
            letterSpacing = 0.08f
        }
    }
    private val daikichiMediaTitle by lazy {
        android.graphics.Paint(android.graphics.Paint.ANTI_ALIAS_FLAG).apply {
            color = android.graphics.Color.WHITE
            textSize = 25f
            typeface = android.graphics.Typeface.create("sans-serif-medium", android.graphics.Typeface.BOLD)
        }
    }
    private val daikichiMediaArtist by lazy {
        android.graphics.Paint(android.graphics.Paint.ANTI_ALIAS_FLAG).apply {
            color = 0xFFB8C3D1.toInt()
            textSize = 15f
            typeface = android.graphics.Typeface.create("sans-serif", android.graphics.Typeface.NORMAL)
        }
    }
    private val daikichiMediaHint by lazy {
        android.graphics.Paint(android.graphics.Paint.ANTI_ALIAS_FLAG).apply {
            color = 0xFF8290A2.toInt()
            textSize = 10f
            typeface = android.graphics.Typeface.create("sans-serif", android.graphics.Typeface.NORMAL)
        }
    }

    private fun drawDaikichiMediaScreen(
        canvas: Canvas,
        title: String,
        artist: String,
        album: String,
        artwork: Bitmap?,
    ) {
        val w = canvas.width.toFloat()
        val h = canvas.height.toFloat()
        canvas.drawColor(0xFF090D14.toInt())
        canvas.drawRoundRect(14f, 14f, w - 14f, h - 14f, 15f, 15f, daikichiMediaPanel)
        val artSize = (h - 52f).coerceAtMost(244f)
        val artLeft = 28f
        val artTop = (h - artSize) / 2f
        val artRect = android.graphics.RectF(artLeft, artTop, artLeft + artSize, artTop + artSize)
        if (artwork != null && !artwork.isRecycled) {
            val save = canvas.save()
            val clip = android.graphics.Path().apply { addRoundRect(artRect, 10f, 10f, android.graphics.Path.Direction.CW) }
            canvas.clipPath(clip)
            val scale = maxOf(artSize / artwork.width, artSize / artwork.height)
            val dw = artwork.width * scale
            val dh = artwork.height * scale
            val dst = android.graphics.RectF(
                artLeft + (artSize - dw) / 2f,
                artTop + (artSize - dh) / 2f,
                artLeft + (artSize + dw) / 2f,
                artTop + (artSize + dh) / 2f,
            )
            canvas.drawBitmap(artwork, null, dst, null)
            canvas.restoreToCount(save)
        } else {
            canvas.drawRoundRect(artRect, 10f, 10f, daikichiMediaBackground)
            val note = android.graphics.Paint(android.graphics.Paint.ANTI_ALIAS_FLAG).apply {
                color = 0xFFE5BD70.toInt()
                textSize = 66f
                textAlign = android.graphics.Paint.Align.CENTER
            }
            canvas.drawText("♫", artRect.centerX(), artRect.centerY() + 22f, note)
        }
        val textLeft = artLeft + artSize + 25f
        val textRight = w - 28f
        canvas.drawText("NOW PLAYING", textLeft, 48f, daikichiMediaGold)
        fun clipped(value: String, paint: android.graphics.Paint, maxWidth: Float): String {
            if (paint.measureText(value) <= maxWidth) return value
            var result = value
            while (result.isNotEmpty() && paint.measureText(result + "…") > maxWidth) result = result.dropLast(1)
            return result + "…"
        }
        canvas.drawText(clipped(title.ifBlank { "Unknown track" }, daikichiMediaTitle, textRight - textLeft), textLeft, h * 0.48f, daikichiMediaTitle)
        canvas.drawText(clipped(artist.ifBlank { album }, daikichiMediaArtist, textRight - textLeft), textLeft, h * 0.48f + 27f, daikichiMediaArtist)
        canvas.drawText("MEDIA FROM PHONE", textLeft, h - 34f, daikichiMediaHint)
        canvas.drawText("Use phone controls for playback", textLeft, h - 20f, daikichiMediaHint)
    }

"""
if anchor not in vm_src:
    raise SystemExit("Unable to locate renderer insertion point for Tripper media screen")
vm_src = vm_src.replace(anchor, media_draw + anchor, 1)
vm_file.write_text(vm_src)


# Joystick learn mode: capture actual Tripper button bytes rather than guessing
# undocumented centre/down codes. Up is deliberately not learnable.
vm_file = base/"viewmodel/DashViewModel.kt"
vm_src = vm_file.read_text()
if "joystickLearnTarget" not in vm_src:
    vm_src = vm_src.replace(
        "    val lastButton: String? = null,",
        "    val lastButton: String? = null,\n    val joystickLearnTarget: String? = null,\n    val joystickLearnedCodes: Map<String, Int> = emptyMap(),",
        1
    )
    vm_src = vm_src.replace(
        "    private val mediaInfo = MediaInfoProvider(app)",
        """    private val mediaInfo = MediaInfoProvider(app)
    private val joystickPrefs = app.getSharedPreferences("daikichi_joystick", Application.MODE_PRIVATE)

    init {
        val learned = listOf("centre", "down", "left", "right").mapNotNull { action ->
            joystickPrefs.getInt(action, -1).takeIf { it >= 0 }?.let { action to it }
        }.toMap()
        _ui.value = _ui.value.copy(joystickLearnedCodes = learned)
    }

    fun startJoystickLearning(action: String) {
        if (action !in setOf("centre", "down", "left", "right")) return
        _ui.value = _ui.value.copy(joystickLearnTarget = action, lastButton = "Press the ${action} joystick direction on the Tripper")
    }"""
    )
    vm_src = vm_src.replace(
        """        session.onButton = { btn ->
            val code = btn.toInt() and 0xFF""",
        """        session.onButton = { btn ->
            val code = btn.toInt() and 0xFF
            val learnTarget = _ui.value.joystickLearnTarget
            if (learnTarget != null) {
                joystickPrefs.edit().putInt(learnTarget, code).apply()
                val learned = _ui.value.joystickLearnedCodes + (learnTarget to code)
                _ui.value = _ui.value.copy(
                    joystickLearnTarget = null,
                    joystickLearnedCodes = learned,
                    lastButton = "Learned ${learnTarget}: 0x%02X".format(code),
                )
            } else {"""
    )
    vm_src = vm_src.replace(
        """            _ui.value = _ui.value.copy(lastButton = label)
        }
    }""",
        """            _ui.value = _ui.value.copy(lastButton = label)
            }
        }
    }""",
        1
    )
    vm_file.write_text(vm_src)

# Add a compact learn panel to Settings. The physical Up command stays fixed.
settings_file = base/"ui/screens/SettingsScreen.kt"
settings_src = settings_file.read_text()
anchor = """        SectionLabel("During a ride")
        SettingsGroup(padding = 6.dp) {"""
if "SectionLabel(\"Tripper joystick\")" not in settings_src:
    if anchor not in settings_src:
        raise SystemExit("Unable to locate Settings ride section for joystick controls")
    panel = """        SectionLabel("Tripper joystick")
        SettingsGroup(padding = 6.dp) {
            listOf("centre", "down", "left", "right").forEachIndexed { index, action ->
                val code = dashUi.joystickLearnedCodes[action]
                SettingRow(
                    OpenDashIcons.Dash,
                    action.replaceFirstChar { it.uppercase() } + " direction",
                    if (dashUi.joystickLearnTarget == action) "Press this direction on the Tripper now…"
                    else code?.let { "Learned · 0x%02X".format(it) } ?: "Not learned yet",
                    control = {
                        OpenDashBtn(
                            if (dashUi.joystickLearnTarget == action) "Listening" else "Learn",
                            onClick = { dashViewModel.startJoystickLearning(action) },
                            variant = BtnVariant.Secondary,
                            size = BtnSize.Sm,
                        )
                    },
                    last = index == 3,
                )
                if (index != 3) SettingsDivider(Modifier.padding(horizontal = 6.dp))
            }
        }
        Text(
            "Up remains reserved for the fixed exit-cast action. Learn mode records the raw Tripper event; it does not assign an action until the mapping is verified.",
            color = MaterialTheme.colorScheme.onSurfaceVariant,
            fontSize = 11.sp,
            modifier = Modifier.padding(horizontal = 4.dp, vertical = 6.dp),
        )

"""
    settings_src = settings_src.replace(anchor, panel + anchor, 1)
    settings_file.write_text(settings_src)


# Joystick navigation/music mode: use the learned physical key codes in both display modes.
# Down toggles the Tripper display without touching the Wi-Fi session or media session.
vm_file = base/"viewmodel/DashViewModel.kt"
vm_src = vm_file.read_text()

if "val showMusicScreen: Boolean = false" not in vm_src:
    needle = "    val joystickLearnedCodes: Map<String, Int> = emptyMap(),"
    if needle not in vm_src:
        raise SystemExit("Joystick state anchor missing; cannot add display mode safely")
    vm_src = vm_src.replace(needle, needle + "\n    val showMusicScreen: Boolean = false,", 1)

if "@Volatile private var showMusicScreen = false" not in vm_src:
    needle = "    @Volatile private var route: Route? = null"
    if needle not in vm_src:
        raise SystemExit("Route state anchor missing; cannot add display mode safely")
    vm_src = vm_src.replace(needle, needle + "\n    @Volatile private var showMusicScreen = false", 1)

# Replace the complete button callback so the same physical directions have
# mode-specific actions: map zoom while navigating; track controls on Music.
start = vm_src.find("        session.onButton = { btn ->")
end_marker = "\n        }\n    }\n\n    private fun refreshStage()"
end = vm_src.find(end_marker, start)
if start < 0 or end < 0:
    raise SystemExit("Unable to locate complete Tripper joystick callback")
callback = """        session.onButton = { btn ->
            val code = btn.toInt() and 0xFF
            val learnTarget = _ui.value.joystickLearnTarget
            if (learnTarget != null) {
                joystickPrefs.edit().putInt(learnTarget, code).apply()
                val learned = _ui.value.joystickLearnedCodes + (learnTarget to code)
                _ui.value = _ui.value.copy(
                    joystickLearnTarget = null,
                    joystickLearnedCodes = learned,
                    lastButton = "Learned ${learnTarget}: 0x%02X".format(code),
                )
            } else {
                val leftCode = joystickPrefs.getInt("left", BTN_MEDIA_PREVIOUS)
                val rightCode = joystickPrefs.getInt("right", BTN_MEDIA_NEXT)
                val downCode = joystickPrefs.getInt("down", -1)
                val centreCode = joystickPrefs.getInt("centre", -1)
                val call = CallInfoProvider.incomingCall.value
                val label = when {
                    call?.incoming == true && code == BTN_CALL_ANSWER -> {
                        answerCall(call)
                        "Call answered"
                    }
                    call != null && code == BTN_CALL_REJECT -> {
                        endCall(call)
                        if (call.incoming) "Call rejected" else "Call ended"
                    }
                    downCode >= 0 && code == downCode -> {
                        showMusicScreen = !showMusicScreen
                        lastSignature = ""
                        _ui.update { it.copy(showMusicScreen = showMusicScreen) }
                        if (showMusicScreen) "Music display" else "Navigation display"
                    }
                    showMusicScreen && centreCode >= 0 && code == centreCode -> {
                        if (mediaInfo.togglePlayback()) "Play / pause" else "No active media session"
                    }
                    showMusicScreen && code == leftCode -> {
                        mediaInfo.skipPrevious()
                        "Previous track"
                    }
                    showMusicScreen && code == rightCode -> {
                        mediaInfo.skipNext()
                        "Next track"
                    }
                    !showMusicScreen && code == leftCode -> {
                        zoomIn()
                        "Zoom in"
                    }
                    !showMusicScreen && code == rightCode -> {
                        zoomOut()
                        "Zoom out"
                    }
                    else -> "code 0x${code.toString(16).uppercase()}"
                }
                _ui.value = _ui.value.copy(lastButton = label, showMusicScreen = showMusicScreen)
            }
        }"""
vm_src = vm_src[:start] + callback + vm_src[end + len("\n        }"): ]
# The replacement above leaves the enclosing init close in place.
# Show the Music frame even while a route is active; otherwise keep normal nav/wallpaper rendering.
old_frame = """        if (route == null && destLat == null && destLng == null) {
            val canvas = Canvas(bmp)
            val media = mediaInfo.nowPlaying.value
            if (media != null) {
                drawDaikichiMediaScreen(canvas, media.title, media.artist, media.album, media.art)
            } else {
                idleRenderer.draw(
                    canvas,
                    _ui.value.wallpaperPath,
                    _ui.value.wallpaperKind,
                    _ui.value.wallpaperCropX,
                    _ui.value.wallpaperCropY,
                    _ui.value.wallpaperFit,
                )
                drawDaikichiIdleLockscreen(canvas, loc?.latitude, loc?.longitude)
            }
            drawCallOverlay(canvas, bmp.width, bmp.height)
            return
        }"""
new_frame = """        if (showMusicScreen || (route == null && destLat == null && destLng == null)) {
            val canvas = Canvas(bmp)
            if (showMusicScreen) {
                val media = mediaInfo.nowPlaying.value
                drawDaikichiMediaScreen(
                    canvas,
                    media?.title ?: "No music playing",
                    media?.artist ?: "Start Spotify or another music app",
                    media?.album.orEmpty(),
                    media?.art,
                )
            } else {
                idleRenderer.draw(
                    canvas,
                    _ui.value.wallpaperPath,
                    _ui.value.wallpaperKind,
                    _ui.value.wallpaperCropX,
                    _ui.value.wallpaperCropY,
                    _ui.value.wallpaperFit,
                )
                drawDaikichiIdleLockscreen(canvas, loc?.latitude, loc?.longitude)
            }
            drawCallOverlay(canvas, bmp.width, bmp.height)
            return
        }"""
if old_frame not in vm_src:
    raise SystemExit("Patched media/wallpaper render branch not found")
vm_src = vm_src.replace(old_frame, new_frame, 1)

# Include display mode and track metadata in the frame cache key so a joystick
# switch or a song change redraws immediately, even with a navigation route active.
vm_src = vm_src.replace(
    'if (r == null && dLat == null && dLng == null) {\n                append("idle:${_ui.value.wallpaperPath}")',
    'if (_ui.value.showMusicScreen || (r == null && dLat == null && dLng == null)) {\n                append(if (_ui.value.showMusicScreen) "music:" else "idle:")\n                append(_ui.value.wallpaperPath)'
    , 1
)
if 'append("media:")' not in vm_src:
    needle = "                append(wallpaperFrameRevision)\n            } else {"
    if needle in vm_src:
        vm_src = vm_src.replace(needle, """                append(wallpaperFrameRevision)
                mediaInfo.nowPlaying.value?.let { media ->
                    append("media:")
                    append(media.title)
                    append(media.artist)
                    append(media.album)
                    append(media.art?.generationId ?: 0)
                    append(media.isPlaying)
                }
            } else {""", 1)
vm_file.write_text(vm_src)


# ── Tripper music visual refresh + in-app OpenStreetMap place search ───────────
# Keep the phone Home UI and the already-working joystick mappings untouched.
models = base/"media/MediaModels.kt"
model_src = models.read_text()
if "val durationMs: Long" not in model_src:
    model_src = model_src.replace(
        "    val isPlaying: Boolean = false,\n)",
        """    val isPlaying: Boolean = false,
    val durationMs: Long = 0L,
    val positionMs: Long = 0L,
    val playbackSpeed: Float = 1f,
    val positionUpdatedAtMs: Long = 0L,
)"""
    )
models.write_text(model_src)

provider = base/"media/MediaInfoProvider.kt"
ps = provider.read_text()
ps = ps.replace(
    "lastRequestedPlayback?.takeIf { it != observedPlaying }?.not() ?: !observedPlaying",
    "lastRequestedPlayback?.takeIf { it != observedPlaying } ?: !observedPlaying"
)
ps = ps.replace(
    "_nowPlaying.value = NowPlaying(title, album, artist, art, controller?.playbackState?.state == PlaybackState.STATE_PLAYING)",
    """val playback = controller?.playbackState
        val duration = metadata.getLong(MediaMetadata.METADATA_KEY_DURATION).coerceAtLeast(0L)
        _nowPlaying.value = NowPlaying(
            title, album, artist, art,
            playback?.state == PlaybackState.STATE_PLAYING,
            duration,
            playback?.position?.coerceAtLeast(0L) ?: 0L,
            playback?.playbackSpeed ?: 1f,
            android.os.SystemClock.elapsedRealtime(),
        )"""
)
provider.write_text(ps)

vm_file = base/"viewmodel/DashViewModel.kt"
vm_src = vm_file.read_text()
draw_start = vm_src.find("    private fun drawDaikichiMediaScreen(")
draw_end = vm_src.find("    private val callOverlayBackground", draw_start)
if draw_start < 0 or draw_end < 0:
    raise SystemExit("Cannot locate Tripper music renderer for safe replacement")
new_draw = """    private fun drawDaikichiMediaScreen(
        canvas: Canvas,
        title: String,
        artist: String,
        album: String,
        artwork: Bitmap?,
    ) {
        val w = canvas.width.toFloat()
        val h = canvas.height.toFloat()
        val bg = android.graphics.Paint(android.graphics.Paint.ANTI_ALIAS_FLAG or android.graphics.Paint.FILTER_BITMAP_FLAG)
        canvas.drawColor(0xFF080C13.toInt())
        if (artwork != null && !artwork.isRecycled && artwork.width > 0 && artwork.height > 0) {
            runCatching {
                val tiny = Bitmap.createScaledBitmap(artwork, 22, 13, true)
                val blurred = Bitmap.createScaledBitmap(tiny, w.toInt(), h.toInt(), true)
                canvas.drawBitmap(blurred, null, android.graphics.RectF(0f, 0f, w, h), bg)
                if (tiny !== artwork && !tiny.isRecycled) tiny.recycle()
                if (blurred !== tiny && blurred !== artwork && !blurred.isRecycled) blurred.recycle()
            }
        }
        canvas.drawRect(0f, 0f, w, h, android.graphics.Paint().apply { color = 0xB900070F.toInt() })

        val centerX = w / 2f
        val artSize = 132f
        val artRect = android.graphics.RectF(centerX - artSize / 2f, 12f, centerX + artSize / 2f, 12f + artSize)
        if (artwork != null && !artwork.isRecycled && artwork.width > 0 && artwork.height > 0) {
            val save = canvas.save()
            canvas.clipPath(android.graphics.Path().apply {
                addRoundRect(artRect, 9f, 9f, android.graphics.Path.Direction.CW)
            })
            val scale = minOf(artSize / artwork.width, artSize / artwork.height)
            val dw = artwork.width * scale
            val dh = artwork.height * scale
            val dst = android.graphics.RectF(
                centerX - dw / 2f, artRect.centerY() - dh / 2f,
                centerX + dw / 2f, artRect.centerY() + dh / 2f
            )
            canvas.drawBitmap(artwork, null, dst, bg)
            canvas.restoreToCount(save)
        } else {
            canvas.drawRoundRect(artRect, 9f, 9f, daikichiMediaPanel)
            val note = android.graphics.Paint(android.graphics.Paint.ANTI_ALIAS_FLAG).apply {
                color = 0xFFE5BD70.toInt(); textSize = 52f; textAlign = android.graphics.Paint.Align.CENTER
            }
            canvas.drawText("♫", centerX, artRect.centerY() + 18f, note)
        }

        fun centered(text: String, y: Float, paint: android.graphics.Paint, maxWidth: Float = w - 32f) {
            var value = text
            while (value.isNotEmpty() && paint.measureText(value) > maxWidth) value = value.dropLast(1)
            if (value != text) value += "…"
            paint.textAlign = android.graphics.Paint.Align.CENTER
            canvas.drawText(value, centerX, y, paint)
        }
        val titlePaint = android.graphics.Paint(android.graphics.Paint.ANTI_ALIAS_FLAG).apply {
            color = android.graphics.Color.WHITE; textSize = 18f
            typeface = android.graphics.Typeface.create("sans-serif-medium", android.graphics.Typeface.BOLD)
        }
        val artistPaint = android.graphics.Paint(android.graphics.Paint.ANTI_ALIAS_FLAG).apply {
            color = 0xFFE0E7F0.toInt(); textSize = 12f
            typeface = android.graphics.Typeface.create("sans-serif", android.graphics.Typeface.NORMAL)
        }
        centered(title.ifBlank { "Unknown track" }, 165f, titlePaint)
        centered(artist.ifBlank { album }, 183f, artistPaint)

        val media = mediaInfo.nowPlaying.value
        val duration = media?.durationMs?.coerceAtLeast(0L) ?: 0L
        val elapsed = if (media == null) 0L else {
            val extra = if (media.isPlaying) ((android.os.SystemClock.elapsedRealtime() - media.positionUpdatedAtMs).coerceAtLeast(0L) * media.playbackSpeed).toLong() else 0L
            (media.positionMs + extra).coerceIn(0L, if (duration > 0L) duration else Long.MAX_VALUE)
        }
        val barLeft = 46f
        val barRight = w - 46f
        val barY = 211f
        val trackPaint = android.graphics.Paint(android.graphics.Paint.ANTI_ALIAS_FLAG).apply {
            color = 0x77FFFFFF.toInt(); strokeWidth = 3.5f; strokeCap = android.graphics.Paint.Cap.ROUND
        }
        val progressPaint = android.graphics.Paint(android.graphics.Paint.ANTI_ALIAS_FLAG).apply {
            color = 0xFFE5BD70.toInt(); strokeWidth = 3.5f; strokeCap = android.graphics.Paint.Cap.ROUND
        }
        canvas.drawLine(barLeft, barY, barRight, barY, trackPaint)
        val fraction = if (duration > 0L) (elapsed.toFloat() / duration).coerceIn(0f, 1f) else 0f
        canvas.drawLine(barLeft, barY, barLeft + (barRight - barLeft) * fraction, barY, progressPaint)

        fun time(ms: Long): String {
            val sec = (ms / 1000L).coerceAtLeast(0L)
            return "%d:%02d".format(sec / 60L, sec % 60L)
        }
        val timePaint = android.graphics.Paint(android.graphics.Paint.ANTI_ALIAS_FLAG).apply {
            color = 0xFFE0E7F0.toInt(); textSize = 10f
            typeface = android.graphics.Typeface.create("sans-serif", android.graphics.Typeface.NORMAL)
        }
        timePaint.textAlign = android.graphics.Paint.Align.LEFT
        canvas.drawText(time(elapsed), barLeft, 229f, timePaint)
        timePaint.textAlign = android.graphics.Paint.Align.RIGHT
        canvas.drawText(if (duration > 0L) time(duration) else "--:--", barRight, 229f, timePaint)

        val controlY = 265f
        val iconPaint = android.graphics.Paint(android.graphics.Paint.ANTI_ALIAS_FLAG).apply {
            color = android.graphics.Color.WHITE; style = android.graphics.Paint.Style.FILL
        }
        val mutedPaint = android.graphics.Paint(android.graphics.Paint.ANTI_ALIAS_FLAG).apply {
            color = 0xFFE5BD70.toInt(); style = android.graphics.Paint.Style.FILL
        }
        fun triangle(cx: Float, cy: Float, direction: Int, paint: android.graphics.Paint) {
            val path = android.graphics.Path()
            if (direction < 0) {
                path.moveTo(cx + 8f, cy - 10f); path.lineTo(cx - 7f, cy); path.lineTo(cx + 8f, cy + 10f)
            } else {
                path.moveTo(cx - 8f, cy - 10f); path.lineTo(cx + 7f, cy); path.lineTo(cx - 8f, cy + 10f)
            }
            path.close(); canvas.drawPath(path, paint)
        }
        val prevX = centerX - 66f
        val nextX = centerX + 66f
        canvas.drawRect(prevX - 12f, controlY - 10f, prevX - 9f, controlY + 10f, iconPaint)
        triangle(prevX + 1f, controlY, -1, iconPaint)
        canvas.drawCircle(centerX, controlY, 19f, mutedPaint)
        if (media?.isPlaying == true) {
            val pausePaint = android.graphics.Paint().apply { color = 0xFF111827.toInt() }
            canvas.drawRoundRect(centerX - 7f, controlY - 9f, centerX - 2f, controlY + 9f, 1f, 1f, pausePaint)
            canvas.drawRoundRect(centerX + 2f, controlY - 9f, centerX + 7f, controlY + 9f, 1f, 1f, pausePaint)
        } else {
            triangle(centerX + 2f, controlY, 1, android.graphics.Paint().apply { color = 0xFF111827.toInt() })
        }
        triangle(nextX - 1f, controlY, 1, iconPaint)
        canvas.drawRect(nextX + 9f, controlY - 10f, nextX + 12f, controlY + 10f, iconPaint)
    }

"""
vm_src = vm_src[:draw_start] + new_draw + vm_src[draw_end:]
vm_file.write_text(vm_src)

# Search OSM places (Photon) and hand selected coordinates into the existing route flow.
route_vm = base/"viewmodel/RouteViewModel.kt"
rv = route_vm.read_text()
if "val searchResults: List<SharedLocation>" not in rv:
    rv = rv.replace(
        "    val etaText: String? = null,",
        "    val etaText: String? = null,\n    val searchResults: List<SharedLocation> = emptyList(),\n    val searchingPlaces: Boolean = false,"
    )
if "fun searchPlaces(query: String)" not in rv:
    anchor = "    fun handleSharedText(text: String) {"
    search_code = """    private var placeSearchJob: kotlinx.coroutines.Job? = null

    /** Search OpenStreetMap places for the MapLibre route planner. */
    fun searchPlaces(query: String) {
        placeSearchJob?.cancel()
        if (query.trim().length < 3) {
            _state.value = _state.value.copy(searchResults = emptyList(), searchingPlaces = false)
            return
        }
        _state.value = _state.value.copy(searchingPlaces = true)
        placeSearchJob = viewModelScope.launch {
            val results = withContext(Dispatchers.IO) {
                runCatching {
                    val encoded = java.net.URLEncoder.encode(query.trim(), "UTF-8")
                    val url = java.net.URL("https://photon.komoot.io/api/?q=$encoded&limit=6")
                    val connection = (url.openConnection() as java.net.HttpURLConnection).apply {
                        connectTimeout = 8000
                        readTimeout = 8000
                        setRequestProperty("User-Agent", "Daikichi/1.0 (Android MapLibre place search)")
                        setRequestProperty("Accept", "application/json")
                    }
                    val body = connection.inputStream.bufferedReader().use { it.readText() }
                    connection.disconnect()
                    val features = org.json.JSONObject(body).optJSONArray("features")
                    buildList {
                        if (features != null) for (i in 0 until features.length()) {
                            val feature = features.optJSONObject(i) ?: continue
                            val coords = feature.optJSONObject("geometry")?.optJSONArray("coordinates") ?: continue
                            if (coords.length() < 2) continue
                            val props = feature.optJSONObject("properties") ?: org.json.JSONObject()
                            val parts = listOf(
                                props.optString("name"),
                                props.optString("street"),
                                props.optString("city"),
                                props.optString("state"),
                                props.optString("country"),
                            ).filter { it.isNotBlank() }.distinct()
                            val name = parts.firstOrNull() ?: query.trim()
                            val detail = parts.drop(1).joinToString(", ")
                            add(SharedLocation(
                                name = if (detail.isBlank()) name else "$name, $detail",
                                lat = coords.optDouble(1),
                                lng = coords.optDouble(0),
                            ))
                        }
                    }
                }.getOrElse {
                    DebugLog.w(TAG) { "Place search failed: \${it.message}" }
                    emptyList()
                }
            }
            _state.value = _state.value.copy(searchResults = results, searchingPlaces = false)
        }
    }

    fun selectSearchResult(place: SharedLocation) {
        _state.value = RouteState(destination = place)
        if (place.lat != null && place.lng != null) computeRoute(place.lat, place.lng)
    }

"""
    if anchor not in rv:
        raise SystemExit("RouteViewModel search insertion anchor missing")
    rv = rv.replace(anchor, search_code + anchor, 1)
route_vm.write_text(rv)

route_screen = base/"ui/screens/RouteScreen.kt"
rs = route_screen.read_text()
if "var placeQuery by remember" not in rs:
    rs = rs.replace(
        "    var sent by remember { mutableStateOf(false) }",
        """    var placeQuery by remember { mutableStateOf("") }
    LaunchedEffect(placeQuery) {
        kotlinx.coroutines.delay(450)
        routeViewModel.searchPlaces(placeQuery)
    }
    var sent by remember { mutableStateOf(false) }"""
    )
    anchor = '            Eyebrow("Destination", Modifier.padding(bottom = 6.dp))'
    search_ui = """            Text(
                "Find a place",
                color = TextHi, fontSize = 16.sp, fontWeight = FontWeight.SemiBold,
                modifier = Modifier.padding(bottom = 7.dp),
            )
            androidx.compose.material3.OutlinedTextField(
                value = placeQuery,
                onValueChange = { placeQuery = it },
                modifier = Modifier.fillMaxWidth(),
                singleLine = true,
                placeholder = { Text("Search city, address or business") },
                leadingIcon = { Icon(androidx.compose.material.icons.Icons.Default.Search, contentDescription = null, tint = Gold) },
                shape = RoundedCornerShape(16.dp),
            )
            if (routeState.searchingPlaces) {
                Text("Searching OpenStreetMap…", color = TextLo, fontSize = 12.sp, modifier = Modifier.padding(top = 7.dp))
            }
            routeState.searchResults.forEach { result ->
                Row(
                    modifier = Modifier.fillMaxWidth().clickable {
                        routeViewModel.selectSearchResult(result)
                        placeQuery = ""
                    }.padding(vertical = 9.dp, horizontal = 4.dp),
                    verticalAlignment = Alignment.CenterVertically,
                ) {
                    Icon(androidx.compose.material.icons.Icons.Default.LocationOn, contentDescription = null, tint = Gold, modifier = Modifier.size(19.dp))
                    Spacer(Modifier.width(10.dp))
                    Column(Modifier.weight(1f)) {
                        Text(result.name.substringBefore(", "), color = TextHi, fontSize = 13.sp, fontWeight = FontWeight.SemiBold, maxLines = 1)
                        Text(result.name.substringAfter(", ", ""), color = TextLo, fontSize = 11.sp, maxLines = 1)
                    }
                }
            }
            Spacer(Modifier.height(14.dp))
"""
    if anchor not in rs:
        raise SystemExit("RouteScreen destination insertion anchor missing")
    rs = rs.replace(anchor, search_ui + anchor, 1)
route_screen.write_text(rs)


# ── Rider dashboard redesign: full map, map-options dropdown, search, Wi-Fi prompt ─
dash_file = base/"ui/screens/DashScreen.kt"
dash_src = dash_file.read_text()
start = dash_src.find("@Composable\nfun DashScreen(")
if start < 0:
    raise SystemExit("DashScreen composable start not found")
new_screen = r'''@Composable
fun DashScreen(
    vm: DashViewModel = viewModel(),
    routeViewModel: com.example.opendash.viewmodel.RouteViewModel = viewModel(),
) {
    val ui by vm.ui.collectAsState()
    val routeState by routeViewModel.state.collectAsState()
    val context = LocalContext.current
    val essentialPermissions = remember {
        buildList {
            if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.TIRAMISU) add(Manifest.permission.NEARBY_WIFI_DEVICES)
            add(Manifest.permission.ACCESS_FINE_LOCATION)
        }.toTypedArray()
    }
    val requestedPermissions = remember {
        buildList {
            addAll(essentialPermissions)
            if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.TIRAMISU) add(Manifest.permission.POST_NOTIFICATIONS)
        }.toTypedArray()
    }
    fun hasEssentialPermissions() = essentialPermissions.all {
        ContextCompat.checkSelfPermission(context, it) == PackageManager.PERMISSION_GRANTED
    }
    val permissionLauncher = rememberLauncherForActivityResult(ActivityResultContracts.RequestMultiplePermissions()) { results ->
        if (essentialPermissions.all { results[it] == true }) vm.connect()
    }
    val wifiManager = remember {
        context.applicationContext.getSystemService(android.content.Context.WIFI_SERVICE) as android.net.wifi.WifiManager
    }
    var wifiEnabled by remember { mutableStateOf(wifiManager.isWifiEnabled) }
    val lifecycleOwner = androidx.lifecycle.compose.LocalLifecycleOwner.current
    DisposableEffect(lifecycleOwner) {
        val observer = androidx.lifecycle.LifecycleEventObserver { _, event ->
            if (event == androidx.lifecycle.Lifecycle.Event.ON_RESUME) wifiEnabled = wifiManager.isWifiEnabled
        }
        lifecycleOwner.lifecycle.addObserver(observer)
        onDispose { lifecycleOwner.lifecycle.removeObserver(observer) }
    }

    var adjustMode by rememberSaveable { mutableStateOf(true) }
    var panVelocity by remember { mutableStateOf(Offset.Zero) }
    var optionsExpanded by remember { mutableStateOf(false) }
    var placeQuery by rememberSaveable { mutableStateOf("") }
    var searchFocused by remember { mutableStateOf(false) }
    val streaming = ui.stage == ConnStage.STREAMING

    LaunchedEffect(panVelocity, adjustMode) {
        while (adjustMode && (panVelocity.x != 0f || panVelocity.y != 0f)) {
            vm.panBy(panVelocity.x * 4f, panVelocity.y * 4f)
            delay(55)
        }
    }
    LaunchedEffect(placeQuery) {
        if (placeQuery.trim().length >= 3) {
            delay(400)
            routeViewModel.searchPlaces(placeQuery)
            searchFocused = true
        } else {
            routeViewModel.searchPlaces("")
        }
    }

    fun connectOrOpenWifi() {
        wifiEnabled = wifiManager.isWifiEnabled
        if (!wifiEnabled) {
            runCatching {
                context.startActivity(android.content.Intent(android.provider.Settings.ACTION_WIFI_SETTINGS).addFlags(android.content.Intent.FLAG_ACTIVITY_NEW_TASK))
            }
        } else if (hasEssentialPermissions()) vm.connect()
        else permissionLauncher.launch(requestedPermissions)
    }

    var autoConnectTried by rememberSaveable { mutableStateOf(false) }
    LaunchedEffect(ui.stage, wifiEnabled) {
        if (!autoConnectTried && ui.stage == ConnStage.OFFLINE && wifiEnabled && hasEssentialPermissions()) {
            autoConnectTried = true
            vm.connect()
        }
    }

    Column(
        modifier = Modifier.fillMaxSize().background(Color(0xFF080D16)).padding(horizontal = 14.dp, vertical = 8.dp),
        verticalArrangement = Arrangement.spacedBy(8.dp),
    ) {
        ScreenHeader(
            eyebrow = "What the rider sees",
            title = "Guerrilla 450 dash",
            trailing = {
                when (ui.stage) {
                    ConnStage.STREAMING -> OpenDashChip("LIVE", ChipTone.Gold, dot = true)
                    ConnStage.WIFI, ConnStage.AUTH -> OpenDashChip("Connecting…", ChipTone.Neutral)
                    ConnStage.ERROR -> OpenDashChip("Error", ChipTone.Alert)
                    ConnStage.OFFLINE -> OpenDashChip("Offline", ChipTone.Off)
                }
            },
        )

        if (!streaming) {
            ui.pendingPairingSsid?.let { pending ->
                OpenDashCard(modifier = Modifier.fillMaxWidth()) {
                    Text("Pair with this dash?", color = TextHi, fontWeight = FontWeight.SemiBold)
                    Text(pending, color = Gold, fontSize = 12.sp)
                    Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                        OpenDashBtn("Cancel", onClick = { vm.rejectDiscoveredDash() }, variant = BtnVariant.Ghost, size = BtnSize.Sm)
                        OpenDashBtn("Pair", onClick = { vm.confirmDiscoveredDash() }, icon = OpenDashIcons.Check, size = BtnSize.Sm)
                    }
                }
            }
            OpenDashCard(modifier = Modifier.fillMaxWidth()) {
                Row(
                    modifier = Modifier.fillMaxWidth(),
                    verticalAlignment = Alignment.CenterVertically,
                    horizontalArrangement = Arrangement.SpaceBetween,
                ) {
                    Column(Modifier.weight(1f).padding(end = 8.dp)) {
                        Text(
                            if (!wifiEnabled) "Wi-Fi is turned off" else when (ui.stage) {
                                ConnStage.OFFLINE -> "Connect to Tripper Dash"
                                ConnStage.WIFI -> "Joining \${ui.ssid}…"
                                ConnStage.AUTH -> "Authenticating with dash…"
                                ConnStage.ERROR -> "Connection failed"
                                ConnStage.STREAMING -> "Streaming"
                            },
                            color = TextHi, fontSize = 14.sp, fontWeight = FontWeight.SemiBold,
                        )
                        Text(
                            if (!wifiEnabled) "Turn on Wi-Fi to connect to your Tripper." else when (ui.stage) {
                                ConnStage.OFFLINE -> "Wi-Fi + handshake + stream, one tap"
                                ConnStage.WIFI -> "Accept the system dialog if it appears"
                                ConnStage.AUTH -> "Handshaking with firmware…"
                                ConnStage.ERROR -> ui.errorMessage ?: "Check the Tripper connection"
                                ConnStage.STREAMING -> ""
                            },
                            color = if (!wifiEnabled || ui.stage == ConnStage.ERROR) Warn else TextMid,
                            fontSize = 12.sp, modifier = Modifier.padding(top = 3.dp),
                        )
                    }
                    if (ui.stage == ConnStage.OFFLINE || ui.stage == ConnStage.ERROR) {
                        OpenDashBtn(
                            if (!wifiEnabled) "Turn on Wi-Fi" else "Connect",
                            onClick = { connectOrOpenWifi() },
                            icon = OpenDashIcons.Wifi, variant = BtnVariant.Primary, size = BtnSize.Sm,
                        )
                    } else {
                        OpenDashBtn("Cancel", onClick = { vm.disconnect() }, variant = BtnVariant.Ghost, size = BtnSize.Sm)
                    }
                }
            }
        }

        Box(
            modifier = Modifier.fillMaxWidth().weight(1f).clip(RoundedCornerShape(20.dp))
                .border(1.dp, Line, RoundedCornerShape(20.dp)),
        ) {
            OpenDashMap(
                riderLat = ui.riderLat, riderLng = ui.riderLng,
                dest = ui.destLatLng, routePoints = ui.routePoints,
                hasLocationPermission = hasEssentialPermissions(),
                navMode = ui.headingUp,
                modifier = Modifier.fillMaxSize(),
            )

            Box(Modifier.align(Alignment.TopStart).padding(10.dp)) {
                androidx.compose.material3.OutlinedButton(
                    onClick = { optionsExpanded = true },
                    shape = RoundedCornerShape(13.dp),
                    colors = androidx.compose.material3.ButtonDefaults.outlinedButtonColors(
                        containerColor = Color(0xE90A1422), contentColor = Color.White
                    ),
                    border = androidx.compose.foundation.BorderStroke(1.dp, Color(0x887F91A8)),
                    contentPadding = PaddingValues(horizontal = 13.dp, vertical = 8.dp),
                ) {
                    Icon(OpenDashIcons.Navi, null, modifier = Modifier.size(17.dp))
                    Spacer(Modifier.width(8.dp))
                    Text("Map options", fontSize = 12.sp, fontWeight = FontWeight.SemiBold)
                    Spacer(Modifier.width(6.dp))
                    Text("⌄", fontSize = 16.sp)
                }
                androidx.compose.material3.DropdownMenu(expanded = optionsExpanded, onDismissRequest = { optionsExpanded = false }) {
                    androidx.compose.material3.DropdownMenuItem(
                        text = { Text(if (ui.headingUp) "Heading-up map  ✓" else "Heading-up map") },
                        onClick = { vm.toggleHeadingUp(); optionsExpanded = false },
                        leadingIcon = { Icon(OpenDashIcons.Navi, null) },
                    )
                    androidx.compose.material3.DropdownMenuItem(
                        text = { Text(if (adjustMode) "Map adjust mode  ✓" else "Map adjust mode") },
                        onClick = { adjustMode = !adjustMode; optionsExpanded = false },
                        leadingIcon = { Icon(OpenDashIcons.Cross, null) },
                    )
                }
            }

            Box(
                Modifier.align(Alignment.BottomStart).padding(start = 10.dp, bottom = 82.dp)
                    .size(94.dp).clip(CircleShape).background(Color(0xE90A1422))
                    .border(1.dp, Color(0x997F91A8), CircleShape),
                contentAlignment = Alignment.Center,
            ) {
                Joystick(size = 84.dp, onMove = { v -> panVelocity = if (adjustMode) v else Offset.Zero })
            }

            Column(
                Modifier.align(Alignment.BottomEnd).padding(end = 10.dp, bottom = 82.dp)
                    .clip(RoundedCornerShape(14.dp)).background(Color(0xE90A1422))
                    .border(1.dp, Color(0x997F91A8), RoundedCornerShape(14.dp)),
                horizontalAlignment = Alignment.CenterHorizontally,
            ) {
                OpenDashIconBtn(OpenDashIcons.Plus, onClick = { vm.zoomIn() }, size = 42.dp)
                Box(Modifier.width(34.dp).height(1.dp).background(Color(0x557F91A8)))
                OpenDashIconBtn(OpenDashIcons.Minus, onClick = { vm.zoomOut() }, size = 42.dp)
            }

            Row(
                Modifier.align(Alignment.BottomCenter).fillMaxWidth().padding(9.dp)
                    .clip(RoundedCornerShape(15.dp)).background(Color(0xF008111E))
                    .border(1.dp, Color(0x997F91A8), RoundedCornerShape(15.dp))
                    .padding(horizontal = 15.dp, vertical = 10.dp),
                verticalAlignment = Alignment.CenterVertically,
            ) {
                Column(Modifier.weight(1f)) {
                    Text("ETA", color = Color(0xFFB8C5D5), fontSize = 11.sp)
                    Text(ui.etaMinutes?.let { "\${it} min" } ?: "—", color = Color.White, fontSize = 17.sp, fontWeight = FontWeight.Bold)
                }
                Box(Modifier.width(1.dp).height(35.dp).background(Color(0x667F91A8)))
                Column(Modifier.weight(1f).padding(start = 15.dp)) {
                    Text("Remaining", color = Color(0xFFB8C5D5), fontSize = 11.sp)
                    Text(ui.remainingKm?.let { "%.1f km".format(it) } ?: "—", color = Color.White, fontSize = 17.sp, fontWeight = FontWeight.Bold)
                }
            }
        }

        if (ui.destLatLng != null) {
            OpenDashBtn(
                label = "Exit Navigation",
                onClick = {
                    vm.exitNavigation()
                    routeViewModel.clear()
                    placeQuery = ""
                    searchFocused = false
                },
                icon = OpenDashIcons.Home,
                variant = BtnVariant.Secondary,
                size = BtnSize.Md,
                modifier = Modifier.fillMaxWidth(),
            )
        }

        Column {
            androidx.compose.material3.OutlinedTextField(
                value = placeQuery, onValueChange = { placeQuery = it },
                modifier = Modifier.fillMaxWidth(), singleLine = true,
                placeholder = { Text("Search destination…", color = TextLo) },
                leadingIcon = { Icon(OpenDashIcons.Navi, null, tint = Color(0xFF62C5FF)) },
                trailingIcon = {
                    androidx.compose.material3.IconButton(onClick = {
                        val chosen = routeState.searchResults.firstOrNull()
                        if (chosen != null) {
                            routeViewModel.selectSearchResult(chosen)
                            vm.setDestination(chosen.name, chosen.lat, chosen.lng)
                            placeQuery = ""; searchFocused = false
                        } else if (placeQuery.isNotBlank()) routeViewModel.searchPlaces(placeQuery)
                    }) { Icon(OpenDashIcons.Check, "Go", tint = Color(0xFF62C5FF)) }
                },
                shape = RoundedCornerShape(18.dp),
                colors = androidx.compose.material3.OutlinedTextFieldDefaults.colors(
                    focusedBorderColor = Color(0xFF62C5FF), unfocusedBorderColor = Line,
                    focusedTextColor = TextHi, unfocusedTextColor = TextHi, cursorColor = Color(0xFF62C5FF),
                ),
            )
            if (searchFocused && routeState.searchResults.isNotEmpty()) {
                Column(
                    Modifier.fillMaxWidth().heightIn(max = 142.dp).clip(RoundedCornerShape(14.dp))
                        .background(Surf1).border(1.dp, Line, RoundedCornerShape(14.dp)),
                ) {
                    routeState.searchResults.take(5).forEach { place ->
                        androidx.compose.material3.TextButton(
                            onClick = {
                                routeViewModel.selectSearchResult(place)
                                vm.setDestination(place.name, place.lat, place.lng)
                                placeQuery = ""; searchFocused = false
                            },
                            modifier = Modifier.fillMaxWidth(),
                        ) {
                            Column(Modifier.fillMaxWidth()) {
                                Text(place.name.substringBefore(", "), color = TextHi, fontSize = 13.sp, fontWeight = FontWeight.SemiBold)
                                Text(place.name.substringAfter(", ", ""), color = TextLo, fontSize = 10.sp, maxLines = 1)
                            }
                        }
                    }
                }
            } else if (searchFocused && routeState.searchingPlaces) {
                Text("Searching places…", color = TextLo, fontSize = 11.sp, modifier = Modifier.padding(start = 10.dp, top = 3.dp))
            }
        }
    }
}
'''
dash_src = dash_src[:start] + new_screen
for imp in [
    "import androidx.compose.runtime.DisposableEffect",
    "import androidx.lifecycle.compose.LocalLifecycleOwner",
]:
    if imp not in dash_src:
        dash_src = dash_src.replace("import androidx.compose.runtime.*", "import androidx.compose.runtime.*\n" + imp)
dash_file.write_text(dash_src)

route_screen = base/"ui/screens/RouteScreen.kt"
route_src = route_screen.read_text()
route_src = route_src.replace("androidx.compose.material.icons.Icons.Default.Search", "OpenDashIcons.Navi")
route_src = route_src.replace("androidx.compose.material.icons.Icons.Default.LocationOn", "OpenDashIcons.LocationPin")
# Mobile-only route exit: keep this below the map preview and above destination details.
exit_nav_block = """            if (dest != null) {
                OpenDashBtn(
                    label = "Exit Navigation",
                    onClick = { routeViewModel.clear(); sent = false },
                    icon = OpenDashIcons.Home,
                    variant = BtnVariant.Secondary,
                    size = BtnSize.Md,
                    modifier = Modifier.fillMaxWidth().padding(bottom = 14.dp),
                )
            }

"""
route_anchor = '            Spacer(Modifier.height(14.dp))\n            Eyebrow("Destination", Modifier.padding(bottom = 6.dp))'
if 'label = "Exit Navigation"' not in route_src:
    if route_anchor not in route_src:
        raise SystemExit("RouteScreen mobile Exit Navigation insertion point not found")
    route_src = route_src.replace(route_anchor, '            Spacer(Modifier.height(14.dp))\n' + exit_nav_block + '            Eyebrow("Destination", Modifier.padding(bottom = 6.dp))', 1)
route_screen.write_text(route_src)


# ── Fix phone-map zoom controls and correct the upstream source attribution ──
map_file = base/"ui/components/OpenDashMap.kt"
map_src = map_file.read_text()
if "zoomDelta: Int = 0" not in map_src:
    map_src = map_src.replace(
        "    riderBearing: Float = 0f,\n)",
        "    riderBearing: Float = 0f,\n    zoomDelta: Int = 0,\n)"
    )
    if "zoomDelta: Int = 0" not in map_src:
        raise SystemExit("OpenDashMap zoom parameter insertion point not found")
    map_src = map_src.replace(
        "    AndroidView(factory = { mapView }, modifier = modifier)",
        """    // Apply explicit zoom-button presses to the visible MapLibre camera.
    // Kept separate from GPS follow updates so the phone-map controls respond instantly.
    var appliedZoomDelta by remember { mutableStateOf(0) }
    LaunchedEffect(map, styleReady, zoomDelta) {
        val m = map ?: return@LaunchedEffect
        if (!styleReady) return@LaunchedEffect
        val delta = zoomDelta - appliedZoomDelta
        if (delta != 0) {
            val targetZoom = (m.cameraPosition.zoom + delta.toDouble()).coerceIn(3.0, 20.0)
            runCatching { m.animateCamera(CameraUpdateFactory.zoomTo(targetZoom), 250) }
            appliedZoomDelta = zoomDelta
        }
    }

    AndroidView(factory = { mapView }, modifier = modifier)"""
    )
map_file.write_text(map_src)

# The dashboard buttons must update both the physical dash renderer and the
# visible in-app MapLibre map; previously they only changed the off-screen dash zoom.
dash_file = base/"ui/screens/DashScreen.kt"
dash_src = dash_file.read_text()
if "var mapZoomDelta by remember" not in dash_src:
    dash_src = dash_src.replace(
        "    var placeQuery by rememberSaveable { mutableStateOf(\"\") }",
        "    var mapZoomDelta by remember { mutableStateOf(0) }\n    var placeQuery by rememberSaveable { mutableStateOf(\"\") }"
    )
    if "var mapZoomDelta by remember" not in dash_src:
        raise SystemExit("DashScreen map zoom state insertion point not found")
    dash_src = dash_src.replace(
        "                riderBearing = ui.bearing,\n                modifier = Modifier.fillMaxSize(),",
        "                riderBearing = ui.bearing,\n                zoomDelta = mapZoomDelta,\n                modifier = Modifier.fillMaxSize(),"
    )
    dash_src = dash_src.replace(
        "OpenDashIconBtn(OpenDashIcons.Plus, onClick = { vm.zoomIn() }, size = 42.dp)",
        "OpenDashIconBtn(OpenDashIcons.Plus, onClick = { vm.zoomIn(); mapZoomDelta += 1 }, size = 42.dp)"
    )
    dash_src = dash_src.replace(
        "OpenDashIconBtn(OpenDashIcons.Minus, onClick = { vm.zoomOut() }, size = 42.dp)",
        "OpenDashIconBtn(OpenDashIcons.Minus, onClick = { vm.zoomOut(); mapZoomDelta -= 1 }, size = 42.dp)"
    )
dash_file.write_text(dash_src)

# Restore a truthful source link on the License page: the app is built from this
# public OpenDash navigation-engine repository, not a non-existent Daikichi path.
settings_file = base/"ui/screens/SettingsScreen.kt"
settings_src = settings_file.read_text()
settings_src = settings_src.replace(
    "github.com/subtlesayak/Daikichi",
    "github.com/zuestechnodsr/GuerrillaDash"
)
settings_src = settings_src.replace(
    "github.com/subtlesayak/open-dash",
    "github.com/zuestechnodsr/GuerrillaDash"
)
settings_file.write_text(settings_src)


# ── Daikichi location-based Day / Night display mode ────────────────────────
# Rendering-only change: the frozen Tripper wire protocol is untouched.
dash_vm_file = base/"viewmodel/DashViewModel.kt"
dash_vm_src = dash_vm_file.read_text()
if "val displayMode: String = \"Auto\"" not in dash_vm_src:
    dash_vm_src = dash_vm_src.replace("data class DashUiState(\n", "data class DashUiState(\n    val displayMode: String = \"Auto\",\n    val isNightMode: Boolean = false,\n", 1)
if "private val displayPrefs =" not in dash_vm_src:
    dash_vm_src = dash_vm_src.replace(
        "    private val _ui = MutableStateFlow(DashUiState())\n",
        "    private val _ui = MutableStateFlow(DashUiState())\n    private val displayPrefs = app.getSharedPreferences(\"daikichi_display\", android.content.Context.MODE_PRIVATE)\n",
        1,
    )
if "fun setDisplayMode(mode: String)" not in dash_vm_src:
    display_api = r'''    fun setDisplayMode(mode: String) {
        val selected = mode.takeIf { it in setOf("Auto", "Day", "Night") } ?: "Auto"
        displayPrefs.edit().putString("mode", selected).apply()
        _ui.value = _ui.value.copy(displayMode = selected)
        updateDisplayMode(location.lastKnown())
    }

    private fun updateDisplayMode(loc: android.location.Location?) {
        val mode = displayPrefs.getString("mode", "Auto") ?: "Auto"
        val night = when (mode) {
            "Day" -> false
            "Night" -> true
            else -> if (loc == null) {
                val hour = java.util.Calendar.getInstance().get(java.util.Calendar.HOUR_OF_DAY)
                hour < 6 || hour >= 18
            } else solarNight(loc.latitude, loc.longitude, System.currentTimeMillis())
        }
        if (_ui.value.displayMode != mode || _ui.value.isNightMode != night)
            _ui.value = _ui.value.copy(displayMode = mode, isNightMode = night)
    }

    // NOAA sunrise/sunset approximation, using the phone's latest coordinates.
    private fun solarNight(latitude: Double, longitude: Double, epochMs: Long): Boolean {
        fun norm(v: Double, max: Double) = ((v % max) + max) % max
        fun utcHour(rise: Boolean, day: Int): Double? {
            val lngHour = longitude / 15.0
            val t = day + ((if (rise) 6.0 else 18.0) - lngHour) / 24.0
            val mean = 0.9856 * t - 3.289
            val trueLong = norm(mean + 1.916 * kotlin.math.sin(Math.toRadians(mean)) +
                0.020 * kotlin.math.sin(2.0 * Math.toRadians(mean)) + 282.634, 360.0)
            var ra = norm(Math.toDegrees(kotlin.math.atan(0.91764 * kotlin.math.tan(Math.toRadians(trueLong)))), 360.0)
            ra += kotlin.math.floor(trueLong / 90.0) * 90.0 - kotlin.math.floor(ra / 90.0) * 90.0
            ra /= 15.0
            val sinDec = 0.39782 * kotlin.math.sin(Math.toRadians(trueLong))
            val cosDec = kotlin.math.cos(kotlin.math.asin(sinDec))
            val cosH = (kotlin.math.cos(Math.toRadians(90.833)) -
                sinDec * kotlin.math.sin(Math.toRadians(latitude))) /
                (cosDec * kotlin.math.cos(Math.toRadians(latitude)))
            if (cosH > 1.0 || cosH < -1.0) return null
            val h = (if (rise) 360.0 - Math.toDegrees(kotlin.math.acos(cosH))
                else Math.toDegrees(kotlin.math.acos(cosH))) / 15.0
            return norm(h + ra - 0.06571 * t - 6.622 - lngHour, 24.0)
        }
        val local = java.util.Calendar.getInstance().apply { timeInMillis = epochMs }
        val day = local.get(java.util.Calendar.DAY_OF_YEAR)
        val sunrise = utcHour(true, day)
        val sunset = utcHour(false, day)
        if (sunrise == null || sunset == null) return latitude < 0.0
        val utc = java.util.Calendar.getInstance(java.util.TimeZone.getTimeZone("UTC")).apply { timeInMillis = epochMs }
        val now = utc.get(java.util.Calendar.HOUR_OF_DAY) + utc.get(java.util.Calendar.MINUTE) / 60.0 +
            utc.get(java.util.Calendar.SECOND) / 3600.0
        return now < sunrise || now >= sunset
    }

'''
    anchor = "    fun connect() {\n"
    if anchor not in dash_vm_src: raise SystemExit("DashViewModel connect() insertion point missing")
    dash_vm_src = dash_vm_src.replace(anchor, display_api + anchor, 1)
if "location.location.collect { loc -> updateDisplayMode(loc) }" not in dash_vm_src:
    anchor = "        publishWallpaper(wallpaperStore.currentInfo())\n"
    code = """        publishWallpaper(wallpaperStore.currentInfo())
        _ui.value = _ui.value.copy(displayMode = displayPrefs.getString("mode", "Auto") ?: "Auto")
        updateDisplayMode(location.lastKnown())
        viewModelScope.launch { location.location.collect { loc -> updateDisplayMode(loc) } }
"""
    if anchor not in dash_vm_src: raise SystemExit("DashViewModel wallpaper init anchor missing")
    dash_vm_src = dash_vm_src.replace(anchor, code, 1)
dash_vm_file.write_text(dash_vm_src)

renderer_file = base/"dash/map/MapRenderer.kt"
renderer_src = renderer_file.read_text()
if "val nightMode: Boolean = false" not in renderer_src:
    renderer_src = renderer_src.replace("        val gpsLost: Boolean = false,\n",
        "        val gpsLost: Boolean = false,\n        val nightMode: Boolean = false,\n", 1)
if "private val nightTileFilter" not in renderer_src:
    renderer_src = renderer_src.replace(
        "    private val tilePaint  = Paint(Paint.FILTER_BITMAP_FLAG).apply {",
        """    private val nightTileFilter = ColorMatrixColorFilter(ColorMatrix().apply {
        setSaturation(0.62f)
        setScale(0.52f, 0.58f, 0.72f, 1f)
    })
    private val dayTileFilter = ColorMatrixColorFilter(ColorMatrix().apply { setSaturation(1.08f) })
    private val tilePaint  = Paint(Paint.FILTER_BITMAP_FLAG).apply {""", 1)
    renderer_src = renderer_src.replace("        canvas.drawColor(bgColor)\n",
        "        canvas.drawColor(if (f.nightMode) Color.rgb(13, 19, 29) else bgColor)\n        tilePaint.colorFilter = if (f.nightMode) nightTileFilter else dayTileFilter\n", 1)
renderer_file.write_text(renderer_src)

if "nightMode = _ui.value.isNightMode" not in dash_vm_src:
    anchor = "            gpsLost = gpsStatus == GpsStatus.LOST,\n"
    if anchor not in dash_vm_src: raise SystemExit("DashViewModel frame night-mode insertion point missing")
    dash_vm_src = dash_vm_src.replace(anchor, anchor + "            nightMode = _ui.value.isNightMode,\n", 1)
    dash_vm_file.write_text(dash_vm_src)

settings_src = settings_file.read_text()
if '"Tripper display mode"' not in settings_src:
    anchor = '        SectionLabel("Media & calls on dash")'
    ui = """        SectionLabel("Tripper display")
        SettingsGroup(padding = 10.dp) {
            Text("Day / night appearance", color = MaterialTheme.colorScheme.onSurface, fontSize = 14.sp, fontWeight = FontWeight.SemiBold, fontFamily = GeistFamily)
            Text("Auto follows local sunrise and sunset using phone location. Day and Night are manual overrides.",
                color = MaterialTheme.colorScheme.onSurfaceVariant, fontSize = 12.sp, modifier = Modifier.padding(top = 3.dp, bottom = 10.dp))
            OpenDashSegmented(
                options = listOf("Auto", "Day", "Night"),
                selected = dashUi.displayMode,
                onSelect = { dashViewModel.setDisplayMode(it) },
                modifier = Modifier.fillMaxWidth(),
            )
        }

"""
    if anchor not in settings_src: raise SystemExit("SettingsScreen Tripper display insertion point missing")
    settings_src = settings_src.replace(anchor, ui + anchor, 1)
    settings_file.write_text(settings_src)


# ── Daikichi follow-up: real disconnect, wallpaper tab, launcher label ───────
# A Tripper hotspot disappearing is a vehicle disconnect, not a reason to
# reconnect forever. Stop the stream and clear the rider-facing connected state.
wifi_file = base/"dash/DashWifiManager.kt"
wifi_src = wifi_file.read_text()
wifi_src = wifi_src.replace(
    '                // Vehicle power-off means the rider intentionally lost the dash.\\n                // Do not keep the app showing a live wallpaper or reconnect loop.\\n                wantConnected = false\\n                reconnectJob?.cancel()\\n                _state.value = WifiState(status = WifiConnStatus.IDLE)',
    '                if (wantConnected) scheduleReconnect()'
)
wifi_file.write_text(wifi_src)

# Make a fresh connection advance the selected wallpaper gallery once.
vm_file = base/"viewmodel/DashViewModel.kt"
vm_src = vm_file.read_text()
needle = '    fun connect() {\n        userWantsConnection = true'
if needle in vm_src and 'cycleWallpaper(1)\n        userWantsConnection = true' not in vm_src:
    vm_src = vm_src.replace(needle, '    fun connect() {\n        cycleWallpaper(1)\n        userWantsConnection = true', 1)

# In Navigation mode the learned centre key is deliberately consumed without
# triggering the idle/lockscreen view; in Music mode it remains Play/Pause.
if 'centreCode >= 0 && code == centreCode -> "Centre key reserved in Navigation"' not in vm_src:
    vm_src = vm_src.replace(
        '                    showMusicScreen && code == rightCode -> {\n                        mediaInfo.skipNext()',
        '                    !showMusicScreen && centreCode >= 0 && code == centreCode -> "Centre key reserved in Navigation"\n                    showMusicScreen && code == rightCode -> {\n                        mediaInfo.skipNext()',
        1
    )
vm_file.write_text(vm_src)

# Keep SettingsScreen structurally intact. The dedicated Wallpaper route above
# owns wallpaper editing; legacy More content is left untouched until a precise
# composable-level removal can be applied safely.
settings_file = base/"ui/screens/SettingsScreen.kt"
settings_src = settings_file.read_text()
settings_src = settings_src.replace(
    'The Android launcher label stays GRR Console.',
    'The Android launcher label is Daikichi.'
)
settings_file.write_text(settings_src)

# Keep the manifest launcher label explicit and consistent with the in-app brand.
manifest = base/"app/src/main/AndroidManifest.xml"
if manifest.exists():
    m = manifest.read_text().replace('android:label="GRR Console"', 'android:label="@string/app_name"')
    manifest.write_text(m)
strings = base/"app/src/main/res/values/strings.xml"
if strings.exists():
    import re as _brand_re
    st = strings.read_text()
    st = _brand_re.sub(r'(<string\\s+name="app_name">).*?(</string>)', r'\\1Daikichi\\2', st, count=1)
    strings.write_text(st)


# Final, bounded More-screen cleanup: wallpaper lives only in its own tab,
# and the unsupported Firebase/local-only sync panel is removed completely.
settings_file = base/"ui/screens/SettingsScreen.kt"
settings_src = settings_file.read_text()
import re as _settings_re
settings_src, wallpaper_section_count = _settings_re.subn(
    r'(?ms)^\s*SectionLabel\("Dash Wallpaper"\)\s*.*?(?=^\s*SectionLabel\("Voice & guidance"\))',
    '',
    settings_src,
    count=1,
)
settings_src, sync_section_count = _settings_re.subn(
    r'(?ms)^\s*SectionLabel\("Sync"\)\s*.*?(?=^\s*Spacer\(Modifier\.height\(22\.dp\)\))',
    '',
    settings_src,
    count=1,
)
if wallpaper_section_count != 1:
    raise SystemExit(f"Expected one Dash Wallpaper section in More settings, found {wallpaper_section_count}")
if sync_section_count != 1:
    raise SystemExit(f"Expected one Sync section in More settings, found {sync_section_count}")
settings_file.write_text(settings_src)


# ── Tripper launcher: lock screen, four horizontal app choices, confirmations ──
vm_file = base/"viewmodel/DashViewModel.kt"
vm_src = vm_file.read_text()
if "val tripperMode: String = \"LOCK\"" not in vm_src:
    vm_src = vm_src.replace("    val showMusicScreen: Boolean = false,",
        "    val showMusicScreen: Boolean = false,\n    val tripperMode: String = \"LOCK\",\n    val launcherSelection: Int = 0,\n    val tripperConfirmation: String? = null,\n    val confirmationYes: Boolean = false,", 1)
if "@Volatile private var tripperMode = \"LOCK\"" not in vm_src:
    vm_src = vm_src.replace("    @Volatile private var showMusicScreen = false",
        """    @Volatile private var showMusicScreen = false
    @Volatile private var tripperMode = "LOCK"
    @Volatile private var launcherSelection = 0
    @Volatile private var tripperConfirmation: String? = null
    @Volatile private var confirmationYes = false""", 1)

# Up has firmware-dependent raw codes, so let the rider learn it like the other keys.
vm_src = vm_src.replace('listOf("centre", "down", "left", "right").mapNotNull',
                        'listOf("centre", "down", "left", "right", "up").mapNotNull')
vm_src = vm_src.replace('action !in setOf("centre", "down", "left", "right")',
                        'action !in setOf("centre", "down", "left", "right", "up")')
settings_file = base/"ui/screens/SettingsScreen.kt"
settings_src = settings_file.read_text()
settings_src = settings_src.replace('listOf("centre", "down", "left", "right").forEachIndexed',
                                    'listOf("centre", "down", "left", "right", "up").forEachIndexed')
settings_src = settings_src.replace(
    '"Up remains reserved for the fixed exit-cast action. Learn mode records the raw Tripper event; it does not assign an action until the mapping is verified."',
    '"Learn Up once to enable launcher confirmations and safe navigation exit."')
settings_file.write_text(settings_src)

# Four-mode joystick state machine; retain map zoom, media transport and call actions.
start = vm_src.find("        session.onButton = { btn ->")
end_marker = "\n        }\n    }\n\n    private fun refreshStage()"
end = vm_src.find(end_marker, start)
if start < 0 or end < 0: raise SystemExit("Tripper joystick callback not found")
callback = """        session.onButton = { btn ->
            val code = btn.toInt() and 0xFF
            val learnTarget = _ui.value.joystickLearnTarget
            if (learnTarget != null) {
                joystickPrefs.edit().putInt(learnTarget, code).apply()
                val learned = _ui.value.joystickLearnedCodes + (learnTarget to code)
                _ui.value = _ui.value.copy(joystickLearnTarget = null, joystickLearnedCodes = learned, lastButton = "Learned " + learnTarget)
            } else {
                val leftCode = joystickPrefs.getInt("left", BTN_MEDIA_PREVIOUS)
                val rightCode = joystickPrefs.getInt("right", BTN_MEDIA_NEXT)
                val downCode = joystickPrefs.getInt("down", -1)
                val centreCode = joystickPrefs.getInt("centre", -1)
                val upCode = joystickPrefs.getInt("up", -1)
                val call = CallInfoProvider.incomingCall.value
                var label = "Joystick input"
                when {
                    tripperConfirmation != null && (code == leftCode || code == rightCode) -> {
                        confirmationYes = code == rightCode
                        label = if (confirmationYes) "Yes selected" else "No selected"
                    }
                    tripperConfirmation != null && centreCode >= 0 && code == centreCode -> {
                        val action = tripperConfirmation
                        tripperConfirmation = null
                        if (confirmationYes) {
                            if (action == "EXIT") { exitNavigation(); tripperMode = "LOCK"; showMusicScreen = false }
                            else { tripperMode = "LAUNCHER"; showMusicScreen = false }
                        }
                        label = if (confirmationYes) "Confirmed" else "Cancelled"
                    }
                    upCode >= 0 && code == upCode && tripperMode == "LAUNCHER" -> {
                        tripperConfirmation = "EXIT"; confirmationYes = false; label = "Exit navigation?"
                    }
                    upCode >= 0 && code == upCode && tripperMode in setOf("MAP", "MUSIC", "CALLS") -> {
                        tripperConfirmation = "LAUNCHER"; confirmationYes = false; label = "Return to launcher?"
                    }
                    tripperMode == "LOCK" && centreCode >= 0 && code == centreCode -> {
                        tripperMode = "LAUNCHER"; label = "Unlocked"
                    }
                    tripperMode == "LAUNCHER" && code == leftCode -> {
                        launcherSelection = (launcherSelection + 3) % 4; label = "Previous app"
                    }
                    tripperMode == "LAUNCHER" && code == rightCode -> {
                        launcherSelection = (launcherSelection + 1) % 4; label = "Next app"
                    }
                    tripperMode == "LAUNCHER" && centreCode >= 0 && code == centreCode -> {
                        tripperMode = when (launcherSelection) { 0 -> "MAP"; 1 -> "MUSIC"; 2 -> "CALLS"; else -> "LOCK" }
                        showMusicScreen = tripperMode == "MUSIC"; label = "Open app"
                    }
                    tripperMode in setOf("MAP", "MUSIC", "CALLS") && downCode >= 0 && code == downCode -> {
                        tripperMode = when (tripperMode) { "MAP" -> "MUSIC"; "MUSIC" -> "CALLS"; else -> "MAP" }
                        showMusicScreen = tripperMode == "MUSIC"; label = "Switch app"
                    }
                    call?.incoming == true && code == BTN_CALL_ANSWER -> { answerCall(call); label = "Call answered" }
                    call != null && code == BTN_CALL_REJECT -> { endCall(call); label = "Call ended" }
                    tripperMode == "MUSIC" && centreCode >= 0 && code == centreCode -> { mediaInfo.togglePlayback(); label = "Play / pause" }
                    tripperMode == "MUSIC" && code == leftCode -> { mediaInfo.skipPrevious(); label = "Previous track" }
                    tripperMode == "MUSIC" && code == rightCode -> { mediaInfo.skipNext(); label = "Next track" }
                    tripperMode == "MAP" && code == leftCode -> { zoomIn(); label = "Zoom in" }
                    tripperMode == "MAP" && code == rightCode -> { zoomOut(); label = "Zoom out" }
                }
                lastSignature = ""
                _ui.value = _ui.value.copy(lastButton = label, showMusicScreen = showMusicScreen,
                    tripperMode = tripperMode, launcherSelection = launcherSelection,
                    tripperConfirmation = tripperConfirmation, confirmationYes = confirmationYes)
            }
        }"""
vm_src = vm_src[:start] + callback + vm_src[end + len("\n        }"):]

# Render lock screen, launcher and Calls as dedicated full-frame Tripper screens.
anchor = """        if (showMusicScreen || (route == null && destLat == null && destLng == null)) {
            val canvas = Canvas(bmp)"""
replacement = """        if (tripperMode == "LOCK" || tripperMode == "LAUNCHER" || tripperMode == "CALLS") {
            val canvas = Canvas(bmp)
            when (tripperMode) {
                "LOCK" -> {
                    idleRenderer.draw(canvas, _ui.value.wallpaperPath, _ui.value.wallpaperKind,
                        _ui.value.wallpaperCropX, _ui.value.wallpaperCropY, _ui.value.wallpaperFit)
                    drawDaikichiIdleLockscreen(canvas, loc?.latitude, loc?.longitude)
                }
                "LAUNCHER" -> drawDaikichiLauncher(canvas, launcherSelection, mediaInfo.nowPlaying.value?.art)
                "CALLS" -> drawDaikichiCallsScreen(canvas, CallInfoProvider.incomingCall.value?.caller)
            }
            tripperConfirmation?.let { drawDaikichiConfirmation(canvas, it, confirmationYes) }
            drawCallOverlay(canvas, bmp.width, bmp.height)
            return
        }
        if (showMusicScreen || tripperMode == "MUSIC" || (route == null && destLat == null && destLng == null && tripperMode != "MAP")) {
            val canvas = Canvas(bmp)"""
if anchor not in vm_src: raise SystemExit("Tripper media frame branch not found")
vm_src = vm_src.replace(anchor, replacement, 1)
sig_anchor = "            append(wallpaperFrameRevision)"
if 'append("tripperMode")' not in vm_src:
    vm_src = vm_src.replace(sig_anchor, sig_anchor + """
            append(tripperMode); append(launcherSelection)
            append(tripperConfirmation); append(confirmationYes)""", 1)

draw_anchor = "    private val callOverlayBackground by lazy {"
draw_code = """    private val launcherTextPaint by lazy {
        android.graphics.Paint(android.graphics.Paint.ANTI_ALIAS_FLAG).apply {
            color = android.graphics.Color.WHITE; textAlign = android.graphics.Paint.Align.CENTER
            typeface = android.graphics.Typeface.create("sans-serif-medium", android.graphics.Typeface.BOLD)
        }
    }
    private val launcherMutedPaint by lazy {
        android.graphics.Paint(android.graphics.Paint.ANTI_ALIAS_FLAG).apply {
            color = 0xFFB9C6D5.toInt(); textAlign = android.graphics.Paint.Align.CENTER
            typeface = android.graphics.Typeface.create("sans-serif", android.graphics.Typeface.NORMAL)
        }
    }
    private fun drawDaikichiLauncher(canvas: Canvas, selected: Int, albumArt: Bitmap?) {
        val w = canvas.width.toFloat(); val h = canvas.height.toFloat()
        canvas.drawColor(0xFF080D16.toInt())
        val panel = android.graphics.Paint(android.graphics.Paint.ANTI_ALIAS_FLAG).apply { color = 0xFF172333.toInt() }
        canvas.drawText("DAIKICHI", 18f, 19f, launcherMutedPaint.apply { textAlign = android.graphics.Paint.Align.LEFT; textSize = 10f })
        val art = android.graphics.RectF(w/2f-76f, 30f, w/2f+76f, 182f)
        canvas.drawRoundRect(art, 13f, 13f, panel)
        if (selected == 1 && albumArt != null && !albumArt.isRecycled && albumArt.width > 0 && albumArt.height > 0) {
            val save = canvas.save()
            canvas.clipPath(android.graphics.Path().apply { addRoundRect(art, 13f, 13f, android.graphics.Path.Direction.CW) })
            val scale = minOf(art.width()/albumArt.width, art.height()/albumArt.height)
            val dw = albumArt.width*scale; val dh = albumArt.height*scale
            canvas.drawBitmap(albumArt, null, android.graphics.RectF(art.centerX()-dw/2, art.centerY()-dh/2,
                art.centerX()+dw/2, art.centerY()+dh/2),
                android.graphics.Paint(android.graphics.Paint.ANTI_ALIAS_FLAG or android.graphics.Paint.FILTER_BITMAP_FLAG))
            canvas.restoreToCount(save)
        } else {
            launcherTextPaint.textSize = 68f
            canvas.drawText(when(selected) { 0 -> "⌖"; 1 -> "♫"; 2 -> "☎"; else -> "◉" }, art.centerX(), art.centerY()+23f, launcherTextPaint)
            if (selected == 0) {
                val road = android.graphics.Paint(android.graphics.Paint.ANTI_ALIAS_FLAG).apply {
                    color = 0xFF62C5FF.toInt(); strokeWidth = 5f; style = android.graphics.Paint.Style.STROKE
                }
                val path = android.graphics.Path().apply { moveTo(art.left+15, art.bottom-18); cubicTo(art.left+45, art.top+35, art.right-45, art.bottom-40, art.right-15, art.top+18) }
                canvas.drawPath(path, road)
            }
        }
        val labels = listOf("MAPS", "MUSIC", "CALLS", "LOCK")
        launcherTextPaint.textSize = 13f
        canvas.drawText(labels[selected], w/2f, 202f, launcherTextPaint)
        launcherMutedPaint.textSize = 10f
        canvas.drawText(listOf("Navigation", "Now playing", "Phone", "Lock screen")[selected], w/2f, 217f, launcherMutedPaint)
        val gap = 7f; val left = 10f; val tileW = (w-20f-gap*3)/4f
        for (i in 0..3) {
            val x = left + i*(tileW+gap)
            val r = android.graphics.RectF(x, 238f, x+tileW, h-7f)
            val p = android.graphics.Paint(android.graphics.Paint.ANTI_ALIAS_FLAG).apply {
                color = if (i == selected) 0xFF62C5FF.toInt() else 0xFF1B2939.toInt()
            }
            canvas.drawRoundRect(r, 7f, 7f, p)
            launcherTextPaint.textSize = 9f
            launcherTextPaint.color = if (i == selected) 0xFF07111D.toInt() else android.graphics.Color.WHITE
            canvas.drawText(labels[i], r.centerX(), r.centerY()+3f, launcherTextPaint)
        }
        launcherTextPaint.color = android.graphics.Color.WHITE
    }
    private fun drawDaikichiCallsScreen(canvas: Canvas, caller: String?) {
        val w = canvas.width.toFloat(); val h = canvas.height.toFloat()
        canvas.drawColor(0xFF080D16.toInt())
        val p = android.graphics.Paint(android.graphics.Paint.ANTI_ALIAS_FLAG).apply { color = 0xFF172333.toInt() }
        canvas.drawRoundRect(16f, 18f, w-16f, h-18f, 16f, 16f, p)
        launcherTextPaint.textSize = 42f; canvas.drawText("☎", w/2f, 112f, launcherTextPaint)
        launcherTextPaint.textSize = 18f; canvas.drawText(caller?.take(26) ?: "Calls", w/2f, 153f, launcherTextPaint)
        launcherMutedPaint.textSize = 11f
        canvas.drawText(if (caller == null) "No active call" else "Incoming call", w/2f, 177f, launcherMutedPaint)
        canvas.drawText("UP · Back to launcher", w/2f, h-30f, launcherMutedPaint)
    }
    private fun drawDaikichiConfirmation(canvas: Canvas, action: String, yes: Boolean) {
        val w = canvas.width.toFloat(); val h = canvas.height.toFloat()
        canvas.drawRect(0f, 0f, w, h, android.graphics.Paint().apply { color = 0xCC050A12.toInt() })
        val r = android.graphics.RectF(70f, 75f, w-70f, h-68f)
        canvas.drawRoundRect(r, 14f, 14f, android.graphics.Paint(android.graphics.Paint.ANTI_ALIAS_FLAG).apply { color = 0xFF1B2939.toInt() })
        launcherTextPaint.textSize = 14f
        canvas.drawText(if (action == "EXIT") "Exit navigation?" else "Return to launcher?", w/2f, 116f, launcherTextPaint)
        val no = android.graphics.RectF(w/2f-75f, 145f, w/2f-5f, 181f)
        val y = android.graphics.RectF(w/2f+5f, 145f, w/2f+75f, 181f)
        val hi = android.graphics.Paint(android.graphics.Paint.ANTI_ALIAS_FLAG).apply { color = 0xFF62C5FF.toInt() }
        val lo = android.graphics.Paint(android.graphics.Paint.ANTI_ALIAS_FLAG).apply { color = 0xFF344357.toInt() }
        canvas.drawRoundRect(no, 7f, 7f, if (!yes) hi else lo)
        canvas.drawRoundRect(y, 7f, 7f, if (yes) hi else lo)
        launcherTextPaint.textSize = 11f
        launcherTextPaint.color = if (!yes) 0xFF07111D.toInt() else android.graphics.Color.WHITE
        canvas.drawText("NO", no.centerX(), 168f, launcherTextPaint)
        launcherTextPaint.color = if (yes) 0xFF07111D.toInt() else android.graphics.Color.WHITE
        canvas.drawText("YES", y.centerX(), 168f, launcherTextPaint)
        launcherTextPaint.color = android.graphics.Color.WHITE
    }

"""
if draw_anchor not in vm_src: raise SystemExit("Launcher drawing insertion point not found")
vm_src = vm_src.replace(draw_anchor, draw_code + draw_anchor, 1)
vm_file.write_text(vm_src)


# ── Follow-up: connection toggle, centred Tripper labels, call-log history ──
# Keep the connection card in the same location after streaming starts, with a
# true Disconnect action in place of Connect.
dash_file = base/"ui/screens/DashScreen.kt"
dash_src = dash_file.read_text()
dash_src = dash_src.replace(
    '        if (!streaming) {\n            ui.pendingPairingSsid?.let { pending ->',
    '        run {\n            ui.pendingPairingSsid?.takeIf { !streaming }?.let { pending ->',
    1
)
dash_src = dash_src.replace(
    'if (!wifiEnabled) "Wi-Fi is turned off" else when (ui.stage) {\n                                ConnStage.OFFLINE -> "Connect to Tripper Dash"',
    'if (streaming) "Connected to Tripper Dash" else if (!wifiEnabled) "Wi-Fi is turned off" else when (ui.stage) {\n                                ConnStage.OFFLINE -> "Connect to Tripper Dash"',
    1
)
dash_src = dash_src.replace(
    'if (!wifiEnabled) "Turn on Wi-Fi to connect to your Tripper." else when (ui.stage) {\n                                ConnStage.OFFLINE -> "Wi-Fi + handshake + stream, one tap"',
    'if (streaming) "Your Tripper display is connected." else if (!wifiEnabled) "Turn on Wi-Fi to connect to your Tripper." else when (ui.stage) {\n                                ConnStage.OFFLINE -> "Wi-Fi + handshake + stream, one tap"',
    1
)
dash_src = dash_src.replace(
    '                    if (ui.stage == ConnStage.OFFLINE || ui.stage == ConnStage.ERROR) {\n                        OpenDashBtn(\n                            if (!wifiEnabled) "Turn on Wi-Fi" else "Connect",\n                            onClick = { connectOrOpenWifi() },\n                            icon = OpenDashIcons.Wifi, variant = BtnVariant.Primary, size = BtnSize.Sm,\n                        )\n                    } else {\n                        OpenDashBtn("Cancel", onClick = { vm.disconnect() }, variant = BtnVariant.Ghost, size = BtnSize.Sm)\n                    }',
    '''                    when {
                        streaming -> OpenDashBtn("Disconnect", onClick = { vm.disconnect() }, variant = BtnVariant.Ghost, size = BtnSize.Sm)
                        ui.stage == ConnStage.WIFI || ui.stage == ConnStage.AUTH ->
                            OpenDashBtn("Cancel", onClick = { vm.disconnect() }, variant = BtnVariant.Ghost, size = BtnSize.Sm)
                        else -> OpenDashBtn(
                            if (!wifiEnabled) "Turn on Wi-Fi" else "Connect",
                            onClick = { connectOrOpenWifi() },
                            icon = OpenDashIcons.Wifi, variant = BtnVariant.Primary, size = BtnSize.Sm,
                        )
                    }''',
    1
)
dash_file.write_text(dash_src)

# Call history is read from Android's existing call log, so older calls are
# included even if they happened before the Tripper connected. Access is optional
# and protected by Android's READ_CALL_LOG runtime permission.
manifest = base.parents[5]/"src/main/AndroidManifest.xml"
manifest_src = manifest.read_text()
if 'android.permission.READ_CALL_LOG' not in manifest_src:
    manifest_src = manifest_src.replace(
        '    <uses-permission android:name="android.permission.ANSWER_PHONE_CALLS" />',
        '    <uses-permission android:name="android.permission.ANSWER_PHONE_CALLS" />\n    <uses-permission android:name="android.permission.READ_CALL_LOG" />',
        1
    )
manifest.write_text(manifest_src)

dash_src = dash_file.read_text()
dash_src = dash_src.replace(
    '            add(Manifest.permission.ACCESS_FINE_LOCATION)\n        }.toTypedArray()\n    }\n    val requestedPermissions = remember {',
    '            add(Manifest.permission.ACCESS_FINE_LOCATION)\n        }.toTypedArray()\n    }\n    val requestedPermissions = remember {',
    1
)
dash_src = dash_src.replace(
    '            addAll(essentialPermissions)\n            if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.TIRAMISU)',
    '            addAll(essentialPermissions)\n            add(Manifest.permission.READ_CALL_LOG)\n            if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.TIRAMISU)',
    1
)
dash_file.write_text(dash_src)

vm_file = base/"viewmodel/DashViewModel.kt"
vm_src = vm_file.read_text()
if "private fun daikichiRecentCallHistory()" not in vm_src:
    call_history = r'''
    @Volatile private var daikichiCallHistoryCache: List<String> = emptyList()
    @Volatile private var daikichiCallHistoryLoadedAt: Long = 0L

    @android.annotation.SuppressLint("MissingPermission")
    private fun daikichiRecentCallHistory(): List<String> {
        val now = System.currentTimeMillis()
        if (now - daikichiCallHistoryLoadedAt < 60_000L) return daikichiCallHistoryCache
        if (androidx.core.content.ContextCompat.checkSelfPermission(
                getApplication<Application>(), android.Manifest.permission.READ_CALL_LOG
            ) != android.content.pm.PackageManager.PERMISSION_GRANTED
        ) return listOf("Allow call history access in Daikichi")
        val rows = mutableListOf<String>()
        runCatching {
            val cursor = getApplication<Application>().contentResolver.query(
                android.provider.CallLog.Calls.CONTENT_URI,
                arrayOf(android.provider.CallLog.Calls.CACHED_NAME,
                    android.provider.CallLog.Calls.NUMBER,
                    android.provider.CallLog.Calls.TYPE,
                    android.provider.CallLog.Calls.DATE),
                null, null, android.provider.CallLog.Calls.DATE + " DESC"
            )
            cursor?.use {
                val nameCol = it.getColumnIndex(android.provider.CallLog.Calls.CACHED_NAME)
                val numberCol = it.getColumnIndex(android.provider.CallLog.Calls.NUMBER)
                val typeCol = it.getColumnIndex(android.provider.CallLog.Calls.TYPE)
                val dateCol = it.getColumnIndex(android.provider.CallLog.Calls.DATE)
                while (it.moveToNext() && rows.size < 4) {
                    val name = if (nameCol >= 0) it.getString(nameCol) else null
                    val number = if (numberCol >= 0) it.getString(numberCol) else null
                    val type = if (typeCol >= 0) it.getInt(typeCol) else 0
                    val date = if (dateCol >= 0) it.getLong(dateCol) else 0L
                    val label = name?.takeIf { value -> value.isNotBlank() } ?: number ?: "Unknown"
                    val kind = when (type) {
                        android.provider.CallLog.Calls.INCOMING_TYPE -> "Incoming"
                        android.provider.CallLog.Calls.OUTGOING_TYPE -> "Outgoing"
                        android.provider.CallLog.Calls.MISSED_TYPE -> "Missed"
                        android.provider.CallLog.Calls.REJECTED_TYPE -> "Rejected"
                        android.provider.CallLog.Calls.BLOCKED_TYPE -> "Blocked"
                        else -> "Call"
                    }
                    val whenText = java.text.SimpleDateFormat("dd MMM  HH:mm", java.util.Locale.getDefault())
                        .format(java.util.Date(date))
                    rows += "$kind  ·  $label  ·  $whenText"
                }
            }
        }
        daikichiCallHistoryCache = if (rows.isEmpty()) listOf("No recent calls") else rows
        daikichiCallHistoryLoadedAt = now
        return daikichiCallHistoryCache
    }
'''
    # Insert immediately before the Calls renderer added by the launcher patch.
    marker = "    private fun drawDaikichiCallsScreen(canvas: Canvas, caller: String?) {"
    if marker not in vm_src: raise SystemExit("Calls screen renderer not found for call-history patch")
    vm_src = vm_src.replace(marker, call_history + "\n    private fun drawDaikichiCallsScreen(canvas: Canvas, caller: String?) {", 1)

    # Reset paint alignment explicitly: the DAIKICHI header had left-aligned
    # launcherMutedPaint and that mutable Paint was reused by subtitles/Calls.
    vm_src = vm_src.replace(
        '        launcherMutedPaint.textSize = 10f\n        canvas.drawText(listOf("Navigation", "Now playing", "Phone", "Lock screen")[selected],',
        '        launcherMutedPaint.textAlign = android.graphics.Paint.Align.CENTER\n        launcherMutedPaint.textSize = 10f\n        canvas.drawText(listOf("Navigation", "Now playing", "Phone", "Lock screen")[selected],',
        1
    )
    vm_src = vm_src.replace(
        '        launcherMutedPaint.textSize = 11f\n        canvas.drawText(if (caller == null) "No active call" else "Incoming call",',
        '        launcherMutedPaint.textAlign = android.graphics.Paint.Align.CENTER\n        launcherMutedPaint.textSize = 11f\n        canvas.drawText(if (caller == null) "No active call" else "Incoming call",',
        1
    )
    vm_src = vm_src.replace(
        '        canvas.drawText("UP · Back to launcher", w/2f, h-30f, launcherMutedPaint)',
        '''        val history = daikichiRecentCallHistory()
        launcherMutedPaint.textSize = 8.5f
        history.take(4).forEachIndexed { index, line ->
            canvas.drawText(line.take(58), w/2f, 205f + index*17f, launcherMutedPaint)
        }
        launcherMutedPaint.textSize = 9f
        canvas.drawText("UP · Back to launcher", w/2f, h-18f, launcherMutedPaint)''',
        1
    )
    vm_file.write_text(vm_src)


# ── Daikichi Tripper Simulator: on-phone interactive dummy dash ──
sim_file = base/"ui/screens/TripperSimulatorScreen.kt"
sim_file.write_text(r"""package com.example.opendash.ui.screens

import androidx.compose.foundation.Canvas
import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.geometry.Size
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.StrokeCap
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import kotlin.math.cos
import kotlin.math.sin

private data class SimApp(val name: String, val glyph: String, val hint: String)
private val simApps = listOf(
    SimApp("Maps", "⌖", "Navigation preview"),
    SimApp("Music", "♫", "Media player preview"),
    SimApp("Calls", "☎", "Phone controls preview"),
    SimApp("Weather", "☂", "Weather preview"),
    SimApp("Speed", "◉", "Speedometer preview"),
    SimApp("Bluetooth", "ᛒ", "Device centre preview"),
    SimApp("Themes", "◐", "Display customisation"),
    SimApp("Lock", "⌑", "Lock screen preview"),
)

@Composable
fun TripperSimulatorScreen() {
    var selected by remember { mutableIntStateOf(0) }
    var speed by remember { mutableFloatStateOf(0f) }
    var demoMode by remember { mutableStateOf("Launcher") }
    var demoCall by remember { mutableStateOf(false) }
    var night by remember { mutableStateOf(true) }
    val bg = if (night) Color(0xFF080D16) else Color(0xFFE8EEF5)
    val fg = if (night) Color(0xFFF4F7FC) else Color(0xFF101923)
    val muted = if (night) Color(0xFF9EACC2) else Color(0xFF526274)
    val accent = Color(0xFF35D9F2)
    Column(
        Modifier.fillMaxSize().background(MaterialTheme.colorScheme.background)
            .verticalScroll(rememberScrollState()).padding(horizontal = 16.dp, vertical = 14.dp),
        verticalArrangement = Arrangement.spacedBy(14.dp)
    ) {
        Row(verticalAlignment = Alignment.CenterVertically) {
            Column(Modifier.weight(1f)) {
                Text("TRIPPER SIMULATOR", color = MaterialTheme.colorScheme.primary,
                    fontSize = 11.sp, fontWeight = FontWeight.Bold, letterSpacing = 1.6.sp)
                Text("Dummy Dash", color = MaterialTheme.colorScheme.onBackground,
                    fontSize = 27.sp, fontWeight = FontWeight.Black)
                Text("On-phone preview · no motorcycle required",
                    color = MaterialTheme.colorScheme.onSurfaceVariant, fontSize = 12.sp)
            }
            TextButton(onClick = { night = !night }) { Text(if (night) "Night" else "Day") }
        }
        Card(shape = RoundedCornerShape(28.dp), colors = CardDefaults.cardColors(containerColor = bg)) {
            Column(Modifier.fillMaxWidth().padding(14.dp), horizontalAlignment = Alignment.CenterHorizontally) {
                Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.SpaceBetween) {
                    Text("DAIKICHI", color = accent, fontSize = 10.sp, fontWeight = FontWeight.Bold, letterSpacing = 1.5.sp)
                    Text("SIMULATION · NOT CONNECTED", color = muted, fontSize = 9.sp, fontWeight = FontWeight.Bold)
                }
                Spacer(Modifier.height(10.dp))
                Box(Modifier.fillMaxWidth().aspectRatio(1f), contentAlignment = Alignment.Center) {
                    Canvas(Modifier.fillMaxSize()) {
                        val c = Offset(size.width / 2f, size.height / 2f)
                        val radius = size.minDimension * .46f
                        drawCircle(Color(0xFF020407), radius = radius + 9.dp.toPx())
                        drawCircle(Color(0xFF252D39), radius = radius, style = androidx.compose.ui.graphics.drawscope.Stroke(8.dp.toPx()))
                        drawCircle(Color(0xFF101B2B), radius = radius - 8.dp.toPx())
                        drawArc(accent, 135f, 270f * (speed / 180f).coerceIn(0f, 1f),
                            false, topLeft = Offset(c.x-radius*.78f,c.y-radius*.78f),
                            size = Size(radius*1.56f,radius*1.56f),
                            style = androidx.compose.ui.graphics.drawscope.Stroke(5.dp.toPx(), cap = StrokeCap.Round))
                        for (i in 0..8) {
                            val a = Math.toRadians((135 + i*33.75).toDouble())
                            val r1 = radius*.82f; val r2 = radius*.88f
                            drawLine(muted, Offset(c.x+cos(a).toFloat()*r1,c.y+sin(a).toFloat()*r1),
                                Offset(c.x+cos(a).toFloat()*r2,c.y+sin(a).toFloat()*r2), 2.dp.toPx())
                        }
                    }
                    Column(horizontalAlignment = Alignment.CenterHorizontally) {
                        Text(if (demoMode == "Launcher") simApps[selected].glyph else "◉",
                            color = accent, fontSize = 42.sp, fontWeight = FontWeight.Bold)
                        Text(if (demoMode == "Launcher") simApps[selected].name.uppercase() else demoMode.uppercase(),
                            color = fg, fontSize = 17.sp, fontWeight = FontWeight.Black)
                        Text(simApps[selected].hint, color = muted, fontSize = 10.sp)
                        Spacer(Modifier.height(5.dp))
                        Text(speed.toInt().toString(), color = fg, fontSize = 54.sp, fontWeight = FontWeight.Black)
                        Text("km/h  ·  SIMULATED", color = muted, fontSize = 10.sp, fontWeight = FontWeight.Bold)
                    }
                    Text("N", Modifier.align(Alignment.BottomCenter).padding(bottom = 10.dp),
                        color = Color(0xFF54D98A), fontSize = 16.sp, fontWeight = FontWeight.Black)
                }
                Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.SpaceBetween) {
                    Text("ODO  0.0 km", color = muted, fontSize = 10.sp)
                    Text("GPS DEMO", color = muted, fontSize = 10.sp)
                    Text("FUEL  —", color = muted, fontSize = 10.sp)
                }
            }
        }
        Card(shape = RoundedCornerShape(22.dp), colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.surfaceContainerHigh)) {
            Column(Modifier.padding(16.dp), verticalArrangement = Arrangement.spacedBy(10.dp)) {
                Row(verticalAlignment = Alignment.CenterVertically) {
                    Text("Launcher carousel", Modifier.weight(1f), color = fg, fontWeight = FontWeight.Bold)
                    Text("4 visible · 8 apps", color = muted, fontSize = 11.sp)
                }
                Row(horizontalArrangement = Arrangement.spacedBy(7.dp)) {
                    repeat(4) { offset ->
                        val index = (selected + offset).mod(simApps.size)
                        Column(Modifier.weight(1f).background(if (offset == 0) Color(0xFF173B55) else Color(0xFF182333),
                            RoundedCornerShape(13.dp)).clickable { selected = index; demoMode = "Launcher" }.padding(vertical = 10.dp),
                            horizontalAlignment = Alignment.CenterHorizontally) {
                            Text(simApps[index].glyph, color = if (offset == 0) accent else fg, fontSize = 20.sp)
                            Text(simApps[index].name, color = if (offset == 0) accent else muted, fontSize = 9.sp, fontWeight = FontWeight.Bold)
                        }
                    }
                }
                Row(horizontalArrangement = Arrangement.spacedBy(10.dp), modifier = Modifier.fillMaxWidth()) {
                    OutlinedButton(onClick = { selected = (selected - 1).mod(simApps.size); demoMode = "Launcher" },
                        modifier = Modifier.weight(1f)) { Text("‹ Left") }
                    Button(onClick = { demoMode = simApps[selected].name },
                        modifier = Modifier.weight(1f)) { Text("Open") }
                    OutlinedButton(onClick = { selected = (selected + 1).mod(simApps.size); demoMode = "Launcher" },
                        modifier = Modifier.weight(1f)) { Text("Right ›") }
                }
                if (demoMode != "Launcher") {
                    Text(simApps[selected].name + " · " + simApps[selected].hint,
                        color = MaterialTheme.colorScheme.onSurface, fontWeight = FontWeight.SemiBold)
                    Text("This is a simulator screen. Live data and bike controls are not connected.",
                        color = MaterialTheme.colorScheme.onSurfaceVariant, fontSize = 12.sp)
                    TextButton(onClick = { demoMode = "Launcher" }) { Text("Return to launcher") }
                }
            }
        }
        Card(shape = RoundedCornerShape(22.dp), colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.surfaceContainerHigh)) {
            Column(Modifier.padding(16.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
                Text("Demo controls", color = MaterialTheme.colorScheme.onSurface, fontWeight = FontWeight.Bold)
                Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.SpaceBetween) {
                    Text("Simulated speed", color = MaterialTheme.colorScheme.onSurfaceVariant, fontSize = 13.sp)
                    Text(speed.toInt().toString() + " km/h", color = MaterialTheme.colorScheme.primary, fontWeight = FontWeight.Bold)
                }
                Slider(value = speed, onValueChange = { speed = it }, valueRange = 0f..180f)
                Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                    OutlinedButton(onClick = { speed = 0f }, modifier = Modifier.weight(1f)) { Text("Stop") }
                    OutlinedButton(onClick = { speed = 40f }, modifier = Modifier.weight(1f)) { Text("40") }
                    OutlinedButton(onClick = { speed = 80f }, modifier = Modifier.weight(1f)) { Text("80") }
                    OutlinedButton(onClick = { speed = 120f }, modifier = Modifier.weight(1f)) { Text("120") }
                }
                Row(verticalAlignment = Alignment.CenterVertically) {
                    Text("Simulate incoming call", Modifier.weight(1f), color = MaterialTheme.colorScheme.onSurface, fontSize = 13.sp)
                    Switch(checked = demoCall, onCheckedChange = { demoCall = it })
                }
                if (demoCall) Text("Incoming call · Demo Rider", color = MaterialTheme.colorScheme.primary, fontWeight = FontWeight.Bold)
            }
        }
        Text("All values on this page are simulated. This screen cannot control the motorcycle or replace the real instrument cluster.",
            color = muted, fontSize = 11.sp)
    }
}
""")

nav_file = base/"ui/navigation/AppNavigation.kt"
nav_src = nav_file.read_text()
if 'object Simulator : Screen("simulator")' not in nav_src:
    nav_src = nav_src.replace('    object Settings : Screen("settings")',
                              '    object Settings : Screen("settings")\n    object Simulator : Screen("simulator")')
nav_src = nav_src.replace(
'''    NavTab(Screen.Home, OpenDashIcons.Home, "Home"),
    NavTab(Screen.Settings, OpenDashIcons.Gear, "More"),''',
'''    NavTab(Screen.Home, OpenDashIcons.Home, "Home"),
    NavTab(Screen.Simulator, OpenDashIcons.Dash, "Simulator"),
    NavTab(Screen.Settings, OpenDashIcons.Gear, "Settings"),''')
if 'composable(Screen.Simulator.route)' not in nav_src:
    nav_src = nav_src.replace(
'''                composable(Screen.Settings.route) {''',
'''                composable(Screen.Simulator.route) {
                    TripperSimulatorScreen()
                }

                composable(Screen.Settings.route) {''',1)
nav_src = nav_src.replace('    Screen.Settings.route -> 40',
                          '    Screen.Simulator.route -> 35\n    Screen.Settings.route -> 40')
nav_file.write_text(nav_src)


# ── Ensure Simulator is actually reachable from the app shell and Home ──
import re
nav_file = base/"ui/navigation/AppNavigation.kt"
nav_src = nav_file.read_text()
nav_src, n = re.subn(
    r"private val bottomTabs = listOf\(.*?\n\)",
    '''private val bottomTabs = listOf(
    NavTab(Screen.Home, OpenDashIcons.Home, "Home"),
    NavTab(Screen.Simulator, OpenDashIcons.Dash, "Simulator"),
    NavTab(Screen.Settings, OpenDashIcons.Gear, "Settings"),
)''',
    nav_src, count=1, flags=re.S
)
if n != 1:
    raise SystemExit("Could not install Simulator bottom navigation tab")
if 'object Simulator : Screen("simulator")' not in nav_src:
    nav_src = nav_src.replace('    object Settings : Screen("settings")',
                              '    object Settings : Screen("settings")\n    object Simulator : Screen("simulator")', 1)
if 'composable(Screen.Simulator.route)' not in nav_src:
    nav_src = nav_src.replace('                composable(Screen.Settings.route) {',
        '                composable(Screen.Simulator.route) { TripperSimulatorScreen() }\n\n                composable(Screen.Settings.route) {', 1)
nav_src = nav_src.replace('    Screen.Settings.route -> 40',
                          '    Screen.Simulator.route -> 35\n    Screen.Settings.route -> 40')
nav_file.write_text(nav_src)

# Home gets a second entry point. Insert before its final spacer, without changing the rest.
home_file = base/"ui/screens/HomeScreen.kt"
home_src = home_file.read_text()
if "Open Tripper Simulator" not in home_src:
    marker = '        Spacer(Modifier.height(10.dp))'
    if marker not in home_src:
        raise SystemExit("Home shortcut insertion point not found")
    home_src = home_src.replace(marker, '''        Card(
            modifier = Modifier.fillMaxWidth().clickable { onNavigate("simulator") },
            shape = RoundedCornerShape(22.dp),
            colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.surfaceContainerHigh)
        ) {
            Row(Modifier.padding(18.dp), verticalAlignment = androidx.compose.ui.Alignment.CenterVertically) {
                Column(Modifier.weight(1f), verticalArrangement = Arrangement.spacedBy(4.dp)) {
                    Text("TRIPPER SIMULATOR", color = MaterialTheme.colorScheme.primary,
                        fontSize = 10.sp, fontWeight = FontWeight.Bold, letterSpacing = 1.3.sp)
                    Text("Open Tripper Simulator", color = MaterialTheme.colorScheme.onSurface,
                        fontWeight = FontWeight.Bold)
                    Text("Try the dummy dash without connecting your bike.",
                        color = MaterialTheme.colorScheme.onSurfaceVariant, fontSize = 12.sp)
                }
                Text("›", color = MaterialTheme.colorScheme.primary, fontSize = 28.sp)
            }
        }
        Spacer(Modifier.height(10.dp))''', 1)
    home_file.write_text(home_src)

# Route Home's shortcut to the simulator.
nav_src = nav_file.read_text()
nav_src = nav_src.replace('                                "rides" -> navController.navigate(Screen.Rides.route)',
                            '                                "rides" -> navController.navigate(Screen.Rides.route)\n                                "simulator" -> navController.navigate(Screen.Simulator.route)')
nav_file.write_text(nav_src)


# ── Restore Wallpaper and Music as permanent bottom tabs; retain Simulator ──
nav_file = base/"ui/navigation/AppNavigation.kt"
nav_src = nav_file.read_text()
import re
nav_src, count = re.subn(
    r"private val bottomTabs = listOf\(.*?\n\)",
    '''private val bottomTabs = listOf(
    NavTab(Screen.Home, OpenDashIcons.Home, "Home"),
    NavTab(Screen.Wallpaper, OpenDashIcons.Dash, "Wallpaper"),
    NavTab(Screen.Music, OpenDashIcons.Dash, "Music"),
    NavTab(Screen.Simulator, OpenDashIcons.Dash, "Simulator"),
    NavTab(Screen.Settings, OpenDashIcons.Gear, "Settings"),
)''',
    nav_src, count=1, flags=re.S
)
if count != 1:
    raise SystemExit("Could not restore Wallpaper/Music tabs")
if 'object Wallpaper : Screen("wallpaper")' not in nav_src:
    nav_src = nav_src.replace('    object Home : Screen("home")',
        '    object Home : Screen("home")\n    object Wallpaper : Screen("wallpaper")',1)
if 'object Music : Screen("music")' not in nav_src:
    nav_src = nav_src.replace('    object Wallpaper : Screen("wallpaper")',
        '    object Wallpaper : Screen("wallpaper")\n    object Music : Screen("music")',1)
if 'composable(Screen.Wallpaper.route)' not in nav_src:
    anchor = '                composable(Screen.Simulator.route)'
    if anchor not in nav_src: raise SystemExit("Simulator route anchor missing")
    nav_src = nav_src.replace(anchor,
        '                composable(Screen.Wallpaper.route) { WallpaperScreen(vm = dashViewModel) }\n\n'+anchor,1)
if 'composable(Screen.Music.route)' not in nav_src:
    anchor = '                composable(Screen.Wallpaper.route)'
    if anchor not in nav_src: raise SystemExit("Wallpaper route anchor missing for Music")
    nav_src = nav_src.replace(anchor,
        '                composable(Screen.Music.route) { MusicScreen(vm = dashViewModel) }\n\n'+anchor,1)
nav_src = nav_src.replace('    Screen.Simulator.route -> 35',
    '    Screen.Wallpaper.route -> 5\n    Screen.Music.route -> 10\n    Screen.Simulator.route -> 35')
nav_file.write_text(nav_src)


# ── Remove the Dummy Dash / Simulator feature at the user's request ──
sim_nav = base/"ui/navigation/AppNavigation.kt"
sim_nav_src = sim_nav.read_text()
sim_nav_src = sim_nav_src.replace('    NavTab(Screen.Simulator, OpenDashIcons.Dash, "Simulator"),\n','')
sim_nav_src = sim_nav_src.replace('    object Simulator : Screen("simulator")\n','')
sim_nav_src = sim_nav_src.replace('                composable(Screen.Simulator.route) { TripperSimulatorScreen() }\n\n','')
sim_nav_src = sim_nav_src.replace('    Screen.Simulator.route -> 35\n','')
sim_nav.write_text(sim_nav_src)

sim_home = base/"ui/screens/HomeScreen.kt"
sim_home_src = sim_home.read_text()
sim_start = sim_home_src.find('        Card(\n            modifier = Modifier.fillMaxWidth().clickable { onNavigate("simulator") },')
if sim_start >= 0:
    sim_end = sim_home_src.find('        Spacer(Modifier.height(10.dp))', sim_start)
    if sim_end < 0:
        raise SystemExit("Could not safely remove Simulator Home card")
    sim_home_src = sim_home_src[:sim_start] + sim_home_src[sim_end:]
sim_home.write_text(sim_home_src)

sim_file = base/"ui/screens/TripperSimulatorScreen.kt"
if sim_file.exists():
    sim_file.unlink()


# ── Keep the Android media session alive when the Music tab is not visible ──
# The Music screen starts the observer when opened, but disposing the screen must
# not stop/unbind it: the Tripper Dash reads the same active media session globally.
music = base/"ui/screens/MusicScreen.kt"
music_src = music.read_text()
music_src = music_src.replace(
    "onDispose { vm.stopMediaForUi() }",
    "onDispose { /* Keep media-session observer alive across tab changes. */ }"
)
music.write_text(music_src)

# Make start() idempotent because the rider may revisit the Music tab many times.
provider = base/"media/MediaInfoProvider.kt"
provider_src = provider.read_text()
if "private var mediaObserverStarted = false" not in provider_src:
    provider_src = provider_src.replace(
        "    private var controller: MediaController? = null",
        "    private var controller: MediaController? = null\n    @Volatile private var mediaObserverStarted = false"
    )
    provider_src = provider_src.replace(
        "    fun start() {\n        if (!isAccessGranted(context)) {",
        "    @Synchronized fun start() {\n        if (mediaObserverStarted) return\n        if (!isAccessGranted(context)) {"
    )
    provider_src = provider_src.replace(
        "        runCatching {\n            sessionManager?.addOnActiveSessionsChangedListener(sessionsCallback, listenerComponent)",
        "        runCatching {\n            sessionManager?.addOnActiveSessionsChangedListener(sessionsCallback, listenerComponent)\n            mediaObserverStarted = true"
    )
    provider_src = provider_src.replace(
        "    fun stop() {\n        runCatching { sessionManager?.removeOnActiveSessionsChangedListener(sessionsCallback) }",
        "    @Synchronized fun stop() {\n        mediaObserverStarted = false\n        runCatching { sessionManager?.removeOnActiveSessionsChangedListener(sessionsCallback) }"
    )
provider.write_text(provider_src)


# MapTiler phone map configuration
gradle_file = Path('app/build.gradle.kts')
gradle_src = gradle_file.read_text()
if 'MAPTILER_API_KEY' not in gradle_src:
    gradle_src = gradle_src.replace('val googleWebClientId = providers.gradleProperty("GOOGLE_WEB_CLIENT_ID").orNull', 'val mapTilerApiKey = providers.gradleProperty("MAPTILER_API_KEY").orNull.orEmpty()\nval googleWebClientId = providers.gradleProperty("GOOGLE_WEB_CLIENT_ID").orNull', 1)
    gradle_src = gradle_src.replace('        testInstrumentationRunner = "androidx.test.runner.AndroidJUnitRunner"', '        buildConfigField("String", "MAPTILER_API_KEY", "\\"\${mapTilerApiKey}\\"")\n        testInstrumentationRunner = "androidx.test.runner.AndroidJUnitRunner"', 1)
gradle_file.write_text(gradle_src)
map_file = base/'ui/components/OpenDashMap.kt'
map_src = map_file.read_text()
# Keep the phone's interactive vector map on the proven, keyless OpenFreeMap style.
# MapTiler is used only for Tripper raster tiles, with a fallback on failed requests.
map_src = map_src.replace('fromUri(mapStyleUrl())', 'fromUri(STYLE_URL)')
map_file.write_text(map_src)

# Final simulator purge: remove both historical multiline and compact route insertions.
import re
nav_file = base/'ui/navigation/AppNavigation.kt'
nav_src = nav_file.read_text()
nav_src = re.sub(r'\n\s*composable\(Screen\.Simulator\.route\)\s*\{.*?\n\s*\}\s*\n', '\n', nav_src, flags=re.S)
nav_src = re.sub(r'^.*Screen\.Simulator.*(?:\n|$)', '', nav_src, flags=re.M)
nav_src = nav_src.replace('TripperSimulatorScreen()', '')
nav_file.write_text(nav_src)


# ── Experimental 24 FPS mode + outgoing calls from recent-call history ──
settings_file = base/"ui/screens/SettingsScreen.kt"
settings_src = settings_file.read_text()
settings_src = settings_src.replace(
    '"Performance" -> "12 FPS · highest responsiveness · highest battery use"',
    '"Experimental 24 FPS" -> "24 FPS · experimental · highest heat and battery use"\n                    "Performance" -> "12 FPS · highest responsiveness · highest battery use"'
)
settings_src = settings_src.replace(
    '                                "Smooth" -> "Performance"\n                                else -> "Normal"',
    '                                "Smooth" -> "Performance"\n                                "Performance" -> "Experimental 24 FPS"\n                                else -> "Normal"'
)
settings_file.write_text(settings_src)

edit(base/"dash/video/DashEncoder.kt",
     "        const val FPS     = 12",
     "        const val FPS     = 24")
# Add 24 FPS as an opt-in target while tolerating upstream constant layout changes.
fps_vm = base/"viewmodel/DashViewModel.kt"
fps_src = fps_vm.read_text()
if "FPS_EXPERIMENTAL" not in fps_src:
    fps_src = fps_src.replace("private const val FPS_PERFORMANCE = 12", "private const val FPS_PERFORMANCE = 12\\n        private const val FPS_EXPERIMENTAL = 24", 1)
fps_src = fps_src.replace('"Performance" -> FPS_PERFORMANCE\\n                     "Smooth" -> FPS_SMOOTH', '"Experimental 24 FPS" -> FPS_EXPERIMENTAL\\n                     "Performance" -> FPS_PERFORMANCE\\n                     "Smooth" -> FPS_SMOOTH', 1)
fps_src = fps_src.replace(r"\n", "\n")
fps_vm.write_text(fps_src)

# Expose direct outgoing calls only after the user explicitly grants CALL_PHONE.
manifest = base.parents[5]/"src/main/AndroidManifest.xml"
manifest_src = manifest.read_text()
if "android.permission.CALL_PHONE" not in manifest_src:
    manifest_src = manifest_src.replace(
        '    <uses-permission android:name="android.permission.READ_CALL_LOG" />',
        '    <uses-permission android:name="android.permission.READ_CALL_LOG" />\n    <uses-permission android:name="android.permission.CALL_PHONE" />', 1
    )
manifest.write_text(manifest_src)

dash_file = base/"ui/screens/DashScreen.kt"
dash_src = dash_file.read_text()
dash_src = dash_src.replace(
    '            add(Manifest.permission.READ_CALL_LOG)\n            if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.TIRAMISU)',
    '            add(Manifest.permission.READ_CALL_LOG)\n            add(Manifest.permission.CALL_PHONE)\n            if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.TIRAMISU)', 1
)
dash_file.write_text(dash_src)

vm_file = base/"viewmodel/DashViewModel.kt"
vm_src = vm_file.read_text()
# Store dialable numbers alongside the already-rendered call history rows.
if "daikichiRecentCallNumbers" not in vm_src:
    vm_src = vm_src.replace(
        "    @Volatile private var daikichiCallHistoryCache: List<String> = emptyList()",
        "    @Volatile private var daikichiCallHistoryCache: List<String> = emptyList()\n    @Volatile private var daikichiRecentCallNumbers: List<String> = emptyList()\n    @Volatile private var daikichiSelectedCallIndex: Int = 0", 1
    )
    vm_src = vm_src.replace(
        "        val rows = mutableListOf<String>()\n        runCatching {",
        "        val rows = mutableListOf<String>()\n        val numbers = mutableListOf<String>()\n        runCatching {", 1
    )
    vm_src = vm_src.replace(
        '                    rows += "$kind  ·  $label  ·  $whenText"',
        '                    rows += "$kind  ·  $label  ·  $whenText"\n                    numbers += number.orEmpty()', 1
    )
    vm_src = vm_src.replace(
        "        daikichiCallHistoryCache = if (rows.isEmpty()) listOf(\"No recent calls\") else rows",
        "        daikichiCallHistoryCache = if (rows.isEmpty()) listOf(\"No recent calls\") else rows\n        daikichiRecentCallNumbers = numbers", 1
    )
    # Dial the currently highlighted entry; avoid dialing empty/unknown numbers.
    marker = "    private fun drawDaikichiCallsScreen(canvas: Canvas, caller: String?) {"
    dial = r'''    private fun dialSelectedRecentCall() {
        val numbers = daikichiRecentCallNumbers
        val number = numbers.getOrNull(daikichiSelectedCallIndex)?.takeIf { it.isNotBlank() } ?: return
        val app = getApplication<Application>()
        if (androidx.core.content.ContextCompat.checkSelfPermission(
                app, android.Manifest.permission.CALL_PHONE
            ) != android.content.pm.PackageManager.PERMISSION_GRANTED
        ) {
            _ui.value = _ui.value.copy(lastButton = "Allow Phone permission on the phone first")
            return
        }
        runCatching {
            val intent = android.content.Intent(
                android.content.Intent.ACTION_CALL,
                android.net.Uri.parse("tel:" + android.net.Uri.encode(number))
            ).addFlags(android.content.Intent.FLAG_ACTIVITY_NEW_TASK)
            app.startActivity(intent)
        }.onFailure {
            _ui.value = _ui.value.copy(lastButton = "Unable to start call")
        }
    }

'''
    if marker not in vm_src: raise SystemExit("Calls renderer marker missing for dial action")
    vm_src = vm_src.replace(marker, dial + marker, 1)

# Joystick: left/right highlight recent calls; centre calls the selected number.
old = '''                    tripperMode == "MUSIC" && centreCode >= 0 && code == centreCode -> { mediaInfo.togglePlayback(); label = "Play / pause" }
                    tripperMode == "MUSIC" && code == leftCode -> { mediaInfo.skipPrevious(); label = "Previous track" }'''
new = '''                    tripperMode == "CALLS" && code == leftCode -> {
                        daikichiSelectedCallIndex = (daikichiSelectedCallIndex + 3) % 4
                        label = "Previous recent call"
                    }
                    tripperMode == "CALLS" && code == rightCode -> {
                        daikichiSelectedCallIndex = (daikichiSelectedCallIndex + 1) % 4
                        label = "Next recent call"
                    }
                    tripperMode == "CALLS" && centreCode >= 0 && code == centreCode -> {
                        dialSelectedRecentCall()
                        label = "Calling selected recent number"
                    }
                    tripperMode == "MUSIC" && centreCode >= 0 && code == centreCode -> { mediaInfo.togglePlayback(); label = "Play / pause" }
                    tripperMode == "MUSIC" && code == leftCode -> { mediaInfo.skipPrevious(); label = "Previous track" }'''
if old in vm_src: vm_src = vm_src.replace(old,new,1)
else: raise SystemExit("Joystick music action anchor missing for Calls controls")

# Render selectable history with a visible highlight and clear control hints.
vm_src = vm_src.replace(
    '"CALLS" -> drawDaikichiCallsScreen(canvas, CallInfoProvider.incomingCall.value?.caller)',
    '"CALLS" -> drawDaikichiCallsScreen(canvas, CallInfoProvider.incomingCall.value?.caller)', 1
)
vm_src = vm_src.replace(
    '        history.take(4).forEachIndexed { index, line ->\n            canvas.drawText(line.take(58), w/2f, 205f + index*17f, launcherMutedPaint)\n        }\n        launcherMutedPaint.textSize = 9f\n        canvas.drawText("UP · Back to launcher", w/2f, h-18f, launcherMutedPaint)',
    '''        history.take(4).forEachIndexed { index, line ->
            val y = 205f + index*17f
            if (index == daikichiSelectedCallIndex) {
                val hi = android.graphics.Paint(android.graphics.Paint.ANTI_ALIAS_FLAG).apply { color = 0xFF245A83.toInt() }
                canvas.drawRoundRect(18f, y-11f, w-18f, y+4f, 5f, 5f, hi)
            }
            canvas.drawText(line.take(58), w/2f, y, launcherMutedPaint)
        }
        launcherMutedPaint.textSize = 9f
        canvas.drawText("LEFT/RIGHT · SELECT     CENTRE · CALL", w/2f, h-30f, launcherMutedPaint)
        canvas.drawText("UP · Back to launcher", w/2f, h-16f, launcherMutedPaint)''', 1
)
vm_file.write_text(vm_src)


# ── Tripper Dash raster tiles: MapTiler first, OpenStreetMap fallback ──
tile_file = base/"dash/map/TileProvider.kt"
tile_src = tile_file.read_text()
tile_src = tile_src.replace(
'''        // Actual Google Maps roadmap tiles (the colours/contrast the rider wants —
        // distinct building fills, clear white roads). This is Google's tile endpoint;
        // it's used here for a PERSONAL, single-user, non-distributed build. The
        // compliant alternative for any public release is Google's Map Tiles API
        // (session token + the existing MAPS_API_KEY). Format args: (z, x, y).
        private const val URL_TEMPLATE =
            "https://mt1.google.com/vt/lyrs=m&hl=en&z=%d&x=%d&y=%d"
        // Browser-like UA so the tile endpoint serves us normally.
        private const val USER_AGENT =
            "Mozilla/5.0 (Linux; Android 14) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Mobile Safari/537.36"''',
'''        // MapTiler raster tiles are rendered to bitmaps for the low-overhead Tripper pipeline.
        // OpenStreetMap's standard raster endpoint is the no-key fallback.
        private const val MAPTILER_URL =
            "https://api.maptiler.com/maps/streets-v2/256/%d/%d/%d.png?key=%s"
        private const val OSM_URL =
            "https://tile.openstreetmap.org/%d/%d/%d.png"
        private const val USER_AGENT = "Daikichi/1.0.2 (Android; motorcycle navigation)"'''
)
tile_src = tile_src.replace('File(context.cacheDir, "tiles_gmaps")', 'File(context.cacheDir, "tiles_maptiler_osm")')
tile_src = tile_src.replace(
'''            val url = URL(URL_TEMPLATE.format(z, x, ((y % max) + max) % max))
            val conn = (net?.openConnection(url) ?: url.openConnection()) as HttpURLConnection''',
'''            val safeY = ((y % max) + max) % max
            val key = com.example.opendash.BuildConfig.MAPTILER_API_KEY
            val tileUrl = if (key.isNotBlank()) {
                MAPTILER_URL.format(z, x, safeY, java.net.URLEncoder.encode(key, "UTF-8"))
            } else {
                OSM_URL.format(z, x, safeY)
            }
            val url = URL(tileUrl)
            val conn = (net?.openConnection(url) ?: url.openConnection()) as HttpURLConnection'''
)
# Validate MapTiler responses and fall back to OSM on HTTP, network, or image decode errors.
tile_fetch_old = '''            val url = URL(tileUrl)
            val conn = (net?.openConnection(url) ?: url.openConnection()) as HttpURLConnection
            conn.setRequestProperty("User-Agent", USER_AGENT)
            conn.connectTimeout = 8_000
            conn.readTimeout = 8_000
            val bytes = conn.inputStream.use { it.readBytes() }
            conn.disconnect()
            diskFile(key).writeBytes(bytes)
            BitmapFactory.decodeByteArray(bytes, 0, bytes.size)'''
tile_fetch_new = '''            val apiKey = com.example.opendash.BuildConfig.MAPTILER_API_KEY.trim()
            val encodedKey = java.net.URLEncoder.encode(apiKey, "UTF-8")
            val urls = buildList {
                if (apiKey.isNotBlank()) add(MAPTILER_URL.format(z, x, safeY, encodedKey))
                // OpenStreetMap is the no-key fallback when MapTiler fails.
                add(OSM_URL.format(z, x, safeY))
            }
            var bitmap: Bitmap? = null
            var lastError: Exception? = null
            for (tileUrl in urls) {
                var conn: HttpURLConnection? = null
                try {
                    val url = URL(tileUrl)
                    conn = (net?.openConnection(url) ?: url.openConnection()) as HttpURLConnection
                    conn.setRequestProperty("User-Agent", USER_AGENT)
                    conn.setRequestProperty("Accept", "image/png,image/*;q=0.9,*/*;q=0.5")
                    conn.connectTimeout = 4_000
                    conn.readTimeout = 5_000
                    conn.instanceFollowRedirects = true
                    val status = conn.responseCode
                    if (status !in 200..299) throw java.io.IOException("Tile HTTP status " + status)
                    val bytes = conn.inputStream.use { it.readBytes() }
                    val decoded = BitmapFactory.decodeByteArray(bytes, 0, bytes.size)
                        ?: throw java.io.IOException("Invalid tile image")
                    diskFile(key).apply { parentFile?.mkdirs(); writeBytes(bytes) }
                    bitmap = decoded
                    break
                } catch (e: Exception) {
                    lastError = e
                } finally {
                    conn?.disconnect()
                }
            }
            if (bitmap == null) throw (lastError ?: java.io.IOException("No tile source available"))
            bitmap'''
if tile_fetch_old not in tile_src:
    tile_src = tile_src.replace('''            val url = URL(tileUrl)
            val conn = (net?.openConnection(url) ?: url.openConnection()) as HttpURLConnection
            conn.setRequestProperty("User-Agent", USER_AGENT)
            conn.connectTimeout = 8_000
            conn.readTimeout = 8_000
            val bytes = conn.inputStream.use { it.readBytes() }
            conn.disconnect()
            diskFile(key).writeBytes(bytes)
            BitmapFactory.decodeByteArray(bytes, 0, bytes.size)''', tile_fetch_new)
else:
    tile_src = tile_src.replace(tile_fetch_old, tile_fetch_new)
if "val urls = buildList" not in tile_src:
    raise SystemExit("MapTiler fallback patch failed to apply")
tile_src = tile_src.replace("private const val MIN_FETCH_GAP_MS = 60L", "private const val MIN_FETCH_GAP_MS = 250L")

if "URL_TEMPLATE" in tile_src or "mt1.google.com/vt" in tile_src:
    raise SystemExit("Tripper tile source replacement did not fully apply")
if "MAPTILER_URL" not in tile_src or "tiles_maptiler_osm" not in tile_src:
    raise SystemExit("MapTiler Tripper tile patch incomplete")
tile_file.write_text(tile_src)


# ── Independent GPS on the rider map (does not depend on Tripper Wi-Fi) ──
map_file = base/"ui/components/OpenDashMap.kt"
map_src = map_file.read_text()
if "daikichiLiveGpsLocation" not in map_src:
    map_src = map_src.replace(
        "import android.graphics.Path",
        "import android.graphics.Path\nimport android.Manifest\nimport android.content.pm.PackageManager\nimport android.location.LocationListener\nimport android.location.LocationManager\nimport androidx.core.content.ContextCompat"
    )
    map_src = map_src.replace(
        "    val context = LocalContext.current\n    remember { MapLibre.getInstance(context) }",
        """    val context = LocalContext.current
    val daikichiLiveGpsLocation = remember { mutableStateOf<Pair<Double, Double>?>(null) }
    DisposableEffect(context, hasLocationPermission) {
        val granted = ContextCompat.checkSelfPermission(context, Manifest.permission.ACCESS_FINE_LOCATION) == PackageManager.PERMISSION_GRANTED ||
            ContextCompat.checkSelfPermission(context, Manifest.permission.ACCESS_COARSE_LOCATION) == PackageManager.PERMISSION_GRANTED
        val manager = context.getSystemService(android.content.Context.LOCATION_SERVICE) as LocationManager
        val listener = object : LocationListener {
            override fun onLocationChanged(location: android.location.Location) {
                daikichiLiveGpsLocation.value = location.latitude to location.longitude
            }
        }
        if (granted) {
            runCatching {
                manager.getLastKnownLocation(LocationManager.GPS_PROVIDER)?.let {
                    daikichiLiveGpsLocation.value = it.latitude to it.longitude
                }
            }
            runCatching {
                if (manager.isProviderEnabled(LocationManager.GPS_PROVIDER))
                    manager.requestLocationUpdates(LocationManager.GPS_PROVIDER, 2000L, 3f, listener)
            }
            runCatching {
                if (manager.isProviderEnabled(LocationManager.NETWORK_PROVIDER))
                    manager.requestLocationUpdates(LocationManager.NETWORK_PROVIDER, 3000L, 10f, listener)
            }
        }
        onDispose { runCatching { manager.removeUpdates(listener) } }
    }
    val effectiveLat = riderLat ?: daikichiLiveGpsLocation.value?.first
    val effectiveLng = riderLng ?: daikichiLiveGpsLocation.value?.second
    remember { MapLibre.getInstance(context) }"""
    )
    map_src = map_src.replace(
        "LaunchedEffect(styleReady, routePoints.size, dest, riderLat, riderLng, riderBearing, navMode)",
        "LaunchedEffect(styleReady, routePoints.size, dest, effectiveLat, effectiveLng, riderBearing, navMode)"
    )
    map_src = map_src.replace(
        "if (navMode && riderLat != null && riderLng != null) {",
        "if (effectiveLat != null && effectiveLng != null) {"
    )
    map_src = map_src.replace(
        "LatLng(riderLat, riderLng)",
        "LatLng(effectiveLat, effectiveLng)"
    )
    map_src = map_src.replace(
        "LaunchedEffect(styleReady, riderLat, riderLng, riderBearing, navMode, fitRoute, routePoints.size)",
        "LaunchedEffect(styleReady, effectiveLat, effectiveLng, riderBearing, navMode, fitRoute, routePoints.size)"
    )
    map_src = map_src.replace(
        "riderLat != null && riderLng != null -> {",
        "effectiveLat != null && effectiveLng != null -> {"
    )
    map_src = map_src.replace(
        "val target = LatLng(riderLat, riderLng)",
        "val target = LatLng(effectiveLat, effectiveLng)"
    )
    map_file.write_text(map_src)

# Ask for GPS permission independently of Wi-Fi/Tripper connection.
dash_file = base/"ui/screens/DashScreen.kt"
dash_src = dash_file.read_text()
if "daikichiLocationPermissionLauncher" not in dash_src:
    anchor = """    val permissionLauncher = rememberLauncherForActivityResult(ActivityResultContracts.RequestMultiplePermissions()) { results ->
        if (essentialPermissions.all { results[it] == true }) vm.connect()
    }"""
    addition = anchor + """
    val daikichiLocationPermissionLauncher = rememberLauncherForActivityResult(
        ActivityResultContracts.RequestPermission()
    ) { /* GPS updates start independently of the dash connection. */ }
    LaunchedEffect(Unit) {
        val fineGranted = ContextCompat.checkSelfPermission(context, Manifest.permission.ACCESS_FINE_LOCATION) == PackageManager.PERMISSION_GRANTED
        val coarseGranted = ContextCompat.checkSelfPermission(context, Manifest.permission.ACCESS_COARSE_LOCATION) == PackageManager.PERMISSION_GRANTED
        if (!fineGranted && !coarseGranted) {
            daikichiLocationPermissionLauncher.launch(Manifest.permission.ACCESS_FINE_LOCATION)
        }
    }"""
    if anchor not in dash_src:
        raise SystemExit("DashScreen permission launcher anchor missing for independent GPS")
    dash_src = dash_src.replace(anchor, addition, 1)
    dash_src = dash_src.replace(
        "hasLocationPermission = hasEssentialPermissions(),",
        "hasLocationPermission = ContextCompat.checkSelfPermission(context, Manifest.permission.ACCESS_FINE_LOCATION) == PackageManager.PERMISSION_GRANTED || ContextCompat.checkSelfPermission(context, Manifest.permission.ACCESS_COARSE_LOCATION) == PackageManager.PERMISSION_GRANTED,"
    )
dash_file.write_text(dash_src)

# Coarse permission allows Android's approximate-location choice to work too.
manifest = base.parents[5]/"src/main/AndroidManifest.xml"
manifest_src = manifest.read_text()
if 'android.permission.ACCESS_COARSE_LOCATION' not in manifest_src:
    manifest_src = manifest_src.replace(
        '<uses-permission android:name="android.permission.ACCESS_FINE_LOCATION" />',
        '<uses-permission android:name="android.permission.ACCESS_FINE_LOCATION" />\n    <uses-permission android:name="android.permission.ACCESS_COARSE_LOCATION" />',
        1
    )
manifest.write_text(manifest_src)


# ── Music joystick: short press skips; sustained repeat adjusts phone media volume ──
vm_file = base/"viewmodel/DashViewModel.kt"
vm_src = vm_file.read_text()
if "daikichiMusicHoldCode" not in vm_src:
    field_anchor = "    private val callController = CallController(app)"
    fields = field_anchor + """
    // Tripper sends repeated 09 00 button events while a direction is held.
    private var daikichiMusicHoldCode: Int? = null
    private var daikichiMusicHoldStarted = 0L
    private var daikichiMusicLastEvent = 0L
    private var daikichiMusicLastVolumeStep = 0L
    private var daikichiMusicShortPressJob: Job? = null
"""
    if field_anchor not in vm_src: raise SystemExit("DashViewModel call controller field anchor missing")
    vm_src = vm_src.replace(field_anchor, fields, 1)

    helper_anchor = "    private fun refreshStage()"
    helper = """
    private fun handleDaikichiMusicDirection(code: Int, isRight: Boolean) {
        val now = android.os.SystemClock.elapsedRealtime()
        val previousCode = daikichiMusicHoldCode
        val isRepeat = previousCode == code && now - daikichiMusicLastEvent < 450L
        if (!isRepeat) {
            daikichiMusicShortPressJob?.cancel()
            daikichiMusicHoldCode = code
            daikichiMusicHoldStarted = now
            daikichiMusicLastEvent = now
            daikichiMusicLastVolumeStep = 0L
            daikichiMusicShortPressJob = viewModelScope.launch {
                delay(650L)
                if (daikichiMusicHoldCode == code &&
                    android.os.SystemClock.elapsedRealtime() - daikichiMusicLastEvent >= 450L
                ) {
                    if (isRight) mediaInfo.skipNext() else mediaInfo.skipPrevious()
                    _ui.update { it.copy(lastButton = if (isRight) "Next track" else "Previous track") }
                    daikichiMusicHoldCode = null
                }
            }
            return
        }

        daikichiMusicLastEvent = now
        if (now - daikichiMusicHoldStarted >= 650L && now - daikichiMusicLastVolumeStep >= 150L) {
            daikichiMusicShortPressJob?.cancel()
            val audio = getApplication<Application>().getSystemService(android.content.Context.AUDIO_SERVICE) as android.media.AudioManager
            val current = audio.getStreamVolume(android.media.AudioManager.STREAM_MUSIC)
            val maximum = audio.getStreamMaxVolume(android.media.AudioManager.STREAM_MUSIC)
            val next = (current + if (isRight) 1 else -1).coerceIn(0, maximum)
            if (next != current) audio.setStreamVolume(android.media.AudioManager.STREAM_MUSIC, next, 0)
            daikichiMusicLastVolumeStep = now
            _ui.update { it.copy(lastButton = if (isRight) "Volume up" else "Volume down") }
        }
    }

"""
    if helper_anchor not in vm_src: raise SystemExit("DashViewModel refreshStage anchor missing")
    vm_src = vm_src.replace(helper_anchor, helper + helper_anchor, 1)

    old_left = 'tripperMode == "MUSIC" && code == leftCode -> { mediaInfo.skipPrevious(); label = "Previous track" }'
    old_right = 'tripperMode == "MUSIC" && code == rightCode -> { mediaInfo.skipNext(); label = "Next track" }'
    new_left = 'tripperMode == "MUSIC" && code == leftCode -> { handleDaikichiMusicDirection(code, false); label = "Music left" }'
    new_right = 'tripperMode == "MUSIC" && code == rightCode -> { handleDaikichiMusicDirection(code, true); label = "Music right" }'
    if old_left not in vm_src or old_right not in vm_src:
        raise SystemExit("Music left/right joystick branches not found for volume-hold patch")
    vm_src = vm_src.replace(old_left, new_left, 1).replace(old_right, new_right, 1)
    vm_file.write_text(vm_src)


# ── Daikichi Smart FPS adaptive controller (4..12; +/-4 only) ──
enc_file = base/"dash/video/DashEncoder.kt"
enc_src = enc_file.read_text()
enc_src = enc_src.replace("const val FPS     = 4", "const val FPS     = 12", 1)
enc_file.write_text(enc_src)

vm_file = base/"viewmodel/DashViewModel.kt"
vm_src = vm_file.read_text()
if "private var daikichiSmartFps" not in vm_src:
    vm_src = vm_src.replace(
        "    @Volatile private var camMoving = false",
        """    @Volatile private var camMoving = false
    @Volatile private var daikichiSmartFps = 8
    private var daikichiFpsStableWindows = 0
    private var daikichiFpsWindowStarted = 0L
    private var daikichiFpsWindowFrames = 0
    private var daikichiFpsWindowWorkMs = 0L
    private var daikichiFpsLastAdjustment = 0L""",
        1
    )
    helper_anchor = "    private fun tick() {"
    helper = """
    // Conservative local pacing controller. It does not claim dash-side ACK feedback.
    // Only 4, 8 and 12 FPS are used; every adjustment is exactly four FPS.
    private fun updateDaikichiSmartFps(workMs: Long, loopMs: Long) {
        val now = android.os.SystemClock.elapsedRealtime()
        daikichiFpsWindowFrames++
        daikichiFpsWindowWorkMs += workMs
        if (daikichiFpsWindowStarted == 0L) daikichiFpsWindowStarted = now
        if (now - daikichiFpsWindowStarted < 5000L) return

        val samples = daikichiFpsWindowFrames.coerceAtLeast(1)
        val avgWork = daikichiFpsWindowWorkMs.toDouble() / samples
        val frameBudgetMs = 1000.0 / daikichiSmartFps.coerceIn(4, 12)
        val thermal = _ui.value.thermal.uppercase()
        val hot = thermal.contains("HOT") || thermal.contains("CRITICAL") ||
            thermal.contains("SEVERE") || thermal.contains("EMERGENCY")
        val pressured = avgWork >= frameBudgetMs * 0.80 || loopMs >= frameBudgetMs * 1.25

        if (hot || pressured) {
            daikichiSmartFps = (daikichiSmartFps - 4).coerceAtLeast(4)
            daikichiFpsStableWindows = 0
            daikichiFpsLastAdjustment = now
        } else if (avgWork < frameBudgetMs * 0.45 && loopMs < frameBudgetMs * 0.70) {
            daikichiFpsStableWindows++
            if (daikichiFpsStableWindows >= 3 &&
                daikichiSmartFps < 12 &&
                now - daikichiFpsLastAdjustment >= 15000L
            ) {
                daikichiSmartFps = (daikichiSmartFps + 4).coerceAtMost(12)
                daikichiFpsStableWindows = 0
                daikichiFpsLastAdjustment = now
            }
        } else {
            daikichiFpsStableWindows = 0
        }
        daikichiFpsWindowStarted = now
        daikichiFpsWindowFrames = 0
        daikichiFpsWindowWorkMs = 0L
    }

"""
    if helper_anchor not in vm_src: raise SystemExit("Smart FPS insertion point missing")
    vm_src = vm_src.replace(helper_anchor, helper + helper_anchor, 1)

    vm_src = vm_src.replace(
        """                try {
                    tick()
                    // Push the (possibly cached) frame to the encoder at a steady 4 fps.
                    val bmp = frameBitmap
                    val enc = encoder
                    if (bmp != null && enc != null) {
                        enc.renderFrame { canvas -> canvas.drawBitmap(bmp, 0f, 0f, null) }
                        enc.drain()
                    }""",
        """                val loopStarted = android.os.SystemClock.elapsedRealtime()
                try {
                    tick()
                    val bmp = frameBitmap
                    val enc = encoder
                    var workMs = 0L
                    if (bmp != null && enc != null) {
                        val workStarted = android.os.SystemClock.elapsedRealtime()
                        enc.renderFrame { canvas -> canvas.drawBitmap(bmp, 0f, 0f, null) }
                        enc.drain()
                        workMs = android.os.SystemClock.elapsedRealtime() - workStarted
                    }
                    updateDaikichiSmartFps(workMs, android.os.SystemClock.elapsedRealtime() - loopStarted)""",
        1
    )
    vm_src = vm_src.replace(
        "delay(1000L / (if (camMoving) FPS_MOVING else FPS_IDLE))",
        "delay(1000L / daikichiSmartFps.coerceIn(4, 12))",
        1
    )
    vm_file.write_text(vm_src)


# ── Expose Smart FPS as a persistent user setting ──
sf = base/"ui/screens/SettingsScreen.kt"
ss = sf.read_text()
# Ensure the state declaration exists even if another patch already inserted the row.
if "var smartFpsEnabled" not in ss:
    ctx_anchor = '''    val ctx = LocalContext.current'''
    ctx_addition = '''    val ctx = LocalContext.current
    var smartFpsEnabled by remember { mutableStateOf(true) }
    LaunchedEffect(Unit) {
        smartFpsEnabled = ctx.getSharedPreferences("guerrilla_dash", android.content.Context.MODE_PRIVATE)
            .getBoolean("smart_fps_enabled", true)
    }'''
    if ctx_anchor not in ss: raise SystemExit("Settings context anchor missing for Smart FPS state")
    ss = ss.replace(ctx_anchor, ctx_addition, 1)
if 'SettingRow(\n                OpenDashIcons.Zap,\n                "Smart FPS"' not in ss:
    anchor = '''    val ctx = LocalContext.current'''
    addition = '''    val ctx = LocalContext.current
    var smartFpsEnabled by remember { mutableStateOf(true) }
    LaunchedEffect(Unit) {
        smartFpsEnabled = ctx.getSharedPreferences("guerrilla_dash", android.content.Context.MODE_PRIVATE)
            .getBoolean("smart_fps_enabled", true)
    }'''
    if anchor not in ss: raise SystemExit("Settings context anchor missing for Smart FPS toggle")
    ss = ss.replace(anchor, addition, 1)

    anchor = '''            SettingRow(OpenDashIcons.Zap, "Stream mode",'''
    idx = ss.find(anchor)
    if idx < 0: raise SystemExit("Stream mode row missing; cannot place Smart FPS option")
    row = '''            SettingRow(
                OpenDashIcons.Zap,
                "Smart FPS",
                "Automatically adjusts 4–24 FPS to balance smoothness, phone load and heat",
                control = {
                    SettingsToggle(smartFpsEnabled) {
                        smartFpsEnabled = it
                        ctx.getSharedPreferences("guerrilla_dash", android.content.Context.MODE_PRIVATE)
                            .edit().putBoolean("smart_fps_enabled", it).apply()
                    }
                },
            )
            SettingsDivider(Modifier.padding(horizontal = 6.dp))
'''
    ss = ss[:idx] + row + ss[idx:]
    sf.write_text(ss)

# The toggle now controls the adaptive controller; OFF selects the normal 4 FPS profile.
vm_file = base/"viewmodel/DashViewModel.kt"
vm_src = vm_file.read_text()
if "smart_fps_enabled" not in vm_src:
    anchor = '''    private fun updateDaikichiSmartFps(workMs: Long, loopMs: Long) {
        val now = android.os.SystemClock.elapsedRealtime()'''
    replacement = '''    private fun updateDaikichiSmartFps(workMs: Long, loopMs: Long) {
        val prefs = getApplication<Application>().getSharedPreferences("guerrilla_dash", Application.MODE_PRIVATE)
        if (!prefs.getBoolean("smart_fps_enabled", true)) {
            daikichiSmartFps = 4
            daikichiFpsStableWindows = 0
            return
        }
        val now = android.os.SystemClock.elapsedRealtime()'''
    if anchor not in vm_src: raise SystemExit("Smart FPS controller anchor missing for toggle wiring")
    vm_src = vm_src.replace(anchor, replacement, 1)
    vm_file.write_text(vm_src)


# ── Final Smart FPS declaration deduplication ──
import re
settings_file = base/"ui/screens/SettingsScreen.kt"
settings_src = settings_file.read_text()
state_block = re.compile(
    r'    var smartFpsEnabled by remember \{ mutableStateOf\(true\) \}\n'
    r'    LaunchedEffect\(Unit\) \{\n'
    r'        smartFpsEnabled = ctx\.getSharedPreferences\("guerrilla_dash", android\.content\.Context\.MODE_PRIVATE\)\n'
    r'            \.getBoolean\("smart_fps_enabled", true\)\n'
    r'    \}\n'
)
matches = list(state_block.finditer(settings_src))
if len(matches) > 1:
    first = True
    def keep_first(_):
        nonlocal_dummy = None
        global_dummy = None
        return ""
    chunks = state_block.split(settings_src)
    settings_src = chunks[0] + state_block.search(settings_src).group(0) + "".join(chunks[1:])
    # Remove any remaining exact duplicates.
    first_block = state_block.search(settings_src).group(0)
    tail = settings_src.replace(first_block, "", 1)
    settings_src = settings_src.replace(first_block, "", 1)
    settings_src = settings_src.replace(first_block, "", 0) if False else settings_src
    settings_src = state_block.sub("", settings_src)
    settings_src = settings_src.replace("    val ctx = LocalContext.current\n", "    val ctx = LocalContext.current\n" + first_block, 1)
settings_file.write_text(settings_src)


# ── Tripper projection startup repair: preserve MediaCodec SPS/PPS + Canvas fallback ──
# Android AVC encoders commonly expose SPS/PPS in INFO_OUTPUT_FORMAT_CHANGED
# (csd-0/csd-1), not as standalone CODEC_CONFIG output buffers. Without them the
# Tripper receives IDR slices it cannot initialise and drops back to its launcher.
enc_file = base/"dash/video/DashEncoder.kt"
enc_src = enc_file.read_text()
old_format = """                idx == MediaCodec.INFO_TRY_AGAIN_LATER -> break
                idx == MediaCodec.INFO_OUTPUT_FORMAT_CHANGED -> Unit // SPS/PPS come as CODEC_CONFIG buffer
                idx >= 0 -> {"""
new_format = """                idx == MediaCodec.INFO_TRY_AGAIN_LATER -> break
                idx == MediaCodec.INFO_OUTPUT_FORMAT_CHANGED -> {
                    // Do not assume SPS/PPS arrive as separate CODEC_CONFIG buffers.
                    // Android commonly places them in the output format's csd-0/csd-1.
                    emitCodecSpecificData(codec.outputFormat)
                }
                idx >= 0 -> {"""
if old_format in enc_src:
    enc_src = enc_src.replace(old_format, new_format, 1)

if "private fun emitCodecSpecificData(format: MediaFormat)" not in enc_src:
    anchor = "    /** Draw one frame into the encoder via hardware canvas. */"
    helper = """    private fun emitCodecSpecificData(format: MediaFormat) {
        val startCode = byteArrayOf(0, 0, 0, 1)
        for (key in listOf("csd-0", "csd-1")) {
            val source = runCatching { format.getByteBuffer(key)?.duplicate() }.getOrNull() ?: continue
            if (!source.hasRemaining()) continue
            val data = ByteArray(source.remaining()).also { source.get(it) }
            val hasAnnexB = data.size >= 4 &&
                ((data[0] == 0.toByte() && data[1] == 0.toByte() && data[2] == 0.toByte() && data[3] == 1.toByte()) ||
                 (data[0] == 0.toByte() && data[1] == 0.toByte() && data[2] == 1.toByte()))
            val normalized = if (hasAnnexB) data else startCode + data
            DebugLog.i(TAG) { "MediaCodec $key received (${data.size}B); forwarding codec config to RTP NAL pipeline" }
            onEncodedData(normalized, false)
        }
    }

"""
    if anchor not in enc_src: raise SystemExit("DashEncoder renderFrame anchor missing for CSD fix")
    enc_src = enc_src.replace(anchor, helper + anchor, 1)

# Hardware input-surface canvas is not supported by every vendor codec. The old
# implementation swallowed that exception and silently sent zero video frames.
old_render = """        val canvas = try {
            surface.lockHardwareCanvas()
        } catch (e: Exception) {
            return
        }
        try {
            draw(canvas)
        } finally {
            surface.unlockCanvasAndPost(canvas)
        }"""
new_render = """        val canvas = try {
            surface.lockHardwareCanvas()
        } catch (hardwareError: Exception) {
            DebugLog.w(TAG) { "Hardware canvas unavailable (${hardwareError.message}); retrying with Surface canvas" }
            try {
                surface.lockCanvas(null)
            } catch (softwareError: Exception) {
                DebugLog.e(TAG, { "Unable to lock encoder input surface" }, softwareError)
                return
            }
        }
        try {
            draw(canvas)
        } finally {
            surface.unlockCanvasAndPost(canvas)
        }"""
if old_render in enc_src:
    enc_src = enc_src.replace(old_render, new_render, 1)

# Select only an AVC hardware encoder that actually supports the requested format.
old_select = """                if (info.isHardwareAccelerated && !info.isSoftwareOnly) {
                    return info.name
                }"""
new_select = """                if (info.isHardwareAccelerated && !info.isSoftwareOnly) {
                    val supported = runCatching {
                        info.getCapabilitiesForType(MIME).isFormatSupported(format)
                    }.getOrDefault(false)
                    if (supported) return info.name
                }"""
if old_select in enc_src:
    enc_src = enc_src.replace(old_select, new_select, 1)

enc_file.write_text(enc_src)


# Harden Google Maps short-link resolution, including maps.app.goo.gl tracking query parameters.
location_parser = base/"util/LocationParser.kt"
if location_parser.exists():
    lp = location_parser.read_text()
    old_resolve = '''        val (finalUrl, body) = fetchFollowing(url)
        var coords = extractCoords(finalUrl)
        val name = extractPlaceName(finalUrl)
        if (coords == null) coords = scanBody(body)
        safeLog { "resolve() -> hasCoords=${coords != null} hasName=${!name.isNullOrBlank()} finalHost=${hostOf(finalUrl) ?: "unknown"}" }
        coords to name'''
    new_resolve = '''        var (finalUrl, body) = fetchFollowing(url)
        var coords = extractCoords(finalUrl) ?: scanBody(body)
        if (coords == null) {
            val fallback = fetchFollowingAutomatically(url)
            if (fallback.first.isNotBlank()) finalUrl = fallback.first
            if (fallback.second.isNotBlank()) body = fallback.second
            coords = extractCoords(finalUrl) ?: scanBody(body)
        }
        val name = extractPlaceName(finalUrl) ?: extractPlaceName(body)
        safeLog { "Google Maps link resolution completed; coordinates=${coords != null}" }
        coords to name'''
    if old_resolve in lp:
        lp = lp.replace(old_resolve, new_resolve, 1)
    if "private fun fetchFollowingAutomatically(" not in lp:
        anchor = "    private fun isAllowedShareUri(value: String): Boolean ="
        helper = '''    /** Second-pass redirect resolver for Google Maps short URLs. */
    private fun fetchFollowingAutomatically(start: String): Pair<String, String> {
        if (!isAllowedNetworkUrl(start)) return "" to ""
        var connection: HttpURLConnection? = null
        return try {
            connection = (URL(start).openConnection() as HttpURLConnection).apply {
                instanceFollowRedirects = true
                requestMethod = "GET"
                setRequestProperty("User-Agent", UA)
                setRequestProperty("Accept", "text/html,application/xhtml+xml,application/json")
                setRequestProperty("Accept-Language", "en-US,en;q=0.9")
                connectTimeout = 12000
                readTimeout = 12000
            }
            val code = connection.responseCode
            val finalUrl = connection.url.toString()
            if (!isAllowedNetworkUrl(finalUrl)) return "" to ""
            val stream = if (code in 200..399) connection.inputStream else connection.errorStream
            val body = stream?.use { it.readLimitedBytes(MAX_BODY_BYTES).toString(Charsets.UTF_8) } ?: ""
            finalUrl to body
        } catch (e: Exception) {
            safeWarn("automatic redirect resolver failed: " + e.javaClass.simpleName)
            "" to ""
        } finally {
            connection?.disconnect()
        }
    }

'''
        if anchor in lp:
            lp = lp.replace(anchor, helper + anchor, 1)
        else:
            raise SystemExit("LocationParser insertion anchor missing")
    location_parser.write_text(lp)


# ── Top-centre phone status strip on the Tripper idle wallpaper ───────────────
# Return to the #125 joystick baseline; add only date, time and phone battery.
vm_file = base/"viewmodel/DashViewModel.kt"
vm_src = vm_file.read_text()
if "drawDaikichiTopStatus(canvas)" not in vm_src:
    vm_src = vm_src.replace(
        "drawDaikichiIdleLockscreen(canvas, loc?.latitude, loc?.longitude)",
        "drawDaikichiIdleLockscreen(canvas, loc?.latitude, loc?.longitude)\n                drawDaikichiTopStatus(canvas)",
        1,
    )
    anchor = "    private val callOverlayBackground by lazy {"
    status = """    private fun drawDaikichiTopStatus(canvas: Canvas) {
        val context = getApplication<Application>()
        val batteryIntent = context.registerReceiver(
            null,
            android.content.IntentFilter(android.content.Intent.ACTION_BATTERY_CHANGED),
        )
        val level = batteryIntent?.getIntExtra(android.os.BatteryManager.EXTRA_LEVEL, -1) ?: -1
        val scale = batteryIntent?.getIntExtra(android.os.BatteryManager.EXTRA_SCALE, 100) ?: 100
        val percent = if (level >= 0 && scale > 0) (level * 100 / scale).coerceIn(0, 100) else -1
        val now = java.util.Date()
        val date = java.text.SimpleDateFormat("EEE  d MMM", java.util.Locale.getDefault()).format(now)
        val time = java.text.SimpleDateFormat("h:mm", java.util.Locale.getDefault()).format(now)
        val w = canvas.width.toFloat()
        val center = w / 2f
        val label = "$date  ·  $time"
        val textPaint = android.graphics.Paint(android.graphics.Paint.ANTI_ALIAS_FLAG).apply {
            color = android.graphics.Color.WHITE
            textSize = 13f
            textAlign = android.graphics.Paint.Align.CENTER
            typeface = android.graphics.Typeface.create("sans-serif-medium", android.graphics.Typeface.NORMAL)
            setShadowLayer(3f, 0f, 1f, android.graphics.Color.BLACK)
        }
        val batteryPaint = android.graphics.Paint(android.graphics.Paint.ANTI_ALIAS_FLAG).apply {
            color = if (percent in 0..15) 0xFFFF7777.toInt() else 0xFFE5BD70.toInt()
            style = android.graphics.Paint.Style.STROKE
            strokeWidth = 1.7f
        }
        val fillPaint = android.graphics.Paint(android.graphics.Paint.ANTI_ALIAS_FLAG).apply {
            color = batteryPaint.color
            style = android.graphics.Paint.Style.FILL
        }
        val value = if (percent >= 0) "$percent%" else "--%"
        val groupWidth = textPaint.measureText(label) + 48f
        val left = center - groupWidth / 2f
        val panel = android.graphics.Paint(android.graphics.Paint.ANTI_ALIAS_FLAG).apply {
            color = 0x88060B12.toInt()
        }
        canvas.drawRoundRect(left - 10f, 8f, center + groupWidth / 2f + 10f, 34f, 10f, 10f, panel)
        canvas.drawText(label, left + textPaint.measureText(label) / 2f, 25f, textPaint)
        val bx = left + textPaint.measureText(label) + 10f
        val by = 14f
        canvas.drawRoundRect(bx, by, bx + 20f, by + 11f, 2f, 2f, batteryPaint)
        canvas.drawRect(bx + 20f, by + 3.5f, bx + 22.5f, by + 7.5f, fillPaint)
        if (percent >= 0) {
            val innerWidth = 16f * percent / 100f
            canvas.drawRect(bx + 2f, by + 2f, bx + 2f + innerWidth, by + 9f, fillPaint)
        }
        textPaint.textAlign = android.graphics.Paint.Align.LEFT
        textPaint.textSize = 11f
        canvas.drawText(value, bx + 27f, 24f, textPaint)
    }

"""
    if anchor not in vm_src:
        raise SystemExit("Unable to locate renderer insertion point for top status strip")
    vm_src = vm_src.replace(anchor, status + anchor, 1)
    vm_file.write_text(vm_src)

# Refresh the idle frame once per second so the clock remains live while stationary.
vm_file = base/"viewmodel/DashViewModel.kt"
vm_src = vm_file.read_text()
needle = "                append(wallpaperFrameRevision)\n"
if needle in vm_src and "append(android.os.SystemClock.elapsedRealtime() / 1000L)" not in vm_src:
    vm_src = vm_src.replace(needle, needle + "                append(android.os.SystemClock.elapsedRealtime() / 1000L)\n", 1)
    vm_file.write_text(vm_src)


# ── Detect Tripper power-off / Wi-Fi disappearance and stop the stale stream ──
# Android's NetworkCallback.onLost is the reliable signal that the requested dash
# hotspot has vanished. Do not loop forever requesting a hotspot after the bike is
# switched off; publish a clear terminal state and let DashViewModel tear down UDP.
wifi_file = base/"dash/DashWifiManager.kt"
wifi_src = wifi_file.read_text()
old_lost = """            override fun onLost(network: Network) {
                DebugLog.w(TAG) { "WiFi link lost — reconnecting in ${RECONNECT_DELAY}ms" }
                this@DashWifiManager.network = null
                _state.value = WifiState(
                    status = WifiConnStatus.REQUESTING,
                    ssid   = pendingSsid,
                    error  = "Link lost — reconnecting…",
                )
                if (wantConnected) scheduleReconnect()
            }"""
new_lost = """            override fun onLost(network: Network) {
                DebugLog.w(TAG) { "Dash WiFi disappeared — stopping session (bike may be powered off)" }
                this@DashWifiManager.network = null
                // A vanished Tripper hotspot is treated as a disconnected ride, not as
                // a request to keep waking/re-requesting Wi-Fi after the bike is off.
                wantConnected = false
                reconnectJob?.cancel()
                _state.value = WifiState(
                    status = WifiConnStatus.ERROR,
                    ssid   = pendingSsid,
                    error  = "Tripper disconnected — bike Wi-Fi is no longer available. The bike may have been switched off.",
                )
            }"""
if old_lost not in wifi_src:
    raise SystemExit("DashWifiManager onLost block changed; refusing unsafe patch")
wifi_file.write_text(wifi_src.replace(old_lost, new_lost, 1))

vm_file = base/"viewmodel/DashViewModel.kt"
vm_src = vm_file.read_text()
old_error = """                    WifiConnStatus.ERROR -> { _ui.value = _ui.value.copy(errorMessage = ws.error); refreshStage() }"""
new_error = """                    WifiConnStatus.ERROR -> {
                        // The dash hotspot vanished (commonly because the bike was switched off).
                        // Stop streaming/recording immediately and expose the reason on the UI.
                        userWantsConnection = false
                        stopRecording()
                        teardown()
                        session.disconnect()
                        location.stop()
                        DashKeepAliveService.stop(getApplication())
                        _ui.value = _ui.value.copy(
                            stage = ConnStage.OFFLINE,
                            errorMessage = ws.error ?: "Tripper disconnected",
                        )
                        refreshStage()
                    }"""
if old_error not in vm_src:
    raise SystemExit("DashViewModel Wi-Fi ERROR collector changed; refusing patch")
vm_file.write_text(vm_src.replace(old_error, new_error, 1))


# ── Daikichi 1.0.2: readable Calls screen ──
# Keep the Calls heading at the top, remove the oversized telephone artwork,
# and render call-type arrows separately from larger, readable contact names.
vm_file = base/"viewmodel/DashViewModel.kt"
vm_src = vm_file.read_text()
calls_renderer = r'''    private fun drawDaikichiCallsScreen(canvas: Canvas, caller: String?) {
        val w = canvas.width.toFloat()
        val h = canvas.height.toFloat()
        canvas.drawColor(0xFF080D16.toInt())
        val panel = android.graphics.Paint(android.graphics.Paint.ANTI_ALIAS_FLAG).apply {
            color = 0xFF172333.toInt()
        }
        canvas.drawRoundRect(12f, 10f, w-12f, h-10f, 16f, 16f, panel)

        // Header first; no large phone logo competing with the call information.
        launcherTextPaint.textAlign = android.graphics.Paint.Align.CENTER
        launcherTextPaint.color = android.graphics.Color.WHITE
        launcherTextPaint.textSize = 23f
        launcherTextPaint.isFakeBoldText = true
        canvas.drawText("CALLS", w/2f, h*0.13f, launcherTextPaint)
        launcherTextPaint.isFakeBoldText = false

        launcherTextPaint.textSize = 19f
        canvas.drawText(caller?.takeIf { it.isNotBlank() }?.take(28) ?: "No active call",
            w/2f, h*0.245f, launcherTextPaint)

        launcherMutedPaint.textAlign = android.graphics.Paint.Align.LEFT
        launcherMutedPaint.textSize = 10f
        canvas.drawText("RECENT CALLS", 25f, h*0.355f, launcherMutedPaint)

        val history = daikichiRecentCallHistory()
        val rowTop = h*0.405f
        val rowHeight = (h*0.115f).coerceAtLeast(28f)
        val maxTextWidth = w-104f
        fun fitText(value: String, paint: android.graphics.Paint, maxWidth: Float): String {
            if (paint.measureText(value) <= maxWidth) return value
            var s = value
            while (s.isNotEmpty() && paint.measureText(s + "…") > maxWidth) s = s.dropLast(1)
            return s + "…"
        }
        history.take(4).forEachIndexed { index, line ->
            val parts = line.split("  ·  ")
            val kind = parts.getOrNull(0).orEmpty()
            val contact = parts.getOrNull(1)?.takeIf { it.isNotBlank() } ?: line
            val time = parts.getOrNull(2).orEmpty()
            val top = rowTop + index*rowHeight
            val selected = index == daikichiSelectedCallIndex
            if (selected) {
                val highlight = android.graphics.Paint(android.graphics.Paint.ANTI_ALIAS_FLAG).apply {
                    color = 0xFF245A83.toInt()
                }
                canvas.drawRoundRect(18f, top-17f, w-18f, top+rowHeight-3f, 7f, 7f, highlight)
            }
            val arrow = when (kind) {
                "Incoming" -> "↙"
                "Outgoing" -> "↗"
                "Rejected", "Missed", "Blocked" -> "↘"
                else -> "•"
            }
            launcherTextPaint.textAlign = android.graphics.Paint.Align.CENTER
            launcherTextPaint.textSize = 22f
            launcherTextPaint.color = when (kind) {
                "Incoming" -> 0xFF55D69E.toInt()
                "Outgoing" -> 0xFF62C5FF.toInt()
                else -> 0xFFFF7777.toInt()
            }
            canvas.drawText(arrow, 39f, top+2f, launcherTextPaint)

            launcherTextPaint.textAlign = android.graphics.Paint.Align.LEFT
            launcherTextPaint.color = android.graphics.Color.WHITE
            launcherTextPaint.textSize = 15f
            launcherTextPaint.isFakeBoldText = true
            canvas.drawText(fitText(contact, launcherTextPaint, maxTextWidth), 62f, top-2f, launcherTextPaint)
            launcherTextPaint.isFakeBoldText = false
            launcherMutedPaint.textAlign = android.graphics.Paint.Align.LEFT
            launcherMutedPaint.textSize = 10f
            canvas.drawText(fitText(time, launcherMutedPaint, maxTextWidth), 62f, top+13f, launcherMutedPaint)
        }
        launcherMutedPaint.textAlign = android.graphics.Paint.Align.CENTER
        launcherMutedPaint.textSize = 9f
        canvas.drawText("LEFT / RIGHT · SELECT     CENTRE · CALL", w/2f, h-31f, launcherMutedPaint)
        canvas.drawText("UP · BACK TO LAUNCHER", w/2f, h-17f, launcherMutedPaint)
        launcherTextPaint.textAlign = android.graphics.Paint.Align.LEFT
        launcherTextPaint.color = android.graphics.Color.WHITE
    }
'''
start = vm_src.find("    private fun drawDaikichiCallsScreen(canvas: Canvas, caller: String?) {")
end = vm_src.find("    private fun drawDaikichiConfirmation(", start)
if start < 0 or end < 0:
    raise SystemExit("Could not locate Calls renderer boundaries for 1.0.2 UI update")
vm_src = vm_src[:start] + calls_renderer + "\n" + vm_src[end:]
vm_file.write_text(vm_src)


# ── Daikichi 1.0.3: continuous three-row call list and exit-nav joystick fix ──
vm_file = base/"viewmodel/DashViewModel.kt"
vm_src = vm_file.read_text()

# Preserve the dash's live button session after Exit Navigation. Return to free-roam
# map mode instead of locking the launcher, so joystick events remain actionable.
vm_src = vm_src.replace(
    'if (action == "EXIT") { exitNavigation(); tripperMode = "LOCK"; showMusicScreen = false }',
    'if (action == "EXIT") { exitNavigation(); tripperMode = "MAP"; showMusicScreen = false }'
)

# Retain a useful rolling call-log window, rather than truncating the data to four.
vm_src = vm_src.replace('while (it.moveToNext() && rows.size < 4)', 'while (it.moveToNext() && rows.size < 50)')

# Replace the renderer with three visible rows. Left/right scroll through the full
# call history (clamped at the ends); each entry displays both contact and number.
calls_renderer = r'''    private fun drawDaikichiCallsScreen(canvas: Canvas, caller: String?) {
        val w = canvas.width.toFloat()
        val h = canvas.height.toFloat()
        canvas.drawColor(0xFF080D16.toInt())
        val panel = android.graphics.Paint(android.graphics.Paint.ANTI_ALIAS_FLAG).apply { color = 0xFF172333.toInt() }
        canvas.drawRoundRect(12f, 10f, w-12f, h-10f, 16f, 16f, panel)

        val history = daikichiRecentCallHistory()
        val numbers = daikichiRecentCallNumbers
        val activeNavigation = route != null
        val left = if (activeNavigation) w*0.49f else 22f
        val right = w-20f
        val contentWidth = right-left
        launcherTextPaint.textAlign = android.graphics.Paint.Align.CENTER
        launcherTextPaint.color = android.graphics.Color.WHITE
        launcherTextPaint.textSize = if (activeNavigation) 18f else 23f
        launcherTextPaint.isFakeBoldText = true
        canvas.drawText("CALLS", if (activeNavigation) (left+right)/2f else w/2f, h*0.13f, launcherTextPaint)
        launcherTextPaint.isFakeBoldText = false

        val visibleCount = 3
        val maxStart = (history.size-visibleCount).coerceAtLeast(0)
        val startIndex = daikichiSelectedCallIndex.coerceIn(0, maxStart)
        daikichiSelectedCallIndex = startIndex
        val rowTop = h*0.34f
        val rowHeight = h*0.19f
        val textLeft = left+34f
        val textWidth = contentWidth-48f

        fun fit(value: String, paint: android.graphics.Paint, width: Float): String {
            var result = value
            while (result.isNotEmpty() && paint.measureText(result) > width) result = result.dropLast(1)
            return if (result == value) result else result.trimEnd() + "…"
        }

        repeat(visibleCount) { slot ->
            val index = startIndex+slot
            if (index >= history.size) return@repeat
            val parts = history[index].split("  ·  ")
            val kind = parts.getOrNull(0).orEmpty()
            val contact = parts.getOrNull(1)?.takeIf { it.isNotBlank() } ?: "Unknown"
            val time = parts.getOrNull(2).orEmpty()
            val number = numbers.getOrNull(index)?.takeIf { it.isNotBlank() } ?: "Number unavailable"
            val y = rowTop+slot*rowHeight
            if (slot == 0) {
                val hi = android.graphics.Paint(android.graphics.Paint.ANTI_ALIAS_FLAG).apply { color = 0xFF245A83.toInt() }
                canvas.drawRoundRect(left+4f, y-20f, right, y+rowHeight-8f, 7f, 7f, hi)
            }
            val arrow = when (kind) {
                "Incoming" -> "↙"
                "Outgoing" -> "↗"
                "Rejected", "Missed", "Blocked" -> "↘"
                else -> "•"
            }
            launcherTextPaint.textAlign = android.graphics.Paint.Align.CENTER
            launcherTextPaint.textSize = 22f
            launcherTextPaint.color = when (kind) {
                "Incoming" -> 0xFF55D69E.toInt()
                "Outgoing" -> 0xFF62C5FF.toInt()
                else -> 0xFFFF7777.toInt()
            }
            canvas.drawText(arrow, left+18f, y+5f, launcherTextPaint)
            launcherTextPaint.textAlign = android.graphics.Paint.Align.LEFT
            launcherTextPaint.color = android.graphics.Color.WHITE
            launcherTextPaint.textSize = if (activeNavigation) 13f else 15f
            launcherTextPaint.isFakeBoldText = true
            canvas.drawText(fit(contact, launcherTextPaint, textWidth), textLeft, y-2f, launcherTextPaint)
            launcherTextPaint.isFakeBoldText = false
            launcherMutedPaint.textAlign = android.graphics.Paint.Align.LEFT
            launcherMutedPaint.textSize = if (activeNavigation) 9f else 11f
            canvas.drawText(fit(number, launcherMutedPaint, textWidth), textLeft, y+15f, launcherMutedPaint)
            launcherMutedPaint.textSize = 8f
            canvas.drawText(fit(time, launcherMutedPaint, textWidth), textLeft, y+29f, launcherMutedPaint)
        }

        launcherMutedPaint.textAlign = android.graphics.Paint.Align.CENTER
        launcherMutedPaint.textSize = 9f
        canvas.drawText(
            if (history.isEmpty()) "NO RECENT CALLS" else "${startIndex+1}-${(startIndex+visibleCount).coerceAtMost(history.size)} OF ${history.size}",
            (left+right)/2f, h-48f, launcherMutedPaint
        )
        canvas.drawText("LEFT / RIGHT · SCROLL     CENTRE · CALL", (left+right)/2f, h-31f, launcherMutedPaint)
        canvas.drawText("UP · BACK", (left+right)/2f, h-17f, launcherMutedPaint)
        launcherTextPaint.textAlign = android.graphics.Paint.Align.LEFT
        launcherTextPaint.color = android.graphics.Color.WHITE
    }
'''
start = vm_src.find("    private fun drawDaikichiCallsScreen(canvas: Canvas, caller: String?) {")
end = vm_src.find("    private fun drawDaikichiConfirmation(", start)
if start < 0 or end < 0:
    raise SystemExit("Calls renderer boundaries missing for 1.0.3")
vm_src = vm_src[:start] + calls_renderer + "\n" + vm_src[end:]

# Continuous scrolling, not modulo-four cycling.
vm_src = vm_src.replace(
    'daikichiSelectedCallIndex = (daikichiSelectedCallIndex + 3) % 4',
    'daikichiSelectedCallIndex = (daikichiSelectedCallIndex - 1).coerceAtLeast(0)'
)
vm_src = vm_src.replace(
    'daikichiSelectedCallIndex = (daikichiSelectedCallIndex + 1) % 4',
    'daikichiSelectedCallIndex = (daikichiSelectedCallIndex + 1).coerceAtMost((daikichiCallHistoryCache.size - 3).coerceAtLeast(0))'
)
vm_file.write_text(vm_src)


# ── Daikichi 1.0.3 reliability: tolerate temporary background Wi-Fi loss ──
# Android may revoke/recreate a WifiNetworkSpecifier request while the screen
# locks or another app is foregrounded. Treat onLost as transient and reconnect;
# only stop after bounded onUnavailable retries (e.g. bike hotspot truly gone).
wifi_file = base/"dash/DashWifiManager.kt"
wifi_src = wifi_file.read_text()
wifi_src = wifi_src.replace(
    "    private var resolvedSsid: String? = null",
    "    private var resolvedSsid: String? = null\n    private var unavailableRetries = 0",
    1
)
wifi_src = wifi_src.replace(
    "                reconnectJob?.cancel()\n                // SSID is read in onCapabilitiesChanged",
    "                reconnectJob?.cancel()\n                unavailableRetries = 0\n                // SSID is read in onCapabilitiesChanged",
    1
)
old_unavailable = """            override fun onUnavailable() {
                DebugLog.w(TAG) { "WiFi unavailable — SSID not found or user declined" }
                this@DashWifiManager.network = null
                _state.value = WifiState(
                    status = WifiConnStatus.ERROR,
                    ssid   = pendingSsid,
                    error  = "Could not connect to '$pendingSsid' — network not found or wrong password",
                )
                // Don't auto-retry onUnavailable; user must try again
                wantConnected = false
            }"""
new_unavailable = """            override fun onUnavailable() {
                this@DashWifiManager.network = null
                if (wantConnected && unavailableRetries < 5) {
                    unavailableRetries++
                    DebugLog.w(TAG) { "WiFi temporarily unavailable; retry $unavailableRetries/5" }
                    _state.value = WifiState(
                        status = WifiConnStatus.REQUESTING,
                        ssid = pendingSsid,
                        error = "Temporarily waiting for Tripper Wi-Fi…",
                    )
                    scheduleReconnect()
                } else {
                    DebugLog.w(TAG) { "WiFi unavailable — retries exhausted or user disconnected" }
                    _state.value = WifiState(
                        status = WifiConnStatus.ERROR,
                        ssid = pendingSsid,
                        error = "Tripper Wi-Fi unavailable after retries — check that the bike is on",
                    )
                    wantConnected = false
                }
            }"""
if old_unavailable in wifi_src:
    wifi_src = wifi_src.replace(old_unavailable, new_unavailable, 1)
old_lost = """            override fun onLost(network: Network) {
                DebugLog.w(TAG) { "Dash WiFi disappeared — stopping session (bike may be powered off)" }
                this@DashWifiManager.network = null
                // A vanished Tripper hotspot is treated as a disconnected ride, not as
                // a request to keep waking/re-requesting Wi-Fi after the bike is off.
                wantConnected = false
                reconnectJob?.cancel()
                _state.value = WifiState(
                    status = WifiConnStatus.ERROR,
                    ssid   = pendingSsid,
                    error  = "Tripper disconnected — bike Wi-Fi is no longer available. The bike may have been switched off.",
                )
            }"""
new_lost = """            override fun onLost(network: Network) {
                DebugLog.w(TAG) { "Tripper Wi-Fi lost — retaining session intent and reconnecting" }
                this@DashWifiManager.network = null
                _state.value = WifiState(
                    status = WifiConnStatus.REQUESTING,
                    ssid = pendingSsid,
                    error = "Tripper link interrupted — reconnecting…",
                )
                if (wantConnected) scheduleReconnect()
            }"""
if old_lost in wifi_src:
    wifi_src = wifi_src.replace(old_lost, new_lost, 1)
wifi_file.write_text(wifi_src)

vm_file = base/"viewmodel/DashViewModel.kt"
vm_src = vm_file.read_text()
old_error = """                    WifiConnStatus.ERROR -> {
                        // The dash hotspot vanished (commonly because the bike was switched off).
                        // Stop streaming/recording immediately and expose the reason on the UI.
                        userWantsConnection = false
                        stopRecording()
                        teardown()
                        session.disconnect()
                        location.stop()
                        DashKeepAliveService.stop(getApplication())
                        _ui.value = _ui.value.copy(
                            stage = ConnStage.OFFLINE,
                            errorMessage = ws.error ?: "Tripper disconnected",
                        )
                        refreshStage()
                    }"""
new_error = """                    WifiConnStatus.ERROR -> {
                        // A terminal ERROR is reached only after bounded reconnect attempts.
                        _ui.value = _ui.value.copy(errorMessage = ws.error ?: "Tripper Wi-Fi unavailable")
                        refreshStage()
                    }"""
if old_error in vm_src:
    vm_src = vm_src.replace(old_error, new_error, 1)
vm_file.write_text(vm_src)


# Daikichi 1.0.4: rolling 24-hour diagnostic export.
diag = base/"diagnostics/DaikichiDiagnostics.kt"
diag.parent.mkdir(parents=True, exist_ok=True)
diag.write_text(r'''package com.example.opendash.diagnostics
import android.app.ActivityManager
import android.content.Context
import android.content.Intent
import android.net.Uri
import android.os.Build
import android.os.Debug
import androidx.core.content.FileProvider
import com.example.opendash.BuildConfig
import java.io.File
import java.text.SimpleDateFormat
import java.util.Date
import java.util.Locale
import java.util.zip.ZipEntry
import java.util.zip.ZipOutputStream

object DaikichiDiagnostics {
    private const val DAY = 86400000L
    private val lock = Any()
    private fun file(c: Context) = File(c.filesDir, "daikichi-events.log")
    fun record(c: Context, category: String, message: String) {
        val line = "${System.currentTimeMillis()}|${category.take(32)}|${message.replace(Regex("[\\\\r\\\\n]+"), " ").take(1200)}\\\\n"
        synchronized(lock) { runCatching {
            val f=file(c); f.appendText(line)
            val cutoff=System.currentTimeMillis()-DAY
            val keep=f.readLines().filter { (it.substringBefore('|').toLongOrNull() ?: 0L) >= cutoff }.takeLast(12000)
            f.writeText(if(keep.isEmpty()) "" else keep.joinToString("\\\\n", postfix="\\\\n"))
        } }
    }
    fun install(c: Context) {
        val app=c.applicationContext
        val old=Thread.getDefaultUncaughtExceptionHandler()
        Thread.setDefaultUncaughtExceptionHandler { thread, error ->
            record(app,"FATAL","${thread.name}: ${error.javaClass.name}: ${error.message}")
            error.stackTraceToString().lineSequence().take(180).forEach { record(app,"STACK",it) }
            old?.uncaughtException(thread,error)
        }
        record(app,"APP","Diagnostics active; ${BuildConfig.VERSION_NAME} (${BuildConfig.VERSION_CODE})")
    }
    fun export(c: Context): Uri {
        record(c,"REPORT","24-hour report requested")
        val f=File(c.cacheDir,"Daikichi-Diagnostic-${System.currentTimeMillis()}.zip")
        val am=c.getSystemService(Context.ACTIVITY_SERVICE) as ActivityManager
        val mem=ActivityManager.MemoryInfo().also { am.getMemoryInfo(it) }
        val summary="""Daikichi 24-hour diagnostic report
Generated: ${SimpleDateFormat("yyyy-MM-dd HH:mm:ss z",Locale.US).format(Date())}
Version: ${BuildConfig.VERSION_NAME} (${BuildConfig.VERSION_CODE})
Device: ${Build.MANUFACTURER} ${Build.MODEL}
Android: ${Build.VERSION.RELEASE} API ${Build.VERSION.SDK_INT}
ABI: ${Build.SUPPORTED_ABIS.joinToString()}
Process PSS: ${Debug.getPss()} KB
Available system memory: ${mem.availMem/1048576} MB; low memory=${mem.lowMemory}
Log retention: rolling 24 hours
Privacy: no GPS coordinates, contact details, passwords or authentication tokens intentionally collected.
"""
        ZipOutputStream(f.outputStream().buffered()).use { z ->
            z.putNextEntry(ZipEntry("report-summary.txt")); z.write(summary.toByteArray()); z.closeEntry()
            z.putNextEntry(ZipEntry("events-last-24-hours.log"))
            val source=file(c); if(source.exists()) z.write(source.readBytes())
            z.closeEntry()
        }
        return FileProvider.getUriForFile(c,c.packageName+".fileprovider",f)
    }
    fun share(c: Context) {
        val uri=export(c)
        val send=Intent(Intent.ACTION_SEND).apply {
            type="application/zip"; putExtra(Intent.EXTRA_STREAM,uri)
            putExtra(Intent.EXTRA_SUBJECT,"Daikichi 24-hour diagnostic report")
            addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION)
        }
        c.startActivity(Intent.createChooser(send,"Share diagnostic report"))
    }
}
''')
app=base/"OpenDashApplication.kt"
s=app.read_text()
if "DaikichiDiagnostics.install" not in s:
    s=s.replace("        super.onCreate()","        super.onCreate()\\n        com.example.opendash.diagnostics.DaikichiDiagnostics.install(this)",1)
app.write_text(s)

main=base/"MainActivity.kt"
s=main.read_text()
s=s.replace("        super.onCreate(savedInstanceState)", '        super.onCreate(savedInstanceState)\\n        com.example.opendash.diagnostics.DaikichiDiagnostics.record(this, "LIFECYCLE", "MainActivity onCreate")', 1)
s=s.replace("    override fun onNewIntent(intent: Intent) {", '    override fun onStart() { super.onStart(); com.example.opendash.diagnostics.DaikichiDiagnostics.record(this, "LIFECYCLE", "MainActivity onStart") }\\n    override fun onStop() { com.example.opendash.diagnostics.DaikichiDiagnostics.record(this, "LIFECYCLE", "MainActivity onStop"); super.onStop() }\\n    override fun onTrimMemory(level: Int) { super.onTrimMemory(level); com.example.opendash.diagnostics.DaikichiDiagnostics.record(this, "MEMORY", "onTrimMemory level=$level") }\\n\\n    override fun onNewIntent(intent: Intent) {', 1)
main.write_text(s)

settings=base/"ui/screens/SettingsScreen.kt"
s=settings.read_text()
anchor='''            SectionLabel("General")
            SettingsGroup(padding = 6.dp) {'''
insert='''            SectionLabel("Diagnostics")
            SettingsGroup(padding = 6.dp) {
                MoreRow(
                    OpenDashIcons.Flag,
                    "Generate 24-hour diagnostic report",
                    "Crashes, app events, memory and connection history · ZIP",
                    last = true,
                    control = {
                        OpenDashBtn("Export", onClick = {
                            runCatching { com.example.opendash.diagnostics.DaikichiDiagnostics.share(ctx) }
                                .onFailure { com.example.opendash.diagnostics.DaikichiDiagnostics.record(ctx, "REPORT", "Export failed: ${it.javaClass.simpleName}") }
                        }, variant = BtnVariant.Secondary, size = BtnSize.Sm)
                    },
                )
            }
            SectionLabel("General")
            SettingsGroup(padding = 6.dp) {'''
insert='''        if (page == MorePage.ROOT) {
            SectionLabel("Diagnostics")
            SettingsGroup(padding = 6.dp) {
                MoreRow(
                    OpenDashIcons.Flag,
                    "Generate 24-hour diagnostic report",
                    "Crashes, app events, memory and connection history · ZIP",
                    last = true,
                    control = {
                        OpenDashBtn("Export", onClick = {
                            runCatching { com.example.opendash.diagnostics.DaikichiDiagnostics.share(ctx) }
                                .onFailure { com.example.opendash.diagnostics.DaikichiDiagnostics.record(ctx, "REPORT", "Export failed: ${it.javaClass.simpleName}") }
                        }, variant = BtnVariant.Secondary, size = BtnSize.Sm)
                    },
                )
            }
            SettingsGroup(padding = 6.dp) {'''
if s.count(anchor)!=1: raise SystemExit("Diagnostics menu anchor mismatch")
settings.write_text(s.replace(anchor,insert,1))

wifi=base/"dash/DashWifiManager.kt"
s=wifi.read_text()
pairs=[
('DebugLog.w(TAG) { "Tripper Wi-Fi lost — retaining session intent and reconnecting" }','"Tripper Wi-Fi lost; reconnect scheduled"'),
('DebugLog.w(TAG) { "WiFi temporarily unavailable; retry $unavailableRetries/5" }','"Wi-Fi unavailable; retry $unavailableRetries/5"'),
('DebugLog.w(TAG) { "WiFi unavailable — retries exhausted or user disconnected" }','"Wi-Fi unavailable; retry limit reached or disconnected"')]
for anchor,msg in pairs:
    if anchor in s:
        s=s.replace(anchor,anchor+'\\n                com.example.opendash.diagnostics.DaikichiDiagnostics.record(context, "CONNECTION", '+msg+')',1)
wifi.write_text(s)
