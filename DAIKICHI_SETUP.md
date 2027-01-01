# Daikichi — Setup & User Guide

**App version:** 1.0.3  
**Android version code:** 103  
**Project:** Daikichi for the Royal Enfield Tripper display

This guide covers installation, first-time permissions, connecting to the motorcycle, and everyday use. Menu names can vary slightly by Android version and phone manufacturer.

## 1. Install Daikichi

1. Download the APK that matches the phone:
   - **ARM64-v8a:** recommended for most modern Android phones.
   - **armeabi-v7a:** older 32-bit ARM phones.
   - **x86 / x86_64:** Intel-based Android devices.
   - **Universal:** use this if you are unsure which architecture the phone uses. It is larger.
2. Open the downloaded APK in Files or your browser's Downloads list.
3. If Android asks, allow that app (Files or the browser) to **Install unknown apps**. Return to the APK and install it.
4. Open **Daikichi**. If updating an existing Daikichi installation, install over it; do not uninstall first. The update must be signed with the same Daikichi signing key.

Only install APKs shared by the Daikichi project maintainer. Android may show a Play Protect warning because the app is distributed outside Google Play.

## 2. Grant the required permissions

On first launch, approve the permissions Daikichi requests for the features you want to use.

- **Nearby devices:** allows Android to discover/connect to nearby Wi-Fi devices where required.
- **Location:** allow precise location while using the app for live position and navigation. On some Android versions, Wi-Fi scanning and nearby-device discovery may also be affected by location settings.
- **Phone / Call logs:** needed for caller information and the Calls screen. Grant only if you want those features.
- **Notifications:** allow notifications so connection and background activity can be shown.
- **Media / notification access:** if prompted, enable Daikichi under Android's *Notification access* settings to read active media sessions from Spotify or another supported player.

To review permissions later: **Android Settings → Apps → Daikichi → Permissions**.

### Allow background operation

For the phone to keep the Tripper connection alive when the screen is locked or you switch apps:

1. Open **Android Settings → Apps → Daikichi → App battery usage** (wording may vary).
2. Select **Allow background usage / Unrestricted / Always allow** if available.
3. Turn off battery optimisation for Daikichi if Android offers that separate option.
4. Keep Nearby devices, Wi-Fi and Location permissions enabled as needed.

Some phone manufacturers apply additional background restrictions. If the connection still drops, check the phone's Battery, Background activity, Auto-start or App launch settings and allow Daikichi to run in the background.

## 3. Connect to the Tripper

1. Keep the motorcycle powered on and the Tripper display awake.
2. Park safely. Do all pairing and setup while stationary.
3. On the phone, open Daikichi and go to the **Dash / Connection** screen.
4. Tap **Connect dash** (or **Connect**).
5. If Android displays a system prompt to connect to the motorcycle's Wi-Fi network, approve it.
6. Wait for the connection status to show **Connected** and for the Tripper to confirm/display the picture.
7. Keep the phone within Wi-Fi range of the motorcycle.

The Tripper's Wi-Fi may not provide internet access. This is expected for a direct bike-to-phone connection. Android may warn that the network has no internet; remain connected to it while using the Tripper.

If it does not connect, make sure the bike is on, the Tripper is awake, Wi-Fi is enabled, and no other phone is holding the connection. Then disconnect/retry from Daikichi. Avoid repeatedly switching Wi-Fi networks while a ride session is active.

## 4. Main screens and controls

### Home and navigation
- Use the navigation screen to search for a destination and start guidance.
- Keep location permission enabled for live position and route guidance.
- When navigation is active, the dash prioritises navigation information.
- Use **Exit Navigation** to stop guidance. Return to the launcher or another display mode using the on-screen/joystick controls.

### Launcher
The launcher provides quick access to the available display modes, including Maps, Music and Calls. Use the Tripper joystick to move between items and select the highlighted item.

### Music
- Start playback in Spotify or another compatible media app on the phone.
- Enable Daikichi's notification access if Android asks for it.
- Open the Music display to show available media information and controls.
- Media availability and controls depend on the player exposing an Android media session.

### Calls
- Grant Phone and Call logs permissions if you want call information.
- Open Calls from the launcher to view recent calls and available caller details.
- Use the Tripper joystick to move through the list and select an entry. Call actions require the relevant Android permissions and phone support.

### Wallpaper
- Open the Wallpaper tab in Daikichi on the phone.
- Choose an image and adjust its crop to fit the Tripper display.
- Save/apply the crop. Remove the selected wallpaper from the same screen if needed.

### Smart FPS and stream settings
- Smart FPS automatically adjusts the stream rate to balance responsiveness, heat and battery use.
- When Smart FPS is enabled, manual stream-mode selection may be locked.
- Higher stream rates can increase heat and battery consumption. Use the automatic setting for normal use unless you are testing manually.

## 5. If something goes wrong

**No picture / blank map**
- Confirm the Tripper is connected and the phone has internet access when online map tiles are needed.
- Check that the map tile provider can be reached. Map tiles may not load in areas with poor data coverage.
- Reopen the navigation screen or restart the connection while stationary.

**Connection drops when the phone locks or another app opens**
- Recheck Daikichi's battery setting and manufacturer-specific background/auto-start restrictions.
- Keep Wi-Fi enabled and do not force-stop Daikichi.
- If it still disconnects, note whether the motorcycle and Tripper remained powered on and share the app connection report.

**Calls or music are missing**
- Recheck Phone and Call logs permissions for Calls.
- Enable Notification access for Music, and start playback in a supported media app.

**Joystick stops responding**
- Return to the launcher or reconnect while stationary. If the issue occurs after exiting navigation, record the exact steps and share a connection report.

## 6. Safe use

- Configure, pair and troubleshoot only while parked.
- Never handle the phone, read call lists, or change settings while riding.
- Do not rely on Daikichi as a replacement for the motorcycle's original instruments or safety alerts.
- Map, network, call and media features depend on phone hardware, Android permissions, network availability and the Tripper firmware. Test them before relying on them during a ride.

---
**Support information to include when reporting a problem:** Daikichi version, phone model, Android version, Tripper firmware (if known), whether the bike was powered on, the screen you were using, and the steps immediately before the issue.
