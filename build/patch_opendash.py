from pathlib import Path

def edit(path, old, new, count=1):
    p = Path(path)
    s = p.read_text()
    n = s.count(old)
    if n != count:
        raise SystemExit(f"{path}: expected {count} match(es), found {n}")
    p.write_text(s.replace(old, new))

base = Path("app/src/main/java/com/example/opendash")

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
'''    var streamMode by remember { mutableStateOf("Balanced") }''')
edit(base/"ui/screens/SettingsScreen.kt",
'''    val ctx = LocalContext.current
    val lifecycleOwner = LocalLifecycleOwner.current''',
'''    val ctx = LocalContext.current
    LaunchedEffect(Unit) {
        streamMode = ctx.getSharedPreferences("guerrilla_dash", android.content.Context.MODE_PRIVATE)
            .getString("stream_mode", "Balanced") ?: "Balanced"
    }
    val lifecycleOwner = LocalLifecycleOwner.current''')
edit(base/"ui/screens/SettingsScreen.kt",
'''            SettingRow(OpenDashIcons.Zap, "Stream quality", "Balanced · saves battery",
                control = { Icon(OpenDashIcons.ChevronRight, null, tint = MaterialTheme.colorScheme.onSurfaceVariant, modifier = Modifier.size(18.dp)) }, last = true)''',
'''            SettingRow(OpenDashIcons.Zap, "Stream mode",
                if (streamMode == "Performance") "8 FPS moving · faster marker updates · higher battery use"
                else "4 FPS moving · balanced battery use",
                control = {
                    Text(
                        streamMode,
                        color = Gold,
                        fontSize = 12.sp,
                        fontWeight = FontWeight.SemiBold,
                        modifier = Modifier.clickable {
                            streamMode = if (streamMode == "Balanced") "Performance" else "Balanced"
                            ctx.getSharedPreferences("guerrilla_dash", android.content.Context.MODE_PRIVATE)
                                .edit().putString("stream_mode", streamMode).apply()
                        }.padding(8.dp)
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
                        .getString("stream_mode", "Balanced") == "Performance"
                    val intervalMs = if (performance) 250L else 500L
                    lm.requestLocationUpdates(provider, intervalMs, 0f, listener, Looper.getMainLooper())''')

# Higher encoder ceiling; runtime pacing still controls the actual rate.
edit(base/"dash/video/DashEncoder.kt",
'''        const val FPS     = 4''',
'''        const val FPS     = 8''')

# Runtime pacing uses the selected profile. Balanced remains the upstream default.
edit(base/"viewmodel/DashViewModel.kt",
'''        private const val FPS_MOVING = 4
        private const val FPS_IDLE = 2''',
'''        private const val FPS_MOVING_BALANCED = 4
        private const val FPS_IDLE_BALANCED = 2
        private const val FPS_MOVING_PERFORMANCE = 8
        private const val FPS_IDLE_PERFORMANCE = 4''')
edit(base/"viewmodel/DashViewModel.kt",
'''                delay(1000L / (if (camMoving) FPS_MOVING else FPS_IDLE))''',
'''                val performance = getApplication<Application>()
                    .getSharedPreferences("guerrilla_dash", Application.MODE_PRIVATE)
                    .getString("stream_mode", "Balanced") == "Performance"
                val targetFps = when {
                    performance && camMoving -> FPS_MOVING_PERFORMANCE
                    performance -> FPS_IDLE_PERFORMANCE
                    camMoving -> FPS_MOVING_BALANCED
                    else -> FPS_IDLE_BALANCED
                }
                delay(1000L / targetFps)''')

# The workflow branding step sets the Android launcher label to Daikichi.


# Rebrand user-facing OpenDash text while leaving package names and Kotlin symbols intact.
import re
for source in Path("app/src/main").rglob("*"):
    if source.suffix not in {".kt", ".xml"}:
        continue
    content = source.read_text()
    updated = re.sub(r'(?<=[">])OpenDash(?=[<"])', 'GRR Console', content)
    updated = updated.replace('"OpenDash"', '"GRR Console"')
    updated = updated.replace('"Daikichi"', '"GRR Console"')
    updated = updated.replace('>Daikichi<', '>GRR Console<')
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

home = base/"ui/screens/HomeScreen.kt"
h = home.read_text()
h_anchor = '        Eyebrow("GRR Console", Modifier.padding(bottom = 8.dp, start = 4.dp))'
if h.count(h_anchor) != 1:
    raise SystemExit("HomeScreen.kt: brand eyebrow anchor mismatch")
h = h.replace(h_anchor, '''        Eyebrow(appDisplayName, Modifier.padding(bottom = 8.dp, start = 4.dp))''', 1)
h_state_anchor = '    val saved by routeViewModel.saved.collectAsState()'
if h.count(h_state_anchor) != 1:
    raise SystemExit("HomeScreen.kt: state anchor mismatch")
h = h.replace(h_state_anchor, h_state_anchor + '''\n    val appContext = androidx.compose.ui.platform.LocalContext.current
    val appDisplayName by remember {
        mutableStateOf(
            appContext.getSharedPreferences("daikichi_preferences", android.content.Context.MODE_PRIVATE)
                .getString("app_display_name", "Daikichi") ?: "Daikichi"
        )
    }
''', 1)
home.write_text(h)
