#!/usr/bin/env python3
"""Compile design_tokens.json into synchronized tokens.css, tokens.py, and copy into all 3 standalone skills."""
import json
import shutil
from pathlib import Path

ROOT = Path("/home/antigravity/QTRUNGGG/Skill_video_bd/skills")
SRC_JSON = ROOT / "cool-motion-video" / "tokens" / "design_tokens.json"

def build():
    data = json.loads(SRC_JSON.read_text(encoding="utf-8"))
    light = data["themes"]["academic_light"]
    dark = data["themes"]["luxury_dark"]
    font_stack = data["typography"]["css_stack"]
    r = data["radius"]

    def vars_block(t):
        lines = [
            f"  --font-ui: {font_stack};",
            f"  --radius-card: {r['card_px']}px;",
            f"  --radius-inner: {r['inner_px']}px;",
            f"  --radius-pill: {r['pill_px']}px;",
        ]
        for k, v in t.items():
            if k == "label":
                continue
            css_k = k.replace("_", "-")
            lines.append(f"  --{css_k}: {v};")
        return "\n".join(lines)

    css_text = f"""/* AUTO-GENERATED FROM design_tokens.json — DO NOT EDIT MANUALLY */
/* Nordic Cool Dual-Mode System: Academic Light & Luxury Dark | Inter Unified Font | Zero Warm Colors */

:root,
[data-theme="light"],
[data-theme="academic_light"] {{
{vars_block(light)}
}}

[data-theme="dark"],
[data-theme="luxury_dark"] {{
{vars_block(dark)}
}}

* {{
  box-sizing: border-box;
  margin: 0;
  padding: 0;
}}

html, body {{
  font-family: var(--font-ui);
  font-feature-settings: "cv02", "cv03", "cv04", "cv11";
  -webkit-font-smoothing: antialiased;
  -moz-osx-font-smoothing: grayscale;
  color: var(--ink-primary);
  background-color: var(--canvas);
}}

.tabular {{
  font-variant-numeric: tabular-nums;
}}

/* Layered Depth Surfaces (Zero Horizontal Divider Lines) */
.layer-back {{
  background: var(--surface-back);
  border-radius: var(--radius-card);
  border: 1px solid var(--border-specular);
}}

.layer-mid {{
  background: var(--surface-mid);
  border-radius: var(--radius-card);
  border: 1px solid var(--border-specular);
  box-shadow: 0 12px 32px -12px rgba(11, 18, 32, 0.08);
}}

.layer-front {{
  background: var(--surface-glass);
  backdrop-filter: blur(24px) saturate(155%);
  -webkit-backdrop-filter: blur(24px) saturate(155%);
  border-radius: var(--radius-card);
  border: 1px solid var(--border-specular);
  box-shadow: var(--shadow-card);
}}

.layer-contrast {{
  background: var(--surface-contrast);
  color: var(--ink-on-contrast);
  border-radius: var(--radius-card);
  box-shadow: var(--shadow-float);
}}
"""

    py_text = f'''"""AUTO-GENERATED FROM design_tokens.json — Unified Dual-Mode Cool Palette & Inter Scale for python-pptx."""
from pptx.dml.color import RGBColor

FONT_FAMILY = {data["typography"]["family"]!r}
PPTX_SCALE_PT = {data["typography"]["scale_pptx_16x9_pt"]!r}

THEMES = {{
    "light": {{
        "canvas": "{light["canvas"]}",
        "canvas_alt": "{light["canvas_alt"]}",
        "watermark": "{light["watermark"]}",
        "surface_back": "{light["surface_back"]}",
        "surface_mid": "{light["surface_mid"]}",
        "surface_front": "{light["surface_front"]}",
        "surface_contrast": "{light["surface_contrast"]}",
        "ink_primary": "{light["ink_primary"]}",
        "ink_secondary": "{light["ink_secondary"]}",
        "ink_muted": "{light["ink_muted"]}",
        "ink_on_contrast": "{light["ink_on_contrast"]}",
        "ink_on_contrast_muted": "{light["ink_on_contrast_muted"]}",
        "accent_primary": "{light["accent_primary"]}",
        "accent_secondary": "{light["accent_secondary"]}",
        "accent_cyan": "{light["accent_cyan"]}",
        "accent_mint": "{light["accent_mint"]}",
        "accent_indigo": "{light["accent_indigo"]}",
        "accent_on_contrast": "{light["accent_on_contrast"]}",
        "border": "#DCE6F2",
        "dot_grid": "#CBD5E1",
        "track": "#E2ECF7",
    }},
    "dark": {{
        "canvas": "{dark["canvas"]}",
        "canvas_alt": "{dark["canvas_alt"]}",
        "watermark": "{dark["watermark"]}",
        "surface_back": "{dark["surface_back"]}",
        "surface_mid": "{dark["surface_mid"]}",
        "surface_front": "{dark["surface_front"]}",
        "surface_contrast": "{dark["surface_contrast"]}",
        "ink_primary": "{dark["ink_primary"]}",
        "ink_secondary": "{dark["ink_secondary"]}",
        "ink_muted": "{dark["ink_muted"]}",
        "ink_on_contrast": "{dark["ink_on_contrast"]}",
        "ink_on_contrast_muted": "{dark["ink_on_contrast_muted"]}",
        "accent_primary": "{dark["accent_primary"]}",
        "accent_secondary": "{dark["accent_secondary"]}",
        "accent_cyan": "{dark["accent_cyan"]}",
        "accent_mint": "{dark["accent_mint"]}",
        "accent_indigo": "{dark["accent_indigo"]}",
        "accent_on_contrast": "{dark["accent_on_contrast"]}",
        "border": "#1F2937",
        "dot_grid": "#242F40",
        "track": "#16202E",
    }},
}}

def rgb(hex_str: str) -> RGBColor:
    h = hex_str.lstrip("#")
    return RGBColor(int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))
'''

    targets = [
        ROOT / "cool-motion-video" / "tokens",
        ROOT / "cool-deck-pptx" / "tokens",
        ROOT / "news-press-highlight" / "tokens",
    ]
    for td in targets:
        td.mkdir(parents=True, exist_ok=True)
        if td / "design_tokens.json" != SRC_JSON:
            shutil.copy2(SRC_JSON, td / "design_tokens.json")
        (td / "tokens.css").write_text(css_text, encoding="utf-8")
        (td / "tokens.py").write_text(py_text, encoding="utf-8")
        print(f"Synced tokens -> {td}")

if __name__ == "__main__":
    build()
