"""AUTO-GENERATED FROM design_tokens.json — Unified Dual-Mode Cool Palette & Inter Scale for python-pptx."""
from pptx.dml.color import RGBColor

FONT_FAMILY = 'Inter'
PPTX_SCALE_PT = {'eyebrow': 10, 'hero_title': 42, 'section_title': 28, 'card_title': 16, 'big_stat': 68, 'body': 13, 'caption': 10}

THEMES = {
    "light": {
        "canvas": "#F9FBFD",
        "canvas_alt": "#EEF4FB",
        "watermark": "#E6EFFA",
        "surface_back": "#E5EEF9",
        "surface_mid": "#F1F6FC",
        "surface_front": "#FFFFFF",
        "surface_contrast": "#0B1220",
        "ink_primary": "#09111F",
        "ink_secondary": "#334155",
        "ink_muted": "#6B7C93",
        "ink_on_contrast": "#F8FAFC",
        "ink_on_contrast_muted": "#94A3B8",
        "accent_primary": "#1D4ED8",
        "accent_secondary": "#0284C7",
        "accent_cyan": "#0EA5E9",
        "accent_mint": "#0D9488",
        "accent_indigo": "#4F46E5",
        "accent_on_contrast": "#5EEAD4",
        "border": "#DCE6F2",
        "dot_grid": "#CBD5E1",
        "track": "#E2ECF7",
    },
    "dark": {
        "canvas": "#06080B",
        "canvas_alt": "#0B0F16",
        "watermark": "#0F1520",
        "surface_back": "#0B0F16",
        "surface_mid": "#101620",
        "surface_front": "#141C29",
        "surface_contrast": "#111824",
        "ink_primary": "#F4F7FB",
        "ink_secondary": "#B6C2D2",
        "ink_muted": "#6C7D95",
        "ink_on_contrast": "#F4F7FB",
        "ink_on_contrast_muted": "#8FA0B8",
        "accent_primary": "#5EEAD4",
        "accent_secondary": "#38BDF8",
        "accent_cyan": "#7DD3FC",
        "accent_mint": "#2DD4BF",
        "accent_indigo": "#818CF8",
        "accent_on_contrast": "#5EEAD4",
        "border": "#1F2937",
        "dot_grid": "#242F40",
        "track": "#16202E",
    },
}

def rgb(hex_str: str) -> RGBColor:
    h = hex_str.lstrip("#")
    return RGBColor(int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))
