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

# Update visible brand strings without changing the package namespace.
edit(Path("app/src/main/res/values/strings.xml"),
'''<string name="app_name">OpenDash</string>''',
'''<string name="app_name">Guerrilla Dash</string>''')
