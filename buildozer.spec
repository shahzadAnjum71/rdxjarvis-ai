[app]

# (str) Title of the application
title = RDX Jarvis

# (str) Package name
package.name = rdxjarvis

# (str) Package domain (needed for android/ios packaging)
package.domain = com.rdx

# (str) Source code where the main.py lives
source.dir = .

# (list) Source files to include (let empty to include all the files)
source.include_exts = py,png,jpg,kv,atlas,json,mp3,wav,ogg

# (str) Version of the application
version = 1.0

# (list) Application requirements
requirements = python3,kivy==2.3.0,android,requests,jnius,pyjnius

# (str) Supported orientation (one of landscape, sensorLandscape, sensorPortrait, portrait)
orientation = portrait

# (list) Permissions — screen lock par voice activation ke liye zaroori
android.permissions = \
    INTERNET,\
    WRITE_EXTERNAL_STORAGE,\
    READ_EXTERNAL_STORAGE,\
    CAMERA,\
    RECORD_AUDIO,\
    MODIFY_AUDIO_SETTINGS,\
    READ_PHONE_STATE,\
    SEND_SMS,\
    CALL_PHONE,\
    READ_CALL_LOG,\
    WRITE_CALL_LOG,\
    READ_SMS,\
    RECEIVE_SMS,\
    ACCESS_COARSE_LOCATION,\
    ACCESS_FINE_LOCATION,\
    VIBRATE,\
    WAKE_LOCK,\
    DISABLE_KEYGUARD,\
    SYSTEM_ALERT_WINDOW,\
    FOREGROUND_SERVICE,\
    FOREGROUND_SERVICE_MICROPHONE,\
    REQUEST_IGNORE_BATTERY_OPTIMIZATIONS,\
    BLUETOOTH,\
    BLUETOOTH_CONNECT

# (int) Target Android API, should be 35 for Android 15+ (use 36 for Android 16 when available)
android.api = 35

# (int) Minimum API your APK will support
android.minapi = 24

# (int) Android SDK version to use
android.sdk = 36

# (str) Android NDK version to use
# android.ndk = 27.0.12077973

# (bool) Copy libs instead of making a libpymodules.so
android.copy_libs = 1

# (str) Android entry point, default is OK for Kivy-based app
android.entrypoint = org.kivy.android.PythonActivity

# (str) Android app theme, default is OK
android.apptheme = "@android:style/Theme.Material.NoActionBar"

# (list) Patterns to exclude
android.exclude_exts = txt,log

# (str) Android launch mode
android.launchmode = standard

# (str) Architechtures to build
android.archs = armeabi-v7a,arm64-v8a

# (str) RDX Watermark / branding
android.application = RDX Jarvis - Made by RDX

# (str) Foreground service type (microphone + dataSync for background audio)
android.foreground_service_type = microphone,dataSync

# (str) Service entry point for background wake-word listening
android.service = rdxjarvis.service:Service

# (str) Android manifest template additions
android.add_manifest_uses_permission = \
    INTERNET,CAMERA,RECORD_AUDIO,SEND_SMS,CALL_PHONE,READ_PHONE_STATE,\
    VIBRATE,WAKE_LOCK,SYSTEM_ALERT_WINDOW,FOREGROUND_SERVICE,\
    FOREGROUND_SERVICE_MICROPHONE,REQUEST_IGNORE_BATTERY_OPTIMIZATIONS

[buildozer]

# (int) Log level (0 = error only, 1 = info, 2 = debug)
log_level = 2

# (int) Display warning if buildozer is run as root
warn_on_root = 1

# (str) Path to buildozer working directory
# build_dir = ./.buildozer

# (str) Output filename for the apk
# output_filename = RDXJarvis.apk

[android]

# (str) Android 16+ (when SDK available, fallback handled by buildozer)
android.manifest_name = AndroidManifest.xml

# (list) Android dependencies
android.add_manifest_uses_permission = INTERNET,CAMERA,RECORD_AUDIO,SEND_SMS,CALL_PHONE,READ_PHONE_STATE,VIBRATE,WAKE_LOCK

# (bool) Enable multiarch support
android.archs = armeabi-v7a,arm64-v8a

# (str) Add local .aar files (if any)
# android.add_aars = my_aar.aar

[python]

# (str) Python version (3.11 or 3.12 recommended for Android)
python.version = 3.11

# (list) Python modules to include
python.modules = kivy,requests,android,jnius

# (list) Python packages to include
python.packages = rdxjarvis

# (bool) Show logs in logcat
python.logcat = 1
