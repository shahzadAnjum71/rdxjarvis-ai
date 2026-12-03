"""
RDX Jarvis Android — Branding & Watermark module
Made by RDX
"""

from kivy.utils import get_color_from_hex

# ── RDX Brand Colors ──
RDX_PRIMARY = "#0065ff"      # Jarvis blue from original project
RDX_DARK = "#0a0a0a"         # Deep black
RDX_ACCENT = "#00d4ff"       # Cyan accent
RDX_TEXT = "#ffffff"         # White text
RDX_WM_COLOR = "#ffffff88"   # Semi-transparent white for watermark

# ── RDX Logo SVG (simple, scalable) ──
RDX_LOGO_SVG = '''
<svg width="200" height="200" viewBox="0 0 200 200" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <linearGradient id="rdxGrad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" style="stop-color:#0065ff;stop-opacity:1" />
      <stop offset="100%" style="stop-color:#00d4ff;stop-opacity:1" />
    </linearGradient>
  </defs>
  <!-- RDX shield -->
  <path d="M100,20 L180,90 L180,160 L100,190 L20,160 L20,90 Z" 
        fill="url(#rdxGrad)" stroke="#ffffff" stroke-width="3"/>
  <!-- RDX text -->
  <text x="100" y="130" font-family="Arial" font-size="24" font-weight="bold" 
        fill="#ffffff" text-anchor="middle">RDX</text>
  <!-- Circuit lines -->
  <path d="M50,120 L50,140 L70,140 L70,160 L90,160" fill="none" stroke="#ffffff" stroke-width="2"/>
  <path d="M150,120 L150,140 L130,140 L130,160 L110,160" fill="none" stroke="#ffffff" stroke-width="2"/>
</svg>
'''

# ── Watermark text ──
RDX_WATERMARK = "Made by RDX"
RDX_APP_TITLE = "RDX Jarvis"
RDX_SUBTITLE = "AI Assistant • Automation • Voice"

def get_rdx_color(name):
    """Return a Kivy color tuple for a named RDX color."""
    hex_map = {
        "primary": RDX_PRIMARY,
        "dark": RDX_DARK,
        "accent": RDX_ACCENT,
        "text": RDX_TEXT,
        "watermark": RDX_WM_COLOR,
    }
    return get_color_from_hex(hex_map.get(name, RDX_PRIMARY))
