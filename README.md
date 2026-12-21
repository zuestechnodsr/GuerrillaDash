# Guerrilla Dash — Android prototype 0.1

An independent Kotlin/Jetpack Compose starter app for a Royal Enfield Guerrilla 450-inspired motorcycle infotainment experience.

## Included in this prototype
- Navigation, Circular Cockpit, Music and Themes screens
- Dark premium styling with cyan and Royal Enfield-inspired gold accents
- A schematic map placeholder and navigation summary strip
- MapLibre Android SDK dependency included for the live map milestone
- Android location and network permissions declared

## Important limitations
This is a source prototype, not a finished APK. Live GPS, destination search, map tiles/style configuration, routing, Android MediaSession controls, and Tripper display streaming are not implemented yet.
The exact Tripper display resolution, projection protocol, crop mask and connection handshake must be measured/verified before claiming compatibility. The OEM lower instrument area is intentionally treated as outside the app's rendered projection.

Actual Android Auto screen mirroring is not provided by ordinary third-party apps. The Circular Cockpit is an independent Android Auto-inspired interface, not a reshaper for Google's protected projected UI.

## Open
Open this folder in Android Studio (Giraffe or newer), allow Gradle sync, then run the `app` configuration on an Android device.
