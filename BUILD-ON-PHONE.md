# Build Guerrilla Dash from an Android phone

This project includes a GitHub Actions workflow that builds a debug APK in the cloud.

## Steps
1. Sign in to GitHub in your phone browser and create a new **public or private** repository named `GuerrillaDash`.
2. On the repository page, choose **Add file → Upload files**.
3. Extract this ZIP on your phone using Files or another archive app.
4. Upload the *contents* of the `GuerrillaDash-MobileBuild` folder (including the hidden `.github` folder and its workflow file) to the repository root. If your archive app hides dot-folders, create `.github/workflows/android-apk.yml` using GitHub's **Add file → Create new file** page and paste the workflow contents from this ZIP's file.
5. Commit the files to the `main` branch.
6. Open the repository's **Actions** tab. Select **Build Guerrilla Dash APK**, then **Run workflow** if it has not started automatically.
7. Wait for the workflow to finish successfully. Open its run, scroll to **Artifacts**, and download `Guerrilla-Dash-debug-APK`.
8. Extract the downloaded artifact ZIP and install `app-debug.apk`. Android may ask you to allow installation from your browser or Files app.

## Notes
- This is an unsigned debug APK for personal testing.
- This prototype does not yet provide live navigation, music-session controls, or Tripper display streaming.
- GitHub account and internet access are required. Keep the repository private if you prefer not to publish the source.
