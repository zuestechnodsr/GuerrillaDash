# Guerrilla Dash Companion — native foundation

This branch replaces the previous screen-dimming experiment. It does not dim the display, change brightness, or keep the screen awake.

## Current milestone (0.2.0)
- Native Android app shell.
- H.264 / AVC and H.265 / HEVC preference selector (stored locally).
- Queries the phone's Android MediaCodec registry to show supported hardware/software encoders.
- Opens Google Maps for destination selection.
- Notification-listener settings shortcut for future media-session integration.

## Not implemented yet
This is not yet a working Tripper projection client. The following still need to be ported and validated:
- Tripper discovery, pairing/authentication and Wi-Fi transport.
- H.264 RTP packetization and the dash control channel.
- Screen-off foreground streaming service and location updates.
- Navigation map rendering and route/turn instructions on the dash.
- Media controls, caller information and call actions.

H.265 is a preference only at this milestone. A phone reporting HEVC encoder support does not prove the Tripper accepts HEVC. The HEVC RTP packetizer and receiver compatibility must be implemented/tested before that mode can be advertised as functional.

## Build
Open GitHub Actions and download the `Guerrilla-Dash-Companion-debug-APK` artifact from a successful run of the companion workflow.

## Safety
Do not operate the phone while riding. Test all connection and projection behaviour while stationary. Navigation data and call/media access require explicit Android permissions and user configuration.
