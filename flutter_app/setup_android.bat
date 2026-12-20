@echo off
setlocal
cd /d "%~dp0"

where flutter >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Flutter was not found in PATH.
    echo Install Flutter with Android support, then reopen this terminal.
    pause
    exit /b 1
)

if not exist android\gradlew.bat (
    if exist android_scaffold (
        echo [ERROR] Temporary android_scaffold folder already exists.
        echo Rename or remove that folder, then run setup again.
        pause
        exit /b 1
    )
    echo Creating Flutter Android project files without replacing app sources...
    flutter create --platforms=android --project-name jyotishai_app android_scaffold
    if errorlevel 1 (
        echo [ERROR] Flutter could not create the Android project.
        pause
        exit /b 1
    )
    xcopy /E /I /Y android_scaffold\android android >nul
    if errorlevel 1 (
        echo [ERROR] Could not copy the generated Android platform files.
        pause
        exit /b 1
    )
    if not exist .metadata copy android_scaffold\.metadata .metadata >nul
    rmdir /S /Q android_scaffold
)

python -c "import re; from pathlib import Path; p=Path('android/app/src/main/AndroidManifest.xml'); s=p.read_text(encoding='utf-8'); app='<application'; s=re.sub(r'android:label=' + chr(34) + r'[^' + chr(34) + r']+' + chr(34), 'android:label=' + chr(34) + 'JyotishAI' + chr(34), s, count=1); s=s if 'android:usesCleartextTraffic' in s else s.replace(app, '<application android:usesCleartextTraffic=' + chr(34) + 'true' + chr(34), 1); permission='<uses-permission android:name=' + chr(34) + 'android.permission.INTERNET' + chr(34) + ' />'; s=s if permission in s else s.replace(app, permission + '\n    ' + app, 1); p.write_text(s, encoding='utf-8')"
if errorlevel 1 (
    echo [ERROR] Could not configure Android networking.
    pause
    exit /b 1
)

echo Getting Flutter dependencies...
flutter pub get
if errorlevel 1 (
    echo [ERROR] Could not resolve Flutter dependencies.
    pause
    exit /b 1
)

echo.
echo Setup complete. Run "flutter run" from this folder.
pause
