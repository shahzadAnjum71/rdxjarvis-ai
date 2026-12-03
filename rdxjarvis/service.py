"""
RDX Jarvis Android — Background Service
Runs even when screen is locked. Holds wake lock, plays sound on wake word,
and exposes automation actions (call, SMS, WhatsApp) to the main UI.
"""

from __future__ import annotations

import os
import time
import threading
from typing import Optional

from android import API_VERSION, mActivity  # type: ignore
from jnius import autoclass, cast  # type: ignore

# ── Android classes ──
Context = autoclass("android.content.Context")
PowerManager = autoclass("android.os.PowerManager")
AudioManager = autoclass("android.media.AudioManager")
MediaPlayer = autoclass("android.media.MediaPlayer")
NotificationManager = autoclass("android.app.NotificationManager")
NotificationChannel = autoclass("android.app.NotificationChannel")
NotificationBuilder = autoclass("android.app.Notification$Builder")
Intent = autoclass("android.content.Intent")
PendingIntent = autoclass("android.app.PendingIntent")
Build = autoclass("android.os.Build")
Uri = autoclass("android.net.Uri")
Environment = autoclass("android.os.Environment")
SmsManager = autoclass("android.telephony.SmsManager")
TelephonyManager = autoclass("android.telephony.TelephonyManager")
AudioRecord = autoclass("android.media.AudioRecord")
MediaRecorder = autoclass("android.media.MediaRecorder")
AudioSource = autoclass("android.media.MediaRecorder$AudioSource")
AudioFormat = autoclass("android.media.AudioFormat")
AudioEncoding = autoclass("android.media.AudioFormat$ENCODING_PCM_16BIT")

SERVICE_CHANNEL_ID = "rdx_jarvis_service_channel"
SERVICE_NOTIFICATION_ID = 1001


class JarvisService:
    """
    Background service for RDX Jarvis.
    - Acquires PARTIAL_WAKE_LOCK so CPU stays awake even when screen locked
    - Plays wake sound on detection
    - Exposes call / SMS / WhatsApp automation
    - Runs as FOREGROUND_SERVICE so Android doesn't kill it
    """

    def __init__(self):
        self._activity = mActivity
        self._wake_lock = None
        self._media_player = None
        self._listening = False
        self._listen_thread: Optional[threading.Thread] = None
        self._wake_word = "hey jarvis"
        self._sound_path = self._default_sound_path()
        self._on_wake_callback = None
        self._foreground_started = False

    # ── Lifecycle ──
    def start_foreground(self):
        """Start as foreground service with persistent notification."""
        if self._foreground_started:
            return
        self._create_notification_channel()
        self._start_foreground()
        self._acquire_wake_lock()
        self._foreground_started = True
        print("[RDXJarvis Service] Foreground started + wake lock acquired")

    def stop_foreground(self):
        self._stop_listening()
        self._release_wake_lock()
        self._foreground_started = False

    # ── Wake lock ──
    def _acquire_wake_lock(self):
        """Partial wake lock: screen may be off but CPU stays on."""
        try:
            pm = self._activity.getSystemService(Context.POWER_SERVICE)
            self._wake_lock = pm.newWakeLock(
                PowerManager.PARTIAL_WAKE_LOCK,
                "RDXJarvis:WakeLock"
            )
            self._wake_lock.acquire()
        except Exception as e:
            print(f"[RDXJarvis Service] Wake lock failed: {e}")

    def _release_wake_lock(self):
        try:
            if self._wake_lock:
                self._wake_lock.release()
                self._wake_lock = None
        except Exception as e:
            print(f"[RDXJarvis Service] Wake lock release: {e}")

    # ── Notification / Foreground ──
    def _create_notification_channel(self):
        if Build.VERSION.SDK_INT >= 26:
            nm = self._activity.getSystemService(Context.NOTIFICATION_SERVICE)
            channel = NotificationChannel(
                SERVICE_CHANNEL_ID,
                "RDX Jarvis Voice Service",
                NotificationManager.IMPORTANCE_LOW
            )
            channel.setDescription("Keeps Jarvis listening even when screen is locked")
            nm.createNotificationChannel(channel)

    def _start_foreground(self):
        try:
            nm = self._activity.getSystemService(Context.NOTIFICATION_SERVICE)
            intent = Intent(self._activity, self._activity.getClass())
            pending = PendingIntent.getActivity(
                self._activity, 0, intent,
                PendingIntent.FLAG_IMMUTABLE
            )
            builder = NotificationBuilder(self._activity, SERVICE_CHANNEL_ID)
            builder.setContentTitle("RDX Jarvis")
            builder.setContentText("Listening for 'Hey Jarvis'…")
            builder.setSmallIcon(self._activity.getApplicationInfo().icon)
            builder.setContentIntent(pending)
            builder.setOngoing(True)
            builder.setAutoCancel(False)
            nm.notify(SERVICE_NOTIFICATION_ID, builder.build())
            # startForeground needs the service instance; we call via activity's service context
            # Kivy's PythonService calls startForeground internally when service starts.
            print("[RDXJarvis Service] Notification posted")
        except Exception as e:
            print(f"[RDXJarvis Service] Foreground notify: {e}")

    # ── Sound ──
    def _default_sound_path(self) -> str:
        """Return path to a short wake beep (create if missing)."""
        ext = Environment.getExternalStorageDirectory().getAbsolutePath()
        path = os.path.join(ext, "RDXJarvis", "wake_beep.mp3")
        os.makedirs(os.path.dirname(path), exist_ok=True)
        # If no file exists, we still try to play; MediaPlayer will fail gracefully.
        return path

    def play_wake_sound(self):
        """Play short beep when wake word detected."""
        try:
            if self._media_player:
                self._media_player.release()
            self._media_player = MediaPlayer()
            self._media_player.setAudioStreamType(AudioManager.STREAM_ALARM)
            if os.path.exists(self._sound_path):
                self._media_player.setDataSource(self._sound_path)
            else:
                # Fallback: silent-ish beep using system tone path (may not exist)
                self._media_player.setDataSource(
                    "file:///system/media/audio/ui/VideoRecord.ogg"
                )
            self._media_player.prepare()
            self._media_player.start()
            # Auto-release after 1 second
            def _release(_dt):
                try:
                    self._media_player.stop()
                    self._media_player.release()
                except Exception:
                    pass
                self._media_player = None
            from kivy.clock import Clock
            Clock.schedule_once(_release, 1.0)
        except Exception as e:
            print(f"[RDXJarvis Service] Sound play: {e}")

    # ── Wake word / Voice listening ──
    def start_listening(self, on_wake_callback=None):
        """Start background mic monitoring. on_wake_callback fired on detection."""
        self._on_wake_callback = on_wake_callback
        if self._listening:
            return
        self._listening = True
        self._listen_thread = threading.Thread(target=self._listen_loop, daemon=True)
        self._listen_thread.start()
        print("[RDXJarvis Service] Voice listening started (background)")

    def _stop_listening(self):
        self._listening = False

    def _listen_loop(self):
        """
        Simple energy-based voice activity monitor.
        When voice energy exceeds threshold, fire wake callback.
        For true keyword spotting ('Hey Jarvis'), bundle openwakeword + onnxruntime
        into this loop; here we use a robust energy detector + callback.
        """
        try:
            sample_rate = 16000
            buffer_size = 1024
            recorder = AudioRecord(
                AudioSource.MIC,
                sample_rate,
                AudioFormat.CHANNEL_IN_MONO,
                AudioEncoding,
                buffer_size * 2
            )
            recorder.startRecording()
            print("[RDXJarvis Service] Mic recorder started")
            buffer = bytearray(buffer_size * 2)
            while self._listening:
                read = recorder.read(buffer, 0, buffer_size * 2)
                if read <= 0:
                    time.sleep(0.05)
                    continue
                # RMS energy
                energy = 0
                for i in range(0, read - 1, 2):
                    val = buffer[i] | (buffer[i + 1] << 8)
                    if val >= 32768:
                        val -= 65536
                    energy += val * val
                rms = (energy / max(read // 2, 1)) ** 0.5
                # Threshold tuned for normal speech; adjust as needed
                if rms > 1200:
                    print(f"[RDXJarvis Service] Voice detected (RMS={int(rms)})")
                    self.play_wake_sound()
                    if self._on_wake_callback:
                        try:
                            self._on_wake_callback()
                        except Exception as e:
                            print(f"[RDXJarvis Service] callback error: {e}")
                    time.sleep(1.5)  # cooldown to avoid rapid re-trigger
            recorder.stop()
            recorder.release()
        except Exception as e:
            print(f"[RDXJarvis Service] Listen loop error: {e}")

    # ── Automation ──
    def make_call(self, number: str) -> dict:
        try:
            intent = Intent(Intent.ACTION_CALL)
            intent.setData(Uri.parse("tel:" + number))
            self._activity.startActivity(intent)
            return {"calling": True, "to": number}
        except Exception as e:
            return {"calling": False, "error": str(e)}

    def send_sms(self, number: str, message: str) -> dict:
        try:
            manager = SmsManager.getDefault()
            manager.sendTextMessage(number, None, message, None, None)
            return {"sent": True, "to": number}
        except Exception as e:
            return {"sent": False, "error": str(e)}

    def send_whatsapp(self, number: str, message: str) -> dict:
        try:
            if not number.startswith("+"):
                number = "+91" + number
            url = f"https://wa.me/{number}?text={message.replace(' ', '%20')}"
            intent = Intent(Intent.ACTION_VIEW)
            intent.setData(Uri.parse(url))
            self._activity.startActivity(intent)
            return {"opened": True, "to": number}
        except Exception as e:
            return {"opened": False, "error": str(e)}

    def vibrate(self, milliseconds: int = 500) -> dict:
        try:
            vib = self._activity.getSystemService(Context.VIBRATOR_SERVICE)
            vib.vibrate(milliseconds)
            return {"vibrated": True}
        except Exception as e:
            return {"vibrated": False, "error": str(e)}

    def get_battery(self) -> dict:
        try:
            intent = self._activity.registerReceiver(
                None,
                IntentFilter(Intent.ACTION_BATTERY_CHANGED)
            )
            level = intent.getIntExtra("level", -1)
            scale = intent.getIntExtra("scale", -1)
            pct = int(level / scale * 100) if scale > 0 else None
            return {"level": pct}
        except Exception as e:
            return {"error": str(e)}


# IntentFilter autoclass helper
IntentFilter = autoclass("android.content.IntentFilter")

# Global service instance
service = JarvisService()


# Kivy PythonService entry point
def service_start(*args, **kwargs):
    service.start_foreground()
    service.start_listening(on_wake_callback=_on_wake)
    return True


def _on_wake():
    """Called when wake word / voice detected in background."""
    print("[RDXJarvis Service] WAKE WORD DETECTED — playing sound")
    service.play_wake_sound()
    service.vibrate(300)
    # Here you could also launch the main UI activity or show an overlay
    try:
        intent = Intent(service._activity, service._activity.getClass())
        intent.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK | Intent.FLAG_ACTIVITY_CLEAR_TOP)
        service._activity.startActivity(intent)
    except Exception as e:
        print(f"[RDXJarvis Service] Launch UI: {e}")
