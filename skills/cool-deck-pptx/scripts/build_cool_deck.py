#!/usr/bin/env python3
"""Build 100% Native Editable 16:9 Cool Deck PowerPoint (.pptx) in Academic Light or Luxury Dark.

v2 Cardless Open-Canvas Editorial Architecture:
- ZERO card spam: NO background boxes/cards wrapping slide info, lists, insights, or charts!
- Single unified font: Inter (calibrated 1920x1080 -> 13.333x7.5 in)
- Strict Zero Warm Colors: Academic Light (#F9FBFD + Sapphire/Cerulean/Teal) & True Obsidian Luxury Dark (#06080B + Luminous Mint-Cyan #5EEAD4 / Ice Cyan #38BDF8)
- Zero horizontal divider lines & zero boxy KPI squares
- Signature editorial craft: giant faint watermark typography, subtle geometric corner facets,
  full-bleed open-canvas spline chart with dot-matrix grid & laser crosshair, floating concentric
  radial arc rings, open dumbbell trajectories, and open ascending milestone roadmap
- Auto-playing smooth OOXML <p:timing> animations + Fade transitions (1-click Morph ready)
"""
import argparse
import math
import sys
from pathlib import Path
from lxml import etree
from pptx import Presentation
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.util import Inches, Pt

SCRIPT_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPT_DIR.parent / "tokens"))
from tokens import FONT_FAMILY, THEMES, rgb  # noqa: E402

SLIDE_W = 13.333333
SLIDE_H = 7.5
NS_P = "http://schemas.openxmlformats.org/presentationml/2006/main"
NS_A = "http://schemas.openxmlformats.org/drawingml/2006/main"


def px_x(px: float):
    return Inches(px / 1920.0 * SLIDE_W)


def px_y(px: float):
    return Inches(px / 1080.0 * SLIDE_H)


def set_alpha_fill(shape, hex_color: str, alpha_pct: int = 100):
    shape.fill.solid()
    shape.fill.fore_color.rgb = rgb(hex_color)
    if alpha_pct < 100:
        srgb = shape._element.spPr.find(f".//{{{NS_A}}}srgbClr")
        if srgb is not None:
            al = etree.SubElement(srgb, f"{{{NS_A}}}alpha")
            al.set("val", str(alpha_pct * 1000))


def set_line(shape, hex_color: str | None, width_pt: float = 1.0, alpha_pct: int = 100):
    if hex_color is None:
        shape.line.fill.background()
        return
    shape.line.color.rgb = rgb(hex_color)
    shape.line.width = Pt(width_pt)
    if alpha_pct < 100:
        ln = shape._element.spPr.find(f"{{{NS_A}}}ln")
        srgb = ln.find(f".//{{{NS_A}}}srgbClr") if ln is not None else None
        if srgb is not None:
            al = etree.SubElement(srgb, f"{{{NS_A}}}alpha")
            al.set("val", str(alpha_pct * 1000))


def add_textbox(slide, x, y, w, h, text, size_pt, color_hex, bold=False, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP, line_spacing=1.22, letter_spacing=0):
    tb = slide.shapes.add_textbox(px_x(x), px_y(y), px_x(w), px_y(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = anchor
    for idx, line in enumerate(text.split("\n")):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.alignment = align
        p.line_spacing = line_spacing
        r = p.add_run()
        r.text = line
        r.font.name = FONT_FAMILY
        r.font.size = Pt(size_pt)
        r.font.bold = bold
        r.font.color.rgb = rgb(color_hex)
        if letter_spacing:
            r._r.get_or_add_rPr().set("spc", str(int(letter_spacing * 100)))
    return tb


def add_rich_heading(slide, x, y, w, h, runs, size_pt, line_spacing=1.10, align=PP_ALIGN.LEFT):
    """runs = list of (text, color_hex, bold)"""
    tb = slide.shapes.add_textbox(px_x(x), px_y(y), px_x(w), px_y(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    p = tf.paragraphs[0]
    p.alignment = align
    p.line_spacing = line_spacing
    for txt, col, bld in runs:
        r = p.add_run()
        r.text = txt
        r.font.name = FONT_FAMILY
        r.font.size = Pt(size_pt)
        r.font.bold = bld
        r.font.color.rgb = rgb(col)
    return tb


def add_circle(slide, cx, cy, r_px, fill_hex, border_hex=None, border_pt=0, fill_alpha=100):
    sh = slide.shapes.add_shape(MSO_SHAPE.OVAL, px_x(cx - r_px), px_y(cy - r_px), px_x(r_px * 2), px_y(r_px * 2))
    set_alpha_fill(sh, fill_hex, fill_alpha)
    set_line(sh, border_hex, width_pt=border_pt)
    return sh


def add_rect(slide, x, y, w, h, fill_hex, fill_alpha=100, radius=0.0, border_hex=None, border_alpha=100):
    kind = MSO_SHAPE.ROUNDED_RECTANGLE if radius > 0 else MSO_SHAPE.RECTANGLE
    sh = slide.shapes.add_shape(kind, px_x(x), px_y(y), px_x(w), px_y(h))
    if radius > 0:
        sh.adjustments[0] = radius
    set_alpha_fill(sh, fill_hex, fill_alpha)
    set_line(sh, border_hex, width_pt=0.8, alpha_pct=border_alpha)
    return sh


def add_polygon(slide, pts, fill_hex, fill_alpha=100):
    fb = slide.shapes.build_freeform(px_x(pts[0][0]), px_y(pts[0][1]))
    fb.add_line_segments([(px_x(x), px_y(y)) for x, y in pts[1:]], close=True)
    sh = fb.convert_to_shape()
    set_alpha_fill(sh, fill_hex, fill_alpha)
    set_line(sh, None)
    return sh


def add_eyebrow(slide, x, y, text, dot_hex, text_hex):
    """Minimal open editorial eyebrow: tiny glowing dot + tracked uppercase text (ZERO box/pill spam!)."""
    add_circle(slide, x + 5, y + 13, 5, dot_hex)
    return add_textbox(slide, x + 22, y, 720, 28, text, size_pt=9.5, color_hex=text_hex, bold=True, letter_spacing=1.1)


def set_editorial_canvas(slide, T, theme_name: str, variant: int = 1):
    """Open-canvas background with subtle cool geometric facets & atmospheric spotlight (ZERO card clutter!)."""
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = rgb(T["canvas"])
    is_dark = theme_name == "dark"

    if is_dark:
        # True Obsidian depth: subtle asymmetric cool atmospheric radial light + ultra-faint facet
        if variant % 2 == 1:
            add_circle(slide, 1620, 180, 560, T["accent_secondary"], fill_alpha=6)
            add_circle(slide, 220, 960, 480, T["accent_primary"], fill_alpha=5)
        else:
            add_circle(slide, 300, 220, 520, T["accent_primary"], fill_alpha=5)
            add_circle(slide, 1680, 880, 560, T["accent_secondary"], fill_alpha=6)
        # Subtle geometric architectural corner facet
        add_polygon(slide, [(1640, 0), (1920, 0), (1920, 260)], T["accent_secondary"], fill_alpha=6)
        add_polygon(slide, [(0, 860), (240, 1080), (0, 1080)], T["accent_primary"], fill_alpha=5)
    else:
        # Academic Light open gallery canvas: clean geometric corner facets (inspired by modern editorial decks, cool tones only!)
        if variant % 2 == 1:
            add_polygon(slide, [(1580, 0), (1920, 0), (1920, 310)], T["accent_cyan"], fill_alpha=12)
            add_polygon(slide, [(1720, 0), (1920, 0), (1920, 190)], T["accent_primary"], fill_alpha=8)
            add_polygon(slide, [(0, 840), (260, 1080), (0, 1080)], T["accent_mint"], fill_alpha=10)
        else:
            add_polygon(slide, [(0, 0), (250, 0), (0, 230)], T["accent_cyan"], fill_alpha=11)
            add_polygon(slide, [(1650, 1080), (1920, 820), (1920, 1080)], T["accent_primary"], fill_alpha=9)


def add_dot_matrix(slide, x0, y0, x1, y1, cols, rows, dot_hex, alpha=45):
    """Subtle Dribbble/Linear-style dot-matrix grid for open-canvas charts (zero heavy gridlines!)."""
    dx = (x1 - x0) / max(1, cols - 1)
    dy = (y1 - y0) / max(1, rows - 1)
    for r in range(rows):
        for c in range(cols):
            add_circle(slide, x0 + c * dx, y0 + r * dy, 2.0, dot_hex, fill_alpha=alpha)


def catmull_rom_points(pts, samples_per_seg=18):
    out = []
    n = len(pts)
    for i in range(n - 1):
        p0 = pts[max(0, i - 1)]
        p1 = pts[i]
        p2 = pts[i + 1]
        p3 = pts[min(n - 1, i + 2)]
        for s in range(samples_per_seg):
            t = s / samples_per_seg
            t2 = t * t
            t3 = t2 * t
            x = 0.5 * ((2 * p1[0]) + (-p0[0] + p2[0]) * t + (2 * p0[0] - 5 * p1[0] + 4 * p2[0] - p3[0]) * t2 + (-p0[0] + 3 * p1[0] - 3 * p2[0] + p3[0]) * t3)
            y = 0.5 * ((2 * p1[1]) + (-p0[1] + p2[1]) * t + (2 * p0[1] - 5 * p1[1] + 4 * p2[1] - p3[1]) * t2 + (-p0[1] + 3 * p1[1] - 3 * p2[1] + p3[1]) * t3)
            out.append((x, y))
    out.append(pts[-1])
    return out


def add_vector_spline_area(slide, control_pts, base_y, stroke_hex, fill_hex, is_dark=False, stroke_pt=3.2):
    """100% Native Editable Vector Spline with layered translucent gradient feel + optional dark-mode optical glow."""
    smooth = catmull_rom_points(control_pts, samples_per_seg=18)

    # Layered smooth vertical fade area (3 nested translucent polygons create genuine smooth gradient fade in LibreOffice + PPT!)
    layers = [(base_y, 7 if is_dark else 9), (base_y - (base_y - min(y for _, y in smooth)) * 0.32, 8 if is_dark else 9)]
    for by, al in layers:
        clipped = [(x, min(y, by)) for x, y in smooth]
        fb = slide.shapes.build_freeform(px_x(clipped[0][0]), px_y(by))
        fb.add_line_segments([(px_x(x), px_y(y)) for x, y in clipped] + [(px_x(clipped[-1][0]), px_y(by))], close=True)
        area_sh = fb.convert_to_shape()
        set_alpha_fill(area_sh, fill_hex, al)
        set_line(area_sh, None)

    def make_ribbon(half_px, color, alpha):
        upper, lower = [], []
        for i, (x, y) in enumerate(smooth):
            nx_p = smooth[min(len(smooth) - 1, i + 1)]
            pr_p = smooth[max(0, i - 1)]
            dx, dy = nx_p[0] - pr_p[0], nx_p[1] - pr_p[1]
            mag = math.hypot(dx, dy) or 1.0
            nx, ny = -dy / mag, dx / mag
            upper.append((x + nx * half_px, y + ny * half_px))
            lower.append((x - nx * half_px, y - ny * half_px))
        ribbon_pts = upper + list(reversed(lower))
        fb2 = slide.shapes.build_freeform(px_x(ribbon_pts[0][0]), px_y(ribbon_pts[0][1]))
        fb2.add_line_segments([(px_x(x), px_y(y)) for x, y in ribbon_pts[1:]], close=True)
        sh = fb2.convert_to_shape()
        set_alpha_fill(sh, color, alpha)
        set_line(sh, None)
        return sh

    if is_dark:
        # Soft luminous glow halo behind the razor-sharp stroke
        make_ribbon(stroke_pt * 2.8, stroke_hex, 16)
    line_sh = make_ribbon(stroke_pt * 0.92, stroke_hex, 100)
    return line_sh


def add_vector_arc_ring(slide, cx, cy, r_outer, r_inner, frac, color_hex, alpha=100, steps=96):
    start_deg = -90.0
    sweep = max(0.01, min(0.999, frac)) * 360.0
    n = max(12, int(steps * frac))
    outer_pts, inner_pts = [], []
    for i in range(n + 1):
        ang = math.radians(start_deg + sweep * (i / n))
        outer_pts.append((cx + r_outer * math.cos(ang), cy + r_outer * math.sin(ang)))
        inner_pts.append((cx + r_inner * math.cos(ang), cy + r_inner * math.sin(ang)))
    pts = outer_pts + list(reversed(inner_pts))
    fb = slide.shapes.build_freeform(px_x(pts[0][0]), px_y(pts[0][1]))
    fb.add_line_segments([(px_x(x), px_y(y)) for x, y in pts[1:]], close=True)
    sh = fb.convert_to_shape()
    set_alpha_fill(sh, color_hex, alpha)
    set_line(sh, None)
    if frac < 0.99:
        r_cap = (r_outer - r_inner) / 2.0
        r_mid = (r_outer + r_inner) / 2.0
        for deg in (start_deg, start_deg + sweep):
            ang = math.radians(deg)
            add_circle(slide, cx + r_mid * math.cos(ang), cy + r_mid * math.sin(ang), r_cap, color_hex, fill_alpha=alpha)
    return sh


def add_fade_transition(slide):
    sld = slide._element
    old = sld.find(f"{{{NS_P}}}transition")
    if old is not None:
        sld.remove(old)
    tr = etree.SubElement(sld, f"{{{NS_P}}}transition")
    tr.set("spd", "med")
    etree.SubElement(tr, f"{{{NS_P}}}fade")


def attach_smooth_entrance(slide, anim_items):
    if not anim_items:
        return
    sld = slide._element
    old = sld.find(f"{{{NS_P}}}timing")
    if old is not None:
        sld.remove(old)

    timing = etree.SubElement(sld, f"{{{NS_P}}}timing")
    tnLst = etree.SubElement(timing, f"{{{NS_P}}}tnLst")
    root_par = etree.SubElement(tnLst, f"{{{NS_P}}}par")
    root_cTn = etree.SubElement(root_par, f"{{{NS_P}}}cTn", id="1", dur="indefinite", restart="never", nodeType="tmRoot")
    root_child = etree.SubElement(root_cTn, f"{{{NS_P}}}childTnLst")

    seq = etree.SubElement(root_child, f"{{{NS_P}}}seq", concurrent="1", nextAc="seek")
    seq_cTn = etree.SubElement(seq, f"{{{NS_P}}}cTn", id="2", dur="indefinite", nodeType="mainSeq")
    seq_child = etree.SubElement(seq_cTn, f"{{{NS_P}}}childTnLst")

    group_par = etree.SubElement(seq_child, f"{{{NS_P}}}par")
    group_cTn = etree.SubElement(group_par, f"{{{NS_P}}}cTn", id="3", fill="hold")
    st_lst = etree.SubElement(group_cTn, f"{{{NS_P}}}stCondLst")
    etree.SubElement(st_lst, f"{{{NS_P}}}cond", delay="0")
    group_child = etree.SubElement(group_cTn, f"{{{NS_P}}}childTnLst")

    nid = 4
    for sp_id, delay_ms, dur_ms, kind in anim_items:
        outer = etree.SubElement(group_child, f"{{{NS_P}}}par")
        o_cTn = etree.SubElement(outer, f"{{{NS_P}}}cTn", id=str(nid), fill="hold")
        nid += 1
        st = etree.SubElement(o_cTn, f"{{{NS_P}}}stCondLst")
        etree.SubElement(st, f"{{{NS_P}}}cond", delay=str(delay_ms))
        o_child = etree.SubElement(o_cTn, f"{{{NS_P}}}childTnLst")

        eff = etree.SubElement(o_child, f"{{{NS_P}}}par")
        preset_id = "22" if kind == "wipe" else "10"
        preset_sub = "8" if kind == "wipe" else "0"
        e_cTn = etree.SubElement(
            eff, f"{{{NS_P}}}cTn", id=str(nid), presetID=preset_id, presetClass="entr",
            presetSubtype=preset_sub, fill="hold", nodeType="withEffect", decel="100000"
        )
        nid += 1
        est = etree.SubElement(e_cTn, f"{{{NS_P}}}stCondLst")
        etree.SubElement(est, f"{{{NS_P}}}cond", delay="0")
        e_child = etree.SubElement(e_cTn, f"{{{NS_P}}}childTnLst")

        set_el = etree.SubElement(e_child, f"{{{NS_P}}}set")
        cb = etree.SubElement(set_el, f"{{{NS_P}}}cBhvr")
        scTn = etree.SubElement(cb, f"{{{NS_P}}}cTn", id=str(nid), dur="1", fill="hold")
        nid += 1
        sst = etree.SubElement(scTn, f"{{{NS_P}}}stCondLst")
        etree.SubElement(sst, f"{{{NS_P}}}cond", delay="0")
        tgt = etree.SubElement(cb, f"{{{NS_P}}}tgtEl")
        etree.SubElement(tgt, f"{{{NS_P}}}spTgt", spid=str(sp_id))
        attr = etree.SubElement(cb, f"{{{NS_P}}}attrNameLst")
        etree.SubElement(attr, f"{{{NS_P}}}attrName").text = "style.visibility"
        to = etree.SubElement(set_el, f"{{{NS_P}}}to")
        etree.SubElement(to, f"{{{NS_P}}}strVal", val="visible")

        anim_eff = etree.SubElement(e_child, f"{{{NS_P}}}animEffect", transition="in", filter="wipe(right)" if kind == "wipe" else "fade")
        acb = etree.SubElement(anim_eff, f"{{{NS_P}}}cBhvr")
        etree.SubElement(acb, f"{{{NS_P}}}cTn", id=str(nid), dur=str(dur_ms), decel="100000")
        nid += 1
        atgt = etree.SubElement(acb, f"{{{NS_P}}}tgtEl")
        etree.SubElement(atgt, f"{{{NS_P}}}spTgt", spid=str(sp_id))


def build_deck(theme_name: str, out_path: Path):
    T = THEMES[theme_name]
    is_dark = theme_name == "dark"
    line_primary = T["accent_primary"]
    line_secondary = T["accent_secondary"]

    prs = Presentation()
    prs.slide_width = Inches(SLIDE_W)
    prs.slide_height = Inches(SLIDE_H)
    blank = prs.slide_layouts[6]

    # =========================================================================
    # SLIDE 1: CARDLESS EDITORIAL HERO + ARCHITECTURAL WATERMARK + OPEN CURVE
    # (Zero background boxes! Pure FlashSlide-level typography + open spline)
    # =========================================================================
    s1 = prs.slides.add_slide(blank)
    set_editorial_canvas(s1, T, theme_name, variant=1)
    add_fade_transition(s1)

    # Oversized single-line faint editorial watermark floating behind foreground typography
    add_textbox(s1, 96, 265, 1800, 340, "ASEAN", size_pt=225, color_hex=T["watermark"], bold=True, letter_spacing=-3.0)

    eb1 = add_eyebrow(s1, 112, 84, "BÁO CÁO VĨ MÔ · HẠ TẦNG CÔNG NGHỆ 2026", line_primary, line_primary)
    add_textbox(s1, 1660, 84, 150, 28, "01 / 05", size_pt=9.5, color_hex=T["ink_muted"], align=PP_ALIGN.RIGHT)

    h1 = add_rich_heading(
        s1, 112, 178, 1020, 330,
        [
            ("Dòng vốn công nghệ\nđang dịch chuyển về\n", T["ink_primary"], False),
            ("Đông Nam Á", line_primary, True),
        ],
        size_pt=45, line_spacing=1.08,
    )
    add_textbox(
        s1, 112, 526, 860, 100,
        "Hạ tầng trung tâm dữ liệu AI, tuyến cáp quang biển mới và chuỗi đóng gói bán dẫn đang tái định hình bản đồ đầu tư toàn khu vực.",
        size_pt=13.5, color_hex=T["ink_secondary"], line_spacing=1.48,
    )

    # Right side: Monumental open-canvas statistic floating freely (ZERO card box!)
    add_rect(s1, 1210, 224, 4, 264, line_primary, fill_alpha=85)
    add_textbox(s1, 1246, 220, 560, 28, "VỐN CAM KẾT HẠ TẦNG AI & CHIP", size_pt=9.5, color_hex=T["ink_muted"], bold=True, letter_spacing=1.0)
    tb_stat = s1.shapes.add_textbox(px_x(1244), px_y(258), px_x(620), px_y(136))
    tf_s = tb_stat.text_frame
    tf_s.word_wrap = False
    tf_s.margin_left = tf_s.margin_right = tf_s.margin_top = tf_s.margin_bottom = 0
    ps = tf_s.paragraphs[0]
    r_num = ps.add_run()
    r_num.text = "31.8"
    r_num.font.name = FONT_FAMILY
    r_num.font.size = Pt(64)
    r_num.font.bold = False
    r_num.font.color.rgb = rgb(T["ink_primary"])
    r_unit = ps.add_run()
    r_unit.text = "  tỷ USD"
    r_unit.font.name = FONT_FAMILY
    r_unit.font.size = Pt(28)
    r_unit.font.bold = True
    r_unit.font.color.rgb = rgb(line_primary)
    stat1 = tb_stat
    add_rich_heading(
        s1, 1246, 404, 560, 44,
        [("+48.6%", T["accent_mint"], True), ("  tăng trưởng trong 24 tháng qua", T["ink_secondary"], False)],
        size_pt=13.0,
    )
    add_textbox(s1, 1246, 456, 560, 38, "Tâm điểm: Việt Nam · Malaysia · Singapore", size_pt=11.5, color_hex=T["ink_muted"])

    # Full-width open ambient trajectory sweeping cleanly across the lower canvas
    s1_line = add_vector_spline_area(
        s1,
        [(112, 916), (420, 898), (740, 864), (1080, 804), (1440, 720), (1808, 658)],
        base_y=956, stroke_hex=line_primary, fill_hex=line_secondary, is_dark=is_dark, stroke_pt=3.4,
    )
    add_circle(s1, 1808, 658, 22, line_primary, fill_alpha=24)
    add_circle(s1, 1808, 658, 9, T["ink_primary"] if is_dark else line_primary, border_hex=line_primary if is_dark else T["canvas"], border_pt=2.5)

    add_textbox(s1, 112, 996, 520, 28, "Nordic Cool Editorial · Unified Inter", size_pt=9.5, color_hex=T["ink_muted"])
    attach_smooth_entrance(s1, [(eb1.shape_id, 60, 360, "fade"), (h1.shape_id, 130, 480, "fade"), (stat1.shape_id, 280, 480, "fade"), (s1_line.shape_id, 420, 680, "wipe")])

    # =========================================================================
    # SLIDE 2: FULL-BLEED OPEN-CANVAS SPLINE CHART (Dribbble Dark-Line Craft!)
    # ZERO chart card box! Dot-matrix grid + glowing spline + vertical laser beam
    # =========================================================================
    s2 = prs.slides.add_slide(blank)
    set_editorial_canvas(s2, T, theme_name, variant=2)
    add_fade_transition(s2)

    add_eyebrow(s2, 112, 74, "XU HƯỚNG GIẢI NGÂN · 2021 — 2026", line_primary, line_primary)
    add_textbox(s2, 1660, 74, 150, 28, "02 / 05", size_pt=9.5, color_hex=T["ink_muted"], align=PP_ALIGN.RIGHT)
    s2_h = add_textbox(s2, 112, 116, 1180, 56, "Tốc độ giải ngân bứt phá mạnh sau mốc 2024", size_pt=25, color_hex=T["ink_primary"], bold=True)
    add_textbox(
        s2, 112, 184, 1080, 48,
        "Hạ tầng trung tâm dữ liệu AI và đóng gói bán dẫn chiếm tới 62% tổng lượng vốn giải ngân mới.",
        size_pt=12.5, color_hex=T["ink_secondary"],
    )

    # Top-right open hero summary number (generous clearance, zero overlap!)
    add_textbox(s2, 1340, 102, 468, 76, "$31.8B", size_pt=38, color_hex=T["ink_primary"], bold=True, align=PP_ALIGN.RIGHT)
    add_textbox(s2, 1340, 204, 468, 30, "+48.6% so với chu kỳ 2021–2023", size_pt=11.0, color_hex=T["accent_mint"], bold=True, align=PP_ALIGN.RIGHT)

    # Open-canvas subtle dot-matrix grid (ZERO box container, ZERO ugly horizontal gridlines!)
    add_dot_matrix(s2, 188, 316, 1780, 860, cols=15, rows=6, dot_hex=T["dot_grid"], alpha=55 if is_dark else 75)

    for yl, txt in [(308, "$35B"), (488, "$25B"), (668, "$15B"), (848, "$5B")]:
        add_textbox(s2, 82, yl, 82, 26, txt, size_pt=10.0, color_hex=T["ink_muted"], align=PP_ALIGN.RIGHT)

    pts = [(220, 810), (528, 774), (836, 708), (1144, 622), (1452, 470), (1750, 358)]
    years = ["2021", "2022", "2023", "2024", "2025", "2026"]
    vals = ["11.2", "13.4", "16.8", "21.4", "26.9", "31.8"]

    # Signature vertical laser beam at peak node 2026
    add_rect(s2, 1749, 296, 3, 578, line_primary, fill_alpha=42 if is_dark else 26)
    add_rect(s2, 1744, 358, 13, 516, line_primary, fill_alpha=11 if is_dark else 8)

    s2_line = add_vector_spline_area(s2, pts, base_y=874, stroke_hex=line_primary, fill_hex=line_primary, is_dark=is_dark, stroke_pt=3.6)

    for idx, ((px, py), yr, vl) in enumerate(zip(pts, years, vals)):
        is_last = idx == len(pts) - 1
        if is_last:
            add_circle(s2, px, py, 26, line_primary, fill_alpha=24)
            add_circle(s2, px, py, 11, "#FFFFFF" if is_dark else line_primary, border_hex=line_primary if is_dark else "#FFFFFF", border_pt=2.8)
        else:
            add_circle(s2, px, py, 6.5, T["canvas"], border_hex=line_secondary, border_pt=2.2)
            add_textbox(s2, px - 46, py - 42, 92, 26, vl, size_pt=10.5, color_hex=T["ink_muted"], bold=True, align=PP_ALIGN.CENTER)
        add_textbox(s2, px - 52, 898, 104, 30, yr, size_pt=11.0, color_hex=line_primary if is_last else T["ink_muted"], bold=is_last, align=PP_ALIGN.CENTER)

    # ONE tiny minimal dark-glass callout chip pinned right beside the 2026 node
    tip = add_rect(s2, 1384, 306, 336, 98, T["surface_contrast"] if is_dark else T["surface_front"], fill_alpha=94, radius=0.14, border_hex=T["border"], border_alpha=70)
    add_textbox(s2, 1412, 322, 280, 24, "MỐC GIẢI NGÂN 2026", size_pt=9.0, color_hex=T["ink_muted"], bold=True, letter_spacing=0.6)
    add_rich_heading(
        s2, 1412, 352, 290, 38,
        [("31.8 tỷ USD", T["ink_primary"], True), ("  +48.6%", T["accent_mint"], True)],
        size_pt=13.5,
    )

    add_textbox(s2, 112, 996, 620, 28, "Nguồn: ASEAN Tech Infrastructure Tracker 2026", size_pt=9.5, color_hex=T["ink_muted"])
    attach_smooth_entrance(s2, [(s2_h.shape_id, 60, 400, "fade"), (s2_line.shape_id, 220, 680, "wipe"), (tip.shape_id, 640, 420, "fade")])

    # =========================================================================
    # SLIDE 3: OPEN CONCENTRIC RADIAL ARCS + CARDLESS TYPOGRAPHIC HIERARCHY
    # ZERO cards! Pure floating rings + vertical accent ticks + crisp data copy
    # =========================================================================
    s3 = prs.slides.add_slide(blank)
    set_editorial_canvas(s3, T, theme_name, variant=3)
    add_fade_transition(s3)

    add_textbox(s3, 120, 270, 760, 480, "78", size_pt=240, color_hex=T["watermark"], bold=True, letter_spacing=-4.0)

    add_eyebrow(s3, 112, 74, "CƠ CẤU TỶ TRỌNG · PHÂN TẦNG GIÁ TRỊ", T["accent_mint"], T["accent_mint"])
    add_textbox(s3, 1660, 74, 150, 28, "03 / 05", size_pt=9.5, color_hex=T["ink_muted"], align=PP_ALIGN.RIGHT)
    s3_h = add_textbox(s3, 112, 116, 1500, 60, "Phân bổ nguồn vốn theo ba trụ cột hạ tầng lõi", size_pt=26, color_hex=T["ink_primary"], bold=True)

    # Left: Oversized open-canvas radial arc rings (NO enclosing card!)
    cx, cy = 486, 588
    rings = [
        (264, 236, 0.784, line_primary, "78.4%", "Hạ tầng đám mây & AI", "Tập trung vào cụm GPU siêu quy mô và trung tâm dữ liệu chuẩn Tier-4."),
        (214, 188, 0.542, line_secondary, "54.2%", "Đóng gói & kiểm thử bán dẫn", "Dịch chuyển chuỗi OSAT về gần cảng biển và khu công nghệ cao."),
        (166, 142, 0.360, T["accent_indigo"], "36.0%", "Năng lượng sạch phụ trợ KCN", "Hợp đồng mua điện trực tiếp (DPPA) đáp ứng chuẩn Net-Zero."),
    ]
    arc_shapes = []
    for r_o, r_i, frac, col, _, _, _ in rings:
        add_vector_arc_ring(s3, cx, cy, r_o, r_i, 0.999, T["track"], alpha=85)
        if is_dark:
            add_vector_arc_ring(s3, cx, cy, r_o + 4, r_i - 4, frac, col, alpha=16)
        arc_shapes.append(add_vector_arc_ring(s3, cx, cy, r_o, r_i, frac, col, alpha=100))

    add_textbox(s3, cx - 115, cy - 70, 230, 80, "78%", size_pt=38, color_hex=T["ink_primary"], bold=True, align=PP_ALIGN.CENTER)
    add_textbox(s3, cx - 115, cy + 44, 230, 28, "TỶ TRỌNG CHÍNH", size_pt=8.5, color_hex=T["ink_muted"], bold=True, align=PP_ALIGN.CENTER, letter_spacing=1.0)

    # Right: 100% Cardless Editorial Hierarchy (thin vertical accent bar + giant tabular stat + clean copy!)
    for idx, (_, _, _, col, pct, lbl, desc) in enumerate(rings):
        ry = 296 + idx * 194
        add_rect(s3, 916, ry + 10, 5, 128, col, fill_alpha=100, radius=0.5)
        add_textbox(s3, 952, ry, 250, 74, pct, size_pt=34, color_hex=T["ink_primary"], bold=True)
        add_textbox(s3, 1208, ry + 14, 600, 42, lbl, size_pt=16.5, color_hex=col, bold=True)
        add_textbox(s3, 952, ry + 84, 840, 62, desc, size_pt=12.5, color_hex=T["ink_secondary"], line_spacing=1.42)

    # Bottom open typographic key-metrics strip (all single-line, zero wrap!)
    meta_items = [("+120K", "Kỹ sư mới"), ("< 18 ms", "Độ trễ vùng"), ("-32%", "Chi phí vận hành")]
    for idx, (mv, ml) in enumerate(meta_items):
        mx = 952 + idx * 296
        add_rich_heading(s3, mx, 932, 285, 38, [(mv, T["ink_primary"], True), (f"  {ml}", T["ink_muted"], False)], size_pt=11.5)

    attach_smooth_entrance(s3, [(s3_h.shape_id, 60, 400, "fade"), (arc_shapes[0].shape_id, 180, 480, "fade"), (arc_shapes[1].shape_id, 300, 480, "fade"), (arc_shapes[2].shape_id, 420, 480, "fade")])

    # =========================================================================
    # SLIDE 4: OPEN-CANVAS DUMBBELL TRAJECTORY + MONUMENTAL HERO STAT
    # ZERO boxes! Echoes minimal dark editorial typography (ref_minimal_data!)
    # =========================================================================
    s4 = prs.slides.add_slide(blank)
    set_editorial_canvas(s4, T, theme_name, variant=4)
    add_fade_transition(s4)

    add_eyebrow(s4, 112, 74, "SO SÁNH DỊCH CHUYỂN · 2023 → 2026", line_primary, line_primary)
    add_textbox(s4, 1660, 74, 150, 28, "04 / 05", size_pt=9.5, color_hex=T["ink_muted"], align=PP_ALIGN.RIGHT)
    s4_h = add_textbox(s4, 112, 116, 1500, 60, "Bước nhảy năng lực hạ tầng số trong 3 năm", size_pt=26, color_hex=T["ink_primary"], bold=True)

    add_circle(s4, 122, 236, 7, T["canvas"], border_hex=T["ink_muted"], border_pt=2.0)
    add_textbox(s4, 142, 220, 120, 30, "Mốc 2023", size_pt=10.5, color_hex=T["ink_muted"], bold=True)
    add_circle(s4, 290, 236, 8, line_primary)
    add_textbox(s4, 310, 220, 140, 30, "Mốc 2026", size_pt=10.5, color_hex=line_primary, bold=True)

    rows = [
        ("Công suất Data Center thương mại", 34, 88, line_primary),
        ("Tỷ lệ kết nối cáp quang biển quốc tế", 48, 91, line_secondary),
        ("Tự chủ nguồn điện sạch cho KCN", 22, 67, T["accent_indigo"]),
    ]
    bar_shapes = []
    track_x, track_w = 112, 1020
    for idx, (label, v0, v1, col) in enumerate(rows):
        ry = 326 + idx * 204
        add_textbox(s4, track_x, ry, 720, 44, label, size_pt=16.5, color_hex=T["ink_primary"], bold=True)
        add_rich_heading(
            s4, track_x + 740, ry, 280, 44,
            [(f"{v0}", T["ink_muted"], False), ("  →  ", T["ink_muted"], False), (f"{v1}", col, True)],
            size_pt=17.5, align=PP_ALIGN.RIGHT,
        )

        ty = ry + 78
        add_rect(s4, track_x, ty, track_w, 10, T["track"], fill_alpha=100, radius=0.5)

        x0 = track_x + track_w * (v0 / 100.0)
        x1 = track_x + track_w * (v1 / 100.0)
        if is_dark:
            add_rect(s4, x0, ty - 6, x1 - x0, 22, col, fill_alpha=18, radius=0.5)
        bridge = add_rect(s4, x0, ty - 1, x1 - x0, 12, col, fill_alpha=100, radius=0.5)
        bar_shapes.append(bridge)

        add_circle(s4, x0, ty + 5, 13, T["canvas"], border_hex=T["ink_muted"], border_pt=2.5)
        add_circle(s4, x1, ty + 5, 22, col, fill_alpha=24)
        add_circle(s4, x1, ty + 5, 12, "#FFFFFF" if is_dark else col, border_hex=col if is_dark else "#FFFFFF", border_pt=2.6)

    # Right 34%: Monumental open-canvas architectural hero metric (ZERO card box!)
    add_rect(s4, 1244, 322, 4, 488, line_primary, fill_alpha=55)
    add_textbox(s4, 1296, 320, 480, 28, "MỨC BỨT PHÁ CAO NHẤT", size_pt=9.5, color_hex=line_primary, bold=True, letter_spacing=1.1)
    s4_big = add_textbox(s4, 1288, 356, 540, 210, "+54", size_pt=108, color_hex=T["ink_primary"], bold=False, line_spacing=0.92)
    add_textbox(s4, 1296, 566, 480, 44, "điểm năng lực Data Center", size_pt=18.0, color_hex=line_primary, bold=True)
    add_textbox(
        s4, 1296, 634, 510, 180,
        "Công suất trung tâm dữ liệu thương mại là hạng mục tăng tốc mạnh nhất, kéo theo nhu cầu điện sạch tăng gấp 3 lần trong cùng chu kỳ 36 tháng.",
        size_pt=13.5, color_hex=T["ink_secondary"], line_spacing=1.48,
    )
    add_textbox(s4, 112, 996, 520, 28, "Thang đo chuẩn hóa năng lực hạ tầng số (0 — 100 điểm)", size_pt=9.5, color_hex=T["ink_muted"])
    attach_smooth_entrance(s4, [(s4_h.shape_id, 60, 400, "fade"), (bar_shapes[0].shape_id, 220, 520, "wipe"), (bar_shapes[1].shape_id, 360, 520, "wipe"), (bar_shapes[2].shape_id, 500, 520, "wipe"), (s4_big.shape_id, 620, 480, "fade")])

    # =========================================================================
    # SLIDE 5: CARDLESS ASCENDING EDITORIAL ROADMAP (Ref 2 Open Timeline!)
    # ZERO step cards! Giant crisp single-line watermark numerals + lifted path
    # =========================================================================
    s5 = prs.slides.add_slide(blank)
    set_editorial_canvas(s5, T, theme_name, variant=5)
    add_fade_transition(s5)

    add_eyebrow(s5, 112, 74, "LỘ TRÌNH HÀNH ĐỘNG · 3 CHẶNG DỊCH CHUYỂN", line_primary, line_primary)
    add_textbox(s5, 1660, 74, 150, 28, "05 / 05", size_pt=9.5, color_hex=T["ink_muted"], align=PP_ALIGN.RIGHT)
    s5_h = add_textbox(s5, 112, 116, 1560, 60, "Ba bước gia nhập chuỗi cung ứng công nghệ mới", size_pt=26, color_hex=T["ink_primary"], bold=True)

    # Smooth ascending editorial trajectory curve (lifted cleanly for generous breathing room above closing!)
    path_sh = add_vector_spline_area(
        s5,
        [(112, 578), (280, 542), (620, 488), (960, 434), (1300, 380), (1640, 326), (1808, 298)],
        base_y=792, stroke_hex=line_primary, fill_hex=line_secondary, is_dark=is_dark, stroke_pt=3.0,
    )

    steps = [
        ("01", "CHUẨN HÓA", "Chứng chỉ xanh &\nbảo mật dữ liệu", "Đáp ứng tiêu chuẩn phát thải và an toàn thông tin ngay từ khâu thiết kế để vào danh sách nhà cung ứng cấp 1.", 112, 542, line_secondary),
        ("02", "LIÊN KẾT", "Hợp tác đào tạo\nnhân lực chuyên sâu", "Gắn phòng lab đại học với bài toán thực tế về vi mạch, cloud và tối ưu năng lượng cho trung tâm dữ liệu.", 748, 434, line_primary),
        ("03", "BỨT PHÁ", "Làm chủ sản phẩm\nbiên lợi nhuận cao", "Dịch chuyển từ gia công thuần túy sang sở hữu thiết kế lõi, dịch vụ vận hành và giải pháp hạ tầng chuyên biệt.", 1384, 326, T["accent_mint"]),
    ]

    step_shapes = []
    for num, tag, title, desc, sx, ny, col in steps:
        cx_node = sx + 168
        # Giant single-line architectural watermark numeral cleanly above each milestone (w=500 so ZERO wrap!)
        wm = add_textbox(s5, sx - 8, ny - 216, 500, 190, num, size_pt=108, color_hex=T["watermark"], bold=True, letter_spacing=-3.0)
        wm.text_frame.word_wrap = False
        # Luminous milestone node directly on trajectory curve
        add_circle(s5, cx_node, ny, 24, col, fill_alpha=24)
        add_circle(s5, cx_node, ny, 10, "#FFFFFF" if is_dark else col, border_hex=col if is_dark else "#FFFFFF", border_pt=2.5)
        # Open typography directly below the curve (zero card background!)
        add_textbox(s5, sx, ny + 44, 420, 28, f"{num} · {tag}", size_pt=10.0, color_hex=col, bold=True, letter_spacing=1.0)
        t_sh = add_textbox(s5, sx, ny + 80, 440, 88, title, size_pt=20.0, color_hex=T["ink_primary"], bold=True, line_spacing=1.18)
        add_textbox(s5, sx, ny + 178, 430, 150, desc, size_pt=12.5, color_hex=T["ink_secondary"], line_spacing=1.45)
        step_shapes.append(t_sh)

    # Open closing question anchored cleanly at bottom-left (ample whitespace above!)
    add_rect(s5, 112, 964, 4, 40, line_primary, fill_alpha=90)
    add_rich_heading(
        s5, 134, 964, 1620, 44,
        [("Câu hỏi mở:  ", line_primary, True), ("Doanh nghiệp của bạn đang ở chặng nào trong chuỗi dịch chuyển 2026?", T["ink_primary"], False)],
        size_pt=13.5,
    )

    attach_smooth_entrance(s5, [(s5_h.shape_id, 60, 400, "fade"), (path_sh.shape_id, 200, 680, "wipe"), (step_shapes[0].shape_id, 380, 420, "fade"), (step_shapes[1].shape_id, 520, 420, "fade"), (step_shapes[2].shape_id, 660, 420, "fade")])

    out_path.parent.mkdir(parents=True, exist_ok=True)
    prs.save(str(out_path))
    print(f"Built cardless open-canvas PPTX ({theme_name}) -> {out_path}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--theme", choices=["light", "dark"], default="light")
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    build_deck(args.theme, Path(args.out))


if __name__ == "__main__":
    main()
