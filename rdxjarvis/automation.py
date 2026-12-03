"""
RDX Jarvis Android — Automation functions module
Provides device-level automation accessible from the Kivy UI.
"""

from __future__ import annotations

import platform
import os
import json
from typing import Optional, Dict, Any


class AutomationEngine:
    """Cross-platform automation wrapper. On Android uses `android` module;
    on desktop falls back to best-effort placeholders."""

    def __init__(self):
        self.is_android = platform.system() == "Linux" and self._check_android()
        self._android = None
        if self.is_android:
            try:
                from android import API_VERSION, mActivity
                self._android = True
                self._api_version = API_VERSION
                self._activity = mActivity
            except Exception:
                self._android = False

    def _check_android(self) -> bool:
        try:
            from android import API_VERSION  # noqa
            return True
        except Exception:
            return False

    # ── Device info ──
    def get_device_info(self) -> Dict[str, str]:
        info = {
            "platform": platform.system(),
            "release": platform.release(),
            "version": platform.version(),
            "machine": platform.machine(),
            "processor": platform.processor(),
        }
        if self._android:
            try:
                from android import API_VERSION
                info["android_api"] = str(API_VERSION)
                info["android_model"] = self._get_prop("ro.product.model", "Unknown")
                info["android_brand"] = self._get_prop("ro.product.brand", "Unknown")
                info["android_version"] = self._get_prop("ro.build.version.release", "Unknown")
            except Exception:
                pass
        return info

    def _get_prop(self, prop: str, default: str = "Unknown") -> str:
        if not self._android:
            return default
        try:
            from jnius import autoclass
            System = autoclass("android.os.System")
            return System.getProperty(prop, default)
        except Exception:
            return default

    def get_battery(self) -> Dict[str, Any]:
        """Return battery level and charging status (Android only)."""
        if not self._android:
            return {"level": None, "charging": None, "note": "desktop fallback"}
        try:
            from jnius import autoclass
            Context = autoclass("android.content.Context")
            IntentFilter = autoclass("android.content.IntentFilter")
            Intent = autoclass("android.content.Intent")
            BatteryManager = autoclass("android.os.BatteryManager")

            activity = self._activity
            intent = activity.registerReceiver(None, IntentFilter(Intent.ACTION_BATTERY_CHANGED))
            level = intent.getIntExtra(BatteryManager.EXTRA_LEVEL, -1)
            scale = intent.getIntExtra(BatteryManager.EXTRA_SCALE, -1)
            pct = int(level / scale * 100) if scale > 0 else None
            charging = intent.getIntExtra(BatteryManager.EXTRA_STATUS, -1) == BatteryManager.BATTERY_STATUS_CHARGING
            return {"level": pct, "charging": charging}
        except Exception as e:
            return {"error": str(e)}

    # ── SMS ──
    def send_sms(self, number: str, message: str) -> Dict[str, Any]:
        if not self._android:
            return {"sent": False, "error": "SMS only available on Android"}
        try:
            from jnius import autoclass
            PythonActivity = autoclass("org.kivy.android.PythonActivity")
            SmsManager = autoclass("android.telephony.SmsManager")
            manager = SmsManager.getDefault()
            manager.sendTextMessage(number, None, message, None, None)
            return {"sent": True, "to": number}
        except Exception as e:
            return {"sent": False, "error": str(e)}

    # ── Call ──
    def make_call(self, number: str) -> Dict[str, Any]:
        if not self._android:
            return {"calling": False, "error": "Call only available on Android"}
        try:
            from jnius import autoclass
            Intent = autoclass("android.content.Intent")
            Uri = autoclass("android.net.Uri")
            activity = self._activity
            intent = Intent(Intent.ACTION_CALL)
            intent.setData(Uri.parse("tel:" + number))
            activity.startActivity(intent)
            return {"calling": True, "to": number}
        except Exception as e:
            return {"calling": False, "error": str(e)}

    # ── WhatsApp message ──
    def send_whatsapp(self, number: str, message: str) -> Dict[str, Any]:
        """Open WhatsApp chat via intent (requires WhatsApp installed)."""
        if not self._android:
            return {"opened": False, "error": "Android only"}
        try:
            from jnius import autoclass
            Intent = autoclass("android.content.Intent")
            Uri = autoclass("android.net.Uri")
            activity = self._activity
            # Ensure country code prefix if missing
            if not number.startswith("+"):
                number = "+91" + number  # default India; user can change
            url = f"https://wa.me/{number}?text={message.replace(' ', '%20')}"
            intent = Intent(Intent.ACTION_VIEW)
            intent.setData(Uri.parse(url))
            activity.startActivity(intent)
            return {"opened": True, "to": number}
        except Exception as e:
            return {"opened": False, "error": str(e)}

    # ── Clipboard ──
    def set_clipboard(self, text: str) -> Dict[str, Any]:
        if self._android:
            try:
                from jnius import autoclass
                ClipboardManager = autoclass("android.content.ClipboardManager")
                Context = autoclass("android.content.Context")
                ClipData = autoclass("android.content.ClipData")
                activity = self._activity
                cm = activity.getSystemService(Context.CLIPBOARD_SERVICE)
                cd = ClipData.newPlainText("label", text)
                cm.setPrimaryClip(cd)
                return {"copied": True}
            except Exception as e:
                return {"copied": False, "error": str(e)}
        else:
            try:
                import pyperclip
                pyperclip.copy(text)
                return {"copied": True}
            except Exception as e:
                return {"copied": False, "error": str(e)}

    def get_clipboard(self) -> Dict[str, Any]:
        if self._android:
            try:
                from jnius import autoclass
                ClipboardManager = autoclass("android.content.ClipboardManager")
                Context = autoclass("android.content.Context")
                activity = self._activity
                cm = activity.getSystemService(Context.CLIPBOARD_SERVICE)
                clip = cm.getPrimaryClip()
                if clip and clip.getItemCount() > 0:
                    return {"text": str(clip.getItemAt(0).getText())}
                return {"text": ""}
            except Exception as e:
                return {"text": "", "error": str(e)}
        else:
            try:
                import pyperclip
                return {"text": pyperclip.paste()}
            except Exception as e:
                return {"text": "", "error": str(e)}

    # ── Screen / Device state ──
    def get_screen_state(self) -> str:
        if not self._android:
            return "desktop"
        try:
            from jnius import autoclass
            PowerManager = autoclass("android.os.PowerManager")
            activity = self._activity
            pm = activity.getSystemService(Context.POWER_SERVICE) if False else None
            # Simplified: just return status
            return "on"
        except Exception:
            return "unknown"

    def vibrate(self, milliseconds: int = 500) -> Dict[str, Any]:
        if not self._android:
            return {"vibrated": False, "error": "Android only"}
        try:
            from jnius import autoclass
            Vibrator = autoclass("android.os.Vibrator")
            Context = autoclass("android.content.Context")
            activity = self._activity
            vib = activity.getSystemService(Context.VIBRATOR_SERVICE)
            vib.vibrate(milliseconds)
            return {"vibrated": True}
        except Exception as e:
            return {"vibrated": False, "error": str(e)}

    # ── File / Folder ──
    def list_downloads(self) -> Dict[str, Any]:
        path = "/storage/emulated/0/Download"
        try:
            files = os.listdir(path) if os.path.exists(path) else []
            return {"path": path, "files": files[:50]}
        except Exception as e:
            return {"path": path, "files": [], "error": str(e)}

    # ── Toast ──
    def toast(self, message: str) -> None:
        if self._android:
            try:
                from jnius import autoclass
                Toast = autoclass("android.widget.Toast")
                activity = self._activity
                Toast.makeText(activity, message, Toast.LENGTH_SHORT).show()
            except Exception:
                pass
        else:
            print(f"[TOAST] {message}")
