# Guerrilla Dash Companion 1.0

An Android companion prototype to test whether keeping the phone panel awake at minimum brightness helps the Royal Enfield app's casting session remain active.

## Current features
- Foreground ride-mode service with persistent Stop & Restore notification.
- Saves brightness mode, brightness and screen timeout.
- Sets manual minimum brightness and a long timeout.
- Acquires a legacy screen-dim wake lock.
- Restores saved display settings when stopped.

## Limitations
This does not keep the Royal Enfield app's private cast session alive by itself. It does not implement Tripper video encoding, transport, handshake, maps, routing or Android Auto projection. It does not truly lock the screen or disable touch. Test while stationary; accidental touches remain possible.

The key experiment is whether the official RE app continues to stream while the panel is kept awake at minimum brightness. If the app halts its own capture in this state, the next engineering milestone is protocol investigation and an independent projection sender, not a companion keep-alive claim.

## Build
Open this directory in Android Studio with JDK 17 and Android SDK 35. GitHub Actions builds a debug APK when this branch is pushed.

Application ID: com.guerrilladash.companion
