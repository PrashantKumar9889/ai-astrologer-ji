# JyotishAI Flutter app

This Flutter client connects to the existing FastAPI backend. It includes a
daily Panchang, Kundli generator, numerology report, and AI chat.

## Requirements

- Flutter SDK with Android support
- Android Studio (Android SDK and emulator) or an Android device with USB
  debugging enabled
- Python backend running on port 8000

## Create the Android platform project

From this directory in PowerShell:

```powershell
.\setup_android.bat
```

The script generates Android build files in a temporary scaffold (without
replacing the app sources) if the platform folder is missing, then fetches
Dart dependencies. Then start the backend from the repository root:

```powershell
.\start.bat
```

To run on an Android emulator:

```powershell
cd flutter_app
flutter run
```

The default API address is `http://10.0.2.2:8000`, which points from the
standard Android emulator to the Windows host. If that does not work, open the
gear icon in the app and set the backend address to `http://10.0.2.2:8000`.

## Use a physical Android phone

1. Connect the phone and computer to the same trusted private Wi-Fi network.
2. From the project root, run `start.bat --lan` to listen on the local network.
   Windows Firewall may ask you to permit Python on a private network. Do not
   expose this development server to public networks.
3. Find the computer's LAN IPv4 address with `ipconfig`.
4. In the app settings, enter `http://<computer-LAN-IP>:8000`, for example
   `http://192.168.1.25:8000`.

Birth details are sent to the configured backend. Chat messages and any
included Kundli/numerology context are sent to the configured AI provider by
the backend.

The app starts with a guest session. Account registration/login screens are
not included in this first Android version.

## Build an APK

With Android build tools installed:

```powershell
flutter build apk --release
```

The APK is written to
`build\app\outputs\flutter-apk\app-release.apk`.

The generated Android manifest permits cleartext HTTP for local development.
Use HTTPS and remove that permission for a production deployment.
