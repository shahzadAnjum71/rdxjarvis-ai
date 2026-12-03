# RDX Jarvis Android Project
# ==========================
# Android (Kivy) version of JARVIS with:
#   • Background voice wake word (works even when screen is locked)
#   • Wake sound + vibration on detection
#   • Automation: SMS, Call, WhatsApp, Clipboard, Vibrate, Battery, Downloads
#   • RDX branding + "Made by RDX" watermark
#   • Android 16 target (API 35+)
#
# BUILD INSTRUCTIONS (Windows PC):
#
# 1. Install Python 3.11 (buildozer works best with 3.11; avoid 3.14/3.15)
#
# 2. Install buildozer:
#    pip install buildozer cython
#
# 3. First build (downloads Android SDK/NDK automatically):
#    cd C:\tmp\RDXJarvisAndroid
#    buildozer android debug
#
# 4. Build, install & run on connected Android device:
#    buildozer android debug deploy run
#
# 5. Release APK (signed):
#    buildozer android release
#
# PROJECT FILES:
#   main.py              — Kivy UI + wake status + service control buttons
#   rdxjarvis/__init__.py — package marker
#   rdxjarvis/branding.py — RDX colors, logo, watermark
#   rdxjarvis/automation.py — SMS, Call, WhatsApp, Clipboard, Vibrate, Battery
#   rdxjarvis/service.py   — BACKGROUND SERVICE: wake lock, mic listening, sound play
#   buildozer.spec         — Android build config (foreground service, mic permission)
#   requirements.txt       — Python deps
#
# KEY FEATURES:
#   • Screen lock par bhi chalega (foreground service + PARTIAL_WAKE_LOCK)
#   • Background mic monitoring — bolne par wake sound bajega + vibration hoga
#   • "Start Background Service" button se service shuru karein
#   • Wake sound test button available in UI
#   • "Made by RDX" watermark har screen par
#   • WhatsApp/SMS/Call automation
#
# PERMISSIONS GRANTED AT FIRST RUN:
#   MICROPHONE, CALL_PHONE, SEND_SMS, SYSTEM_ALERT_WINDOW,
#   WAKE_LOCK, IGNORE_BATTERY_OPTIMIZATIONS, FOREGROUND_SERVICE_MICROPHONE
#
# HOW SCREEN-LOCK VOICE ACTIVATION WORKS:
#   1. Tap "Start Background Service" in the app
#   2. Service acquires PARTIAL_WAKE_LOCK (CPU stays on even when screen off)
#   3. Background mic monitor runs continuously
#   4. On voice detection: wake sound plays + vibrates + notification shows
#   5. Use on-screen buttons for Call / SMS / WhatsApp after wake
#
# NOTES:
#   • True "Hey Jarvis" keyword spotting needs openwakeword + onnxruntime bundled
#     into the service loop (currently energy-based voice detector).
#   • Place a short wake sound at: /storage/emulated/0/RDXJarvis/wake_beep.mp3
#   • Python 3.14/3.15 NOT recommended for buildozer — use Python 3.11.
#   • Grant all permissions when prompted on first launch.
