"""
RDX Jarvis Android — Main Kivy Application
Jarvis-like AI assistant UI with automation functions and RDX branding.
"""

from __future__ import annotations

from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.floatlayout import FloatLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.textinput import TextInput
from kivy.uix.scrollview import ScrollView
from kivy.uix.popup import Popup
from kivy.uix.image import Image
from kivy.core.window import Window
from kivy.clock import Clock
from kivy.graphics import Color, Rectangle, RoundedRectangle
from kivy.uix.behaviors import ButtonBehavior
from kivy.uix.widget import Widget
from kivy.animation import Animation

from automation import AutomationEngine
from rdxjarvis.service import service
import branding


Window.clearcolor = branding.get_rdx_color("dark")


class RDXButton(Button):
    """Styled button with RDX branding."""
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.background_normal = ""
        self.background_color = branding.get_rdx_color("primary")
        self.color = branding.get_rdx_color("text")
        self.font_size = "16sp"
        self.bold = True
        self.size_hint_y = None
        self.height = "50dp"


class RDXLabel(Label):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.color = branding.get_rdx_color("text")
        self.bold = False


class StatusCard(BoxLayout):
    """A card showing device info / status."""
    def __init__(self, engine: AutomationEngine, **kwargs):
        super().__init__(**kwargs)
        self.orientation = "vertical"
        self.size_hint_y = None
        self.height = "220dp"
        self.padding = "12dp"
        self.spacing = "6dp"

        with self.canvas.before:
            Color(*branding.get_rdx_color("primary"))
            RoundedRectangle(pos=self.pos, size=self.size, radius=[12])
        self.bind(pos=self._update_rect, size=self._update_rect)

        self.title = RDXLabel(text="DEVICE STATUS", font_size="18sp", bold=True, size_hint_y=None, height="30dp")
        self.add_widget(self.title)

        self.info_label = RDXLabel(text="Loading...", font_size="14sp", text_size=(None, None), halign="left", valign="top")
        self.info_label.bind(size=self.info_label.setter("text_size"))
        self.add_widget(self.info_label)

        self.refresh_btn = RDXButton(text="REFRESH", size_hint_y=None, height="36dp")
        self.refresh_btn.bind(on_press=lambda *a: self.refresh(engine))
        self.add_widget(self.refresh_btn)

    def _update_rect(self, *args):
        # Redraw rounded rect background
        self.canvas.before.clear()
        with self.canvas.before:
            Color(*branding.get_rdx_color("primary"))
            RoundedRectangle(pos=self.pos, size=self.size, radius=[12])

    def refresh(self, engine: AutomationEngine):
        info = engine.get_device_info()
        lines = []
        for k, v in info.items():
            lines.append(f"{k}: {v}")
        battery = engine.get_battery()
        if battery.get("level") is not None:
            lines.append(f"Battery: {battery['level']}% {'(Charging)' if battery.get('charging') else ''}")
        self.info_label.text = "\n".join(lines)


class AutomationPanel(BoxLayout):
    """Grid of automation action buttons."""
    def __init__(self, engine: AutomationEngine, **kwargs):
        super().__init__(**kwargs)
        self.orientation = "vertical"
        self.spacing = "8dp"
        self.padding = "8dp"

        header = RDXLabel(text="AUTOMATION", font_size="18sp", bold=True, size_hint_y=None, height="30dp")
        self.add_widget(header)

        grid = GridLayout(cols=2, spacing="8dp", size_hint_y=None)
        grid.bind(minimum_height=grid.setter("height"))

        actions = [
            ("Send SMS", self._do_sms),
            ("Make Call", self._do_call),
            ("WhatsApp", self._do_whatsapp),
            ("Clipboard", self._do_clipboard),
            ("Vibrate", self._do_vibrate),
            ("Downloads", self._do_downloads),
            ("Battery", self._do_battery),
            ("Wake Sound Test", self._do_wake_sound),
            ("Start Background Service", self._do_start_service),
        ]

        for label, callback in actions:
            btn = RDXButton(text=label, size_hint_y=None, height="44dp")
            btn.bind(on_press=callback)
            grid.add_widget(btn)

        self.add_widget(grid)

    def _popup(self, title: str, text: str):
        content = BoxLayout(orientation="vertical", padding="10dp", spacing="10dp")
        content.add_widget(RDXLabel(text=text))
        close = RDXButton(text="OK", size_hint_y=None, height="40dp")
        content.add_widget(close)
        pop = Popup(title=title, content=content, size_hint=(0.85, 0.5), auto_dismiss=False)
        close.bind(on_press=pop.dismiss)
        pop.open()

    def _do_sms(self, *args):
        from kivy.uix.textinput import TextInput
        content = BoxLayout(orientation="vertical", padding="10dp", spacing="8dp")
        content.add_widget(RDXLabel(text="Send SMS", font_size="16sp", bold=True))
        num_in = TextInput(hint_text="Number (e.g. +919876543210)", multiline=False, size_hint_y=None, height="44dp")
        msg_in = TextInput(hint_text="Message", multiline=True, size_hint_y=None, height="100dp")
        content.add_widget(num_in)
        content.add_widget(msg_in)
        btn_box = BoxLayout(size_hint_y=None, height="44dp", spacing="8dp")
        send_btn = RDXButton(text="Send")
        cancel_btn = Button(text="Cancel")
        btn_box.add_widget(send_btn)
        btn_box.add_widget(cancel_btn)
        content.add_widget(btn_box)
        pop = Popup(title="SMS", content=content, size_hint=(0.9, 0.6), auto_dismiss=False)

        def do_send(_):
            res = self.engine.send_sms(num_in.text.strip(), msg_in.text.strip())
            pop.dismiss()
            self._popup("SMS Result", f"Sent: {res.get('sent')}\nError: {res.get('error', '-')}")

        send_btn.bind(on_press=do_send)
        cancel_btn.bind(on_press=pop.dismiss)
        pop.open()

    def _do_call(self, *args):
        from kivy.uix.textinput import TextInput
        content = BoxLayout(orientation="vertical", padding="10dp", spacing="8dp")
        content.add_widget(RDXLabel(text="Make Call", font_size="16sp", bold=True))
        num_in = TextInput(hint_text="Number", multiline=False, size_hint_y=None, height="44dp")
        content.add_widget(num_in)
        btn_box = BoxLayout(size_hint_y=None, height="44dp", spacing="8dp")
        call_btn = RDXButton(text="Call")
        cancel_btn = Button(text="Cancel")
        btn_box.add_widget(call_btn)
        btn_box.add_widget(cancel_btn)
        content.add_widget(btn_box)
        pop = Popup(title="Call", content=content, size_hint=(0.9, 0.4), auto_dismiss=False)

        def do_call(_):
            res = self.engine.make_call(num_in.text.strip())
            pop.dismiss()
            self._popup("Call Result", f"Calling: {res.get('calling')}\nError: {res.get('error', '-')}")

        call_btn.bind(on_press=do_call)
        cancel_btn.bind(on_press=pop.dismiss)
        pop.open()

    def _do_whatsapp(self, *args):
        from kivy.uix.textinput import TextInput
        content = BoxLayout(orientation="vertical", padding="10dp", spacing="8dp")
        content.add_widget(RDXLabel(text="WhatsApp Message", font_size="16sp", bold=True))
        num_in = TextInput(hint_text="Number", multiline=False, size_hint_y=None, height="44dp")
        msg_in = TextInput(hint_text="Message", multiline=False, size_hint_y=None, height="44dp")
        content.add_widget(num_in)
        content.add_widget(msg_in)
        btn_box = BoxLayout(size_hint_y=None, height="44dp", spacing="8dp")
        wa_btn = RDXButton(text="Open WhatsApp")
        cancel_btn = Button(text="Cancel")
        btn_box.add_widget(wa_btn)
        btn_box.add_widget(cancel_btn)
        content.add_widget(btn_box)
        pop = Popup(title="WhatsApp", content=content, size_hint=(0.9, 0.5), auto_dismiss=False)

        def do_wa(_):
            res = self.engine.send_whatsapp(num_in.text.strip(), msg_in.text.strip())
            pop.dismiss()
            self._popup("WhatsApp", f"Opened: {res.get('opened')}\nError: {res.get('error', '-')}")

        wa_btn.bind(on_press=do_wa)
        cancel_btn.bind(on_press=pop.dismiss)
        pop.open()

    def _do_clipboard(self, *args):
        res = self.engine.get_clipboard()
        self._popup("Clipboard", res.get("text", "(empty)"))

    def _do_vibrate(self, *args):
        res = self.engine.vibrate(500)
        self._popup("Vibrate", f"Vibrated: {res.get('vibrated')}")

    def _do_downloads(self, *args):
        res = self.engine.list_downloads()
        files = "\n".join(res.get("files", [])[:20]) or "(empty or error)"
        self._popup("Downloads", f"Path: {res.get('path')}\n\n{files}")

    def _do_battery(self, *args):
        bat = self.engine.get_battery()
        self._popup("Battery", f"Level: {bat.get('level')}%\nCharging: {bat.get('charging')}")

    def _do_wake_sound(self, *args):
        service.play_wake_sound()
        self._popup("Wake Sound", "Wake beep played.")

    def _do_start_service(self, *args):
        try:
            service.start_foreground()
            service.start_listening(on_wake_callback=_on_wake)
            self._popup("Background Service", "Started!\nNow listening for voice even when screen is locked.")
        except Exception as e:
            self._popup("Service Error", str(e))


def _on_wake():
    """Called when voice/wake detected in background."""
    print("[RDXJarvis] WAKE — playing sound")
    service.play_wake_sound()
    service.vibrate(300)


class JarvisUI(FloatLayout):
    def __init__(self, engine: AutomationEngine, **kwargs):
        super().__init__(**kwargs)
        self.engine = engine

        # Background
        with self.canvas.before:
            Color(*branding.get_rdx_color("dark"))
            self.bg_rect = Rectangle(size=self.size, pos=self.pos)
        self.bind(size=self._update_bg, pos=self._update_bg)

        # Main vertical layout
        main = BoxLayout(orientation="vertical", spacing="8dp", padding="10dp")

        # ── Header ──
        header = BoxLayout(orientation="horizontal", size_hint_y=None, height="60dp")
        logo_label = RDXLabel(text="RDX", font_size="32sp", bold=True, size_hint_x=None, width="80dp")
        title_label = RDXLabel(text="JARVIS", font_size="26sp", bold=True)
        header.add_widget(logo_label)
        header.add_widget(title_label)
        main.add_widget(header)

        # ── Status Card ──
        self.status_card = StatusCard(engine)
        main.add_widget(self.status_card)

        # ── Automation Panel (scrollable) ──
        scroll = ScrollView(size_hint=(1, 1))
        scroll.add_widget(AutomationPanel(engine))
        main.add_widget(scroll)

        self.add_widget(main)

        # ── Watermark (bottom right) ──
        wm = Label(
            text=branding.RDX_WATERMARK,
            font_size="12sp",
            color=branding.get_rdx_color("watermark"),
            size_hint=(None, None),
            size=("200dp", "20dp"),
            pos_hint={"right": 0.98, "y": 0.02},
            halign="right",
        )
        self.add_widget(wm)

        # RDX Logo text small near watermark
        logo_wm = Label(
            text="◆ RDX ◆",
            font_size="14sp",
            color=branding.get_rdx_color("accent"),
            size_hint=(None, None),
            size=("80dp", "20dp"),
            pos_hint={"x": 0.02, "y": 0.02},
        )
        self.add_widget(logo_wm)

        # Refresh status after 1 sec
        Clock.schedule_once(lambda dt: self.status_card.refresh(engine), 1)

    def _update_bg(self, *args):
        self.bg_rect.size = self.size
        self.bg_rect.pos = self.pos


class RDXJarvisApp(App):
    title = "RDX Jarvis"

    def build(self):
        engine = AutomationEngine()
        return JarvisUI(engine)


if __name__ == "__main__":
    RDXJarvisApp().run()
