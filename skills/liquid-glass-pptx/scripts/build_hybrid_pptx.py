#!/usr/bin/env python3
"""Build a 4-slide 16:9 Hybrid Liquid Glass PowerPoint deck (.pptx)
with smooth video-like OOXML entrance animations (<p:timing>).

- Background plates carry real Chromium-rendered CSS backdrop-filter refraction,
  1/4-res optical bokeh, and 1.5px specular glass rims.
- ALL text, KPI numbers, rounded chart bars, tags, pills, and captions are
  100% native, editable PowerPoint objects using Be Vietnam Pro.
- Every slide plays smooth auto-staggered entrance animations immediately on open
  (cubic-feel deceleration, gentle float-up + fade, micro-zoom KPIs, left->right
  bar-chart wipes) without requiring manual clicks.
- 16:9 typography scale: 13.333" x 7.5" == 960 x 540 pt -> 1 pt == 2 px at 1080p.
"""

from pathlib import Path
from lxml import etree
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.util import Inches, Pt

BASE = Path("/home/antigravity/liquid_glass_pptx_demo")
PLATES = BASE / "plates"
OUT_PPTX = BASE / "Liquid_Glass_Presentation_Demo.pptx"

SLIDE_W_IN = 13.333333
SLIDE_H_IN = 7.5
FONT_NAME = "Be Vietnam Pro"

NS_P = "http://schemas.openxmlformats.org/presentationml/2006/main"
NS_A = "http://schemas.openxmlformats.org/drawingml/2006/main"

WHITE = RGBColor(255, 255, 255)
TEXT_SOFT = RGBColor(241, 245, 249)
TEXT_MUTED = RGBColor(214, 226, 240)
CYAN = RGBColor(125, 211, 252)
CYAN_BAR = RGBColor(56, 189, 248)
GOLD = RGBColor(252, 211, 77)
GOLD_BAR = RGBColor(245, 158, 11)
EMERALD = RGBColor(110, 231, 183)
EMERALD_BAR = RGBColor(16, 185, 129)
SLATE_BAR = RGBColor(186, 198, 214)
DARK_GLASS = RGBColor(12, 24, 44)


def px_x(px):
    return Inches(px / 1920.0 * SLIDE_W_IN)


def px_y(px):
    return Inches(px / 1080.0 * SLIDE_H_IN)


def set_shape_fill_alpha(shape, rgb: RGBColor, alpha_pct: int):
    shape.fill.solid()
    shape.fill.fore_color.rgb = rgb
    srgb = shape._element.spPr.find(f".//{{{NS_A}}}srgbClr")
    if srgb is not None:
        alpha = etree.SubElement(srgb, f"{{{NS_A}}}alpha")
        alpha.set("val", str(alpha_pct * 1000))


def set_shape_line_alpha(shape, rgb: RGBColor, alpha_pct: int, width_pt: float = 1.0):
    shape.line.color.rgb = rgb
    shape.line.width = Pt(width_pt)
    ln = shape._element.spPr.find(f".//{{{NS_A}}}ln")
    srgb = ln.find(f".//{{{NS_A}}}srgbClr")
    if srgb is not None:
        alpha = etree.SubElement(srgb, f"{{{NS_A}}}alpha")
        alpha.set("val", str(alpha_pct * 1000))


def add_text_shadow(run, blur_pt=5, dist_pt=1.5, alpha_pct=52):
    rPr = run._r.get_or_add_rPr()
    effectLst = rPr.find(f"{{{NS_A}}}effectLst")
    if effectLst is not None:
        rPr.remove(effectLst)
    effectLst = etree.SubElement(rPr, f"{{{NS_A}}}effectLst")
    outer = etree.SubElement(effectLst, f"{{{NS_A}}}outerShdw")
    outer.set("blurRad", str(int(blur_pt * 12700)))
    outer.set("dist", str(int(dist_pt * 12700)))
    outer.set("dir", "5400000")
    outer.set("algn", "t")
    outer.set("rotWithShape", "0")
    srgb = etree.SubElement(outer, f"{{{NS_A}}}srgbClr")
    srgb.set("val", "040A16")
    al = etree.SubElement(srgb, f"{{{NS_A}}}alpha")
    al.set("val", str(alpha_pct * 1000))


def add_textbox(slide, x, y, w, h, text, size_pt, color=WHITE, bold=False, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP, line_spacing=1.22, shadow=True, letter_spacing=0):
    tb = slide.shapes.add_textbox(px_x(x), px_y(y), px_x(w), px_y(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = 0
    tf.margin_right = 0
    tf.margin_top = 0
    tf.margin_bottom = 0
    tf.vertical_anchor = anchor
    lines = text.split("\n")
    for idx, ln in enumerate(lines):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.alignment = align
        p.line_spacing = line_spacing
        r = p.add_run()
        r.text = ln
        r.font.name = FONT_NAME
        r.font.size = Pt(size_pt)
        r.font.bold = bold
        r.font.color.rgb = color
        if letter_spacing:
            r._r.get_or_add_rPr().set("spc", str(int(letter_spacing * 100)))
        if shadow:
            add_text_shadow(r)
    return tb


def add_pill(slide, x, y, w, h, label, bg_rgb, bg_alpha, border_rgb, border_alpha, text_rgb=WHITE, size_pt=10.5, bold=True):
    sh = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, px_x(x), px_y(y), px_x(w), px_y(h))
    sh.adjustments[0] = 0.5
    set_shape_fill_alpha(sh, bg_rgb, bg_alpha)
    set_shape_line_alpha(sh, border_rgb, border_alpha, 1.0)
    tf = sh.text_frame
    tf.word_wrap = False
    tf.margin_left = px_x(10)
    tf.margin_right = px_x(10)
    tf.margin_top = 0
    tf.margin_bottom = 0
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    r = p.add_run()
    r.text = label
    r.font.name = FONT_NAME
    r.font.size = Pt(size_pt)
    r.font.bold = bold
    r.font.color.rgb = text_rgb
    add_text_shadow(r, blur_pt=3, dist_pt=1, alpha_pct=45)
    return sh


def add_soft_box(slide, x, y, w, h, radius=0.14, fill_alpha=12, border_alpha=26):
    sh = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, px_x(x), px_y(y), px_x(w), px_y(h))
    sh.adjustments[0] = radius
    set_shape_fill_alpha(sh, WHITE, fill_alpha)
    set_shape_line_alpha(sh, WHITE, border_alpha, 0.9)
    return sh


def add_fade_transition(slide, spd="med"):
    # Remove any prior transition node to keep XML valid
    old = slide._element.find(f"{{{NS_P}}}transition")
    if old is not None:
        slide._element.remove(old)
    trans = etree.SubElement(slide._element, f"{{{NS_P}}}transition")
    trans.set("spd", spd)
    fade = etree.SubElement(trans, f"{{{NS_P}}}fade")
    fade.set("thruBlk", "0")


def _make_set_visible(id_counter, spid):
    c_set = etree.Element(f"{{{NS_P}}}set")
    cbhvr = etree.SubElement(c_set, f"{{{NS_P}}}cBhvr")
    ctn = etree.SubElement(cbhvr, f"{{{NS_P}}}cTn", id=str(id_counter[0]), dur="1", fill="hold")
    id_counter[0] += 1
    st_lst = etree.SubElement(ctn, f"{{{NS_P}}}stCondLst")
    etree.SubElement(st_lst, f"{{{NS_P}}}cond", delay="0")
    tgt = etree.SubElement(cbhvr, f"{{{NS_P}}}tgtEl")
    etree.SubElement(tgt, f"{{{NS_P}}}spTgt", spid=str(spid))
    attr_lst = etree.SubElement(cbhvr, f"{{{NS_P}}}attrNameLst")
    etree.SubElement(attr_lst, f"{{{NS_P}}}attrName").text = "style.visibility"
    to = etree.SubElement(c_set, f"{{{NS_P}}}to")
    etree.SubElement(to, f"{{{NS_P}}}strVal", val="visible")
    return c_set


def _make_anim_effect(id_counter, spid, dur_ms, flt="fade", transition="in"):
    eff = etree.Element(f"{{{NS_P}}}animEffect", transition=transition, filter=flt)
    cbhvr = etree.SubElement(eff, f"{{{NS_P}}}cBhvr")
    etree.SubElement(cbhvr, f"{{{NS_P}}}cTn", id=str(id_counter[0]), dur=str(dur_ms), decel="100000")
    id_counter[0] += 1
    tgt = etree.SubElement(cbhvr, f"{{{NS_P}}}tgtEl")
    etree.SubElement(tgt, f"{{{NS_P}}}spTgt", spid=str(spid))
    return eff


def _make_anim_prop(id_counter, spid, dur_ms, attr_name, start_expr, end_expr, decel="100000"):
    anim = etree.Element(f"{{{NS_P}}}anim", calcmode="lin", valueType="num")
    cbhvr = etree.SubElement(anim, f"{{{NS_P}}}cBhvr", additive="base")
    etree.SubElement(cbhvr, f"{{{NS_P}}}cTn", id=str(id_counter[0]), dur=str(dur_ms), fill="hold", decel=decel)
    id_counter[0] += 1
    tgt = etree.SubElement(cbhvr, f"{{{NS_P}}}tgtEl")
    etree.SubElement(tgt, f"{{{NS_P}}}spTgt", spid=str(spid))
    attr_lst = etree.SubElement(cbhvr, f"{{{NS_P}}}attrNameLst")
    etree.SubElement(attr_lst, f"{{{NS_P}}}attrName").text = attr_name
    tav_lst = etree.SubElement(anim, f"{{{NS_P}}}tavLst")
    t0 = etree.SubElement(tav_lst, f"{{{NS_P}}}tav", tm="0")
    v0 = etree.SubElement(t0, f"{{{NS_P}}}val")
    etree.SubElement(v0, f"{{{NS_P}}}strVal", val=start_expr)
    t1 = etree.SubElement(tav_lst, f"{{{NS_P}}}tav", tm="100000")
    v1 = etree.SubElement(t1, f"{{{NS_P}}}val")
    etree.SubElement(v1, f"{{{NS_P}}}strVal", val=end_expr)
    return anim


def _make_anim_scale(id_counter, spid, dur_ms, from_pct=93000, to_pct=100000):
    sc = etree.Element(f"{{{NS_P}}}animScale")
    cbhvr = etree.SubElement(sc, f"{{{NS_P}}}cBhvr")
    etree.SubElement(cbhvr, f"{{{NS_P}}}cTn", id=str(id_counter[0]), dur=str(dur_ms), fill="hold", decel="100000")
    id_counter[0] += 1
    tgt = etree.SubElement(cbhvr, f"{{{NS_P}}}tgtEl")
    etree.SubElement(tgt, f"{{{NS_P}}}spTgt", spid=str(spid))
    etree.SubElement(sc, f"{{{NS_P}}}by", x="100000", y="100000")
    # Use <p:from> and <p:to> inside animScale (remove by first)
    sc.remove(sc.find(f"{{{NS_P}}}by"))
    etree.SubElement(sc, f"{{{NS_P}}}from", x=str(from_pct), y=str(from_pct))
    etree.SubElement(sc, f"{{{NS_P}}}to", x=str(to_pct), y=str(to_pct))
    return sc


def add_slide_animations(slide, events):
    """Attach a valid ECMA-376 <p:timing> timeline that auto-plays silky
    staggered entrance animations when the slide opens (no manual clicks).

    events: list of (shape, effect, delay_ms, dur_ms)
      effect in {"fade", "float_up", "wipe_right", "zoom_in"}
    """
    old_timing = slide._element.find(f"{{{NS_P}}}timing")
    if old_timing is not None:
        slide._element.remove(old_timing)

    id_counter = [2]  # id=1 reserved for tmRoot
    timing = etree.SubElement(slide._element, f"{{{NS_P}}}timing")
    tn_lst = etree.SubElement(timing, f"{{{NS_P}}}tnLst")
    root_par = etree.SubElement(tn_lst, f"{{{NS_P}}}par")
    root_ctn = etree.SubElement(
        root_par, f"{{{NS_P}}}cTn",
        id="1", dur="indefinite", restart="never", nodeType="tmRoot"
    )
    root_children = etree.SubElement(root_ctn, f"{{{NS_P}}}childTnLst")

    seq = etree.SubElement(root_children, f"{{{NS_P}}}seq", concurrent="1", nextAc="seek")
    seq_ctn = etree.SubElement(seq, f"{{{NS_P}}}cTn", id=str(id_counter[0]), dur="indefinite", nodeType="mainSeq")
    id_counter[0] += 1
    seq_children = etree.SubElement(seq_ctn, f"{{{NS_P}}}childTnLst")

    # One outer click-group par that starts immediately when the slide opens
    grp_par = etree.SubElement(seq_children, f"{{{NS_P}}}par")
    grp_ctn = etree.SubElement(grp_par, f"{{{NS_P}}}cTn", id=str(id_counter[0]), fill="hold")
    id_counter[0] += 1
    grp_st = etree.SubElement(grp_ctn, f"{{{NS_P}}}stCondLst")
    etree.SubElement(grp_st, f"{{{NS_P}}}cond", delay="indefinite")
    grp_children = etree.SubElement(grp_ctn, f"{{{NS_P}}}childTnLst")

    # Inner wrapper par (auto-plays with previous on slide entry)
    auto_par = etree.SubElement(grp_children, f"{{{NS_P}}}par")
    auto_ctn = etree.SubElement(auto_par, f"{{{NS_P}}}cTn", id=str(id_counter[0]), fill="hold")
    id_counter[0] += 1
    auto_st = etree.SubElement(auto_ctn, f"{{{NS_P}}}stCondLst")
    etree.SubElement(auto_st, f"{{{NS_P}}}cond", delay="0")
    auto_children = etree.SubElement(auto_ctn, f"{{{NS_P}}}childTnLst")

    for idx, (shape, effect, delay_ms, dur_ms) in enumerate(events):
        spid = shape.shape_id
        preset_map = {
            "fade": ("10", "0"),
            "float_up": ("42", "0"),   # Ascend / smooth float-up + fade
            "wipe_right": ("22", "8"), # Wipe from left -> right
            "zoom_in": ("23", "16"),   # Subtle optical zoom
        }
        preset_id, preset_sub = preset_map.get(effect, ("10", "0"))
        node_type = "afterEffect" if idx == 0 else "withEffect"

        epar = etree.SubElement(auto_children, f"{{{NS_P}}}par")
        ectn = etree.SubElement(
            epar, f"{{{NS_P}}}cTn",
            id=str(id_counter[0]),
            presetID=preset_id,
            presetClass="entr",
            presetSubtype=preset_sub,
            fill="hold",
            nodeType=node_type,
        )
        id_counter[0] += 1
        est = etree.SubElement(ectn, f"{{{NS_P}}}stCondLst")
        etree.SubElement(est, f"{{{NS_P}}}cond", delay=str(int(delay_ms)))
        echildren = etree.SubElement(ectn, f"{{{NS_P}}}childTnLst")

        echildren.append(_make_set_visible(id_counter, spid))
        if effect == "fade":
            echildren.append(_make_anim_effect(id_counter, spid, dur_ms, flt="fade"))
        elif effect == "float_up":
            echildren.append(_make_anim_effect(id_counter, spid, dur_ms, flt="fade"))
            echildren.append(_make_anim_prop(id_counter, spid, dur_ms, "ppt_y", "#ppt_y+0.045", "#ppt_y", decel="100000"))
        elif effect == "wipe_right":
            echildren.append(_make_anim_effect(id_counter, spid, dur_ms, flt="wipe(left)"))
        elif effect == "zoom_in":
            echildren.append(_make_anim_effect(id_counter, spid, dur_ms, flt="fade"))
            echildren.append(_make_anim_scale(id_counter, spid, dur_ms, from_pct=93000, to_pct=100000))

    # Next/Prev navigation conditions for seq
    prev_lst = etree.SubElement(seq, f"{{{NS_P}}}prevCondLst")
    pc = etree.SubElement(prev_lst, f"{{{NS_P}}}cond", evt="onPrev", delay="0")
    ptgt = etree.SubElement(pc, f"{{{NS_P}}}tgtEl")
    etree.SubElement(ptgt, f"{{{NS_P}}}sldTgt")

    next_lst = etree.SubElement(seq, f"{{{NS_P}}}nextCondLst")
    nc = etree.SubElement(next_lst, f"{{{NS_P}}}cond", evt="onNext", delay="0")
    ntgt = etree.SubElement(nc, f"{{{NS_P}}}tgtEl")
    etree.SubElement(ntgt, f"{{{NS_P}}}sldTgt")

    # Build list so PowerPoint recognizes every shape as part of the entrance sequence
    bld_lst = etree.SubElement(timing, f"{{{NS_P}}}bldLst")
    seen = set()
    for shape, _, _, _ in events:
        if shape.shape_id in seen:
            continue
        seen.add(shape.shape_id)
        etree.SubElement(bld_lst, f"{{{NS_P}}}bldP", spid=str(shape.shape_id), grpId="0", animBg="1")


def add_bg(slide, img_path: Path):
    slide.shapes.add_picture(str(img_path), Inches(0), Inches(0), width=Inches(SLIDE_W_IN), height=Inches(SLIDE_H_IN))


def build_slide_1(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_bg(slide, PLATES / "plate_01_cover.png")

    s_tag = add_pill(slide, 185, 250, 295, 48, "MẪU SLIDE HYBRID 16:9", GOLD_BAR, 28, GOLD, 55, RGBColor(254, 243, 199), size_pt=9.5)
    s_h1 = add_textbox(slide, 185, 345, 1020, 200, "HỆ THỐNG TRÌNH BÀY\nLIQUID GLASS", 36, WHITE, bold=True, line_spacing=1.18)
    s_sub = add_textbox(
        slide, 185, 578, 980, 125,
        "Kết hợp quang học kính lỏng thật (CSS Blur + Gaussian Bokeh)\n"
        "với chữ, số liệu & biểu đồ native sửa trực tiếp 100% trong PowerPoint.",
        14, TEXT_SOFT, bold=False, line_spacing=1.45
    )

    p1 = add_pill(slide, 185, 768, 245, 54, "16:9 Widescreen", WHITE, 14, WHITE, 36, WHITE, size_pt=10.5)
    p2 = add_pill(slide, 452, 768, 295, 54, "Sửa chữ 100% Native", CYAN_BAR, 22, CYAN, 48, WHITE, size_pt=10.5)
    p3 = add_pill(slide, 768, 768, 255, 54, "Animation mượt 60fps", EMERALD_BAR, 22, EMERALD, 48, WHITE, size_pt=10.5)

    r1a = add_textbox(slide, 1385, 232, 375, 36, "ĐỘ MỜ KÍNH LỎNG", 10, CYAN, bold=True, letter_spacing=1.0)
    r1b = add_textbox(slide, 1385, 285, 375, 96, "28px", 36, WHITE, bold=True)
    r1c = add_textbox(slide, 1385, 396, 375, 78, "Khúc xạ màu nền thật\nsaturate 185% • bright 84%", 12, TEXT_MUTED, line_spacing=1.38)

    r2a = add_textbox(slide, 1385, 622, 375, 36, "QUY CHUẨN HIỂN THỊ", 10, GOLD, bold=True, letter_spacing=1.0)
    r2b = add_textbox(slide, 1385, 675, 375, 96, "4 Layout", 34, GOLD, bold=True)
    r2c = add_textbox(slide, 1385, 786, 375, 78, "Hero • KPI + Bar Chart\nStack 3 ý • Photo Bokeh", 12, TEXT_MUTED, line_spacing=1.38)

    add_fade_transition(slide)
    add_slide_animations(slide, [
        (s_tag, "fade", 80, 420),
        (s_h1, "float_up", 180, 620),
        (s_sub, "float_up", 420, 560),
        (p1, "float_up", 660, 480),
        (p2, "float_up", 760, 480),
        (p3, "float_up", 860, 480),
        (r1a, "fade", 480, 400),
        (r1b, "zoom_in", 540, 580),
        (r1c, "fade", 700, 450),
        (r2a, "fade", 680, 400),
        (r2b, "zoom_in", 740, 580),
        (r2c, "fade", 900, 450),
    ])


def build_slide_2(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_bg(slide, PLATES / "plate_02_kpi_chart.png")

    hk = add_textbox(slide, 110, 68, 1300, 32, "LAYOUT B1 • KPI & BIỂU ĐỒ NATIVE", 10.5, CYAN, bold=True, letter_spacing=1.4)
    ht = add_textbox(slide, 110, 108, 1650, 72, "Số liệu nổi bật & Biểu đồ thanh sửa trực tiếp", 25, WHITE, bold=True)

    k_tag = add_pill(slide, 168, 305, 250, 44, "CHỈ SỐ TRỌNG TÂM", GOLD_BAR, 28, GOLD, 55, RGBColor(254, 243, 199), size_pt=9.5)
    k_num = add_textbox(slide, 168, 398, 510, 135, "86,4%", 52, CYAN, bold=True)
    k_sub = add_textbox(slide, 168, 555, 500, 56, "Mức độ giữ chú ý của người xem", 15, WHITE, bold=True)
    k_desc = add_textbox(slide, 168, 622, 495, 115, "Tăng gần gấp đôi khi chuyển từ slide chữ dày sang bố cục phân cấp Liquid Glass tối giản.", 12.5, TEXT_MUTED, line_spacing=1.42)
    k_box = add_soft_box(slide, 168, 775, 504, 106, radius=0.18)
    k_bl1 = add_textbox(slide, 200, 795, 240, 30, "SO VỚI BẢN CŨ", 9.5, GOLD, bold=True, letter_spacing=1.0)
    k_bl2 = add_textbox(slide, 200, 828, 445, 40, "+45,4 điểm % mức độ rõ ràng", 14, WHITE, bold=True)

    ch_title = add_textbox(slide, 832, 305, 915, 44, "So sánh hiệu quả theo kiểu trình bày (minh họa)", 17.5, WHITE, bold=True)

    events = [
        (hk, "fade", 60, 400),
        (ht, "float_up", 140, 550),
        (k_tag, "fade", 260, 400),
        (k_num, "zoom_in", 340, 650),
        (k_sub, "float_up", 520, 480),
        (k_desc, "fade", 640, 480),
        (k_box, "fade", 720, 420),
        (k_bl1, "fade", 780, 400),
        (k_bl2, "float_up", 820, 450),
        (ch_title, "float_up", 300, 500),
    ]

    rows = [
        ("Hybrid Liquid Glass + Bokeh", "86,4%", 86.4, GOLD_BAR, GOLD),
        ("Keynote Minimal + Ảnh HD", "71,2%", 71.2, CYAN_BAR, CYAN),
        ("Slide chuẩn nền tối phẳng", "58,5%", 58.5, EMERALD_BAR, EMERALD),
        ("Slide chữ dày kiểu báo cáo", "41,0%", 41.0, SLATE_BAR, TEXT_MUTED),
    ]
    y_start = 402
    bar_x = 832
    bar_max_w = 910
    for i, (label, val_txt, pct, fill_rgb, val_rgb) in enumerate(rows):
        ry = y_start + i * 112
        d_base = 460 + i * 190
        lb = add_textbox(slide, bar_x, ry, 720, 36, label, 14, WHITE, bold=True)
        vl = add_textbox(slide, bar_x + 730, ry, 180, 36, val_txt, 14.5, val_rgb, bold=True, align=PP_ALIGN.RIGHT)
        track = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, px_x(bar_x), px_y(ry + 48), px_x(bar_max_w), px_y(26))
        track.adjustments[0] = 0.5
        set_shape_fill_alpha(track, WHITE, 14)
        set_shape_line_alpha(track, WHITE, 20, 0.7)
        fw = max(60, int(bar_max_w * (pct / 100.0)))
        fill = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, px_x(bar_x), px_y(ry + 48), px_x(fw), px_y(26))
        fill.adjustments[0] = 0.5
        fill.fill.solid()
        fill.fill.fore_color.rgb = fill_rgb
        fill.line.fill.background()

        events.append((lb, "fade", d_base, 380))
        events.append((track, "fade", d_base + 40, 320))
        events.append((fill, "wipe_right", d_base + 120, 820))
        events.append((vl, "zoom_in", d_base + 280, 460))

    src = add_textbox(slide, 832, 868, 910, 32, "Nguồn: Dữ liệu minh họa mẫu — click vào từng thanh & con số để sửa trực tiếp.", 10, TEXT_MUTED, shadow=False)
    events.append((src, "fade", 1320, 450))

    add_fade_transition(slide)
    add_slide_animations(slide, events)


def build_slide_3(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_bg(slide, PLATES / "plate_03_stack.png")

    hk = add_textbox(slide, 110, 68, 1300, 32, "LAYOUT B3 • SO SÁNH & TỔNG HỢP 3 Ý CHÍNH", 10.5, EMERALD, bold=True, letter_spacing=1.4)
    ht = add_textbox(slide, 110, 108, 1680, 72, "3 nguyên tắc để slide lúc nào cũng sang & dễ đọc", 25, WHITE, bold=True)

    events = [
        (hk, "fade", 60, 400),
        (ht, "float_up", 140, 560),
    ]

    items = [
        (
            260, CYAN_BAR, CYAN,
            "01  •  Kính lỏng khúc xạ thật — không dùng hộp đen đục",
            "Nền mờ nhẹ xuyên qua mặt thẻ cùng viền trắng mảnh 1.5px tạo chiều sâu chuẩn Apple.",
            "Blur 28px", CYAN_BAR,
        ),
        (
            495, GOLD_BAR, GOLD,
            "02  •  Mỗi slide chỉ 1 ý chính, chữ lớn & ngắn gọn",
            "Tối đa 2–3 dòng mỗi thẻ, phân cấp rõ Kicker → Tiêu đề → Chỉ số → Kết luận.",
            "Mobile-Ready", GOLD_BAR,
        ),
        (
            730, EMERALD_BAR, EMERALD,
            "03  •  Hoàn toàn sửa được chữ & sẵn chuyển cảnh Morph",
            "Mọi dòng chữ, thẻ tag và thanh số liệu đều là object native của PowerPoint / Google Slides.",
            "100% Editable", EMERALD_BAR,
        ),
    ]
    for i, (cy, dot_rgb, txt_rgb, title, desc, badge, badge_bg) in enumerate(items):
        d = 320 + i * 270
        dot = slide.shapes.add_shape(MSO_SHAPE.OVAL, px_x(172), px_y(cy + 82), px_x(36), px_y(36))
        dot.fill.solid()
        dot.fill.fore_color.rgb = dot_rgb
        dot.line.color.rgb = WHITE
        dot.line.width = Pt(1.5)

        tt = add_textbox(slide, 240, cy + 54, 1200, 44, title, 16.5, WHITE, bold=True)
        ds = add_textbox(slide, 240, cy + 108, 1200, 52, desc, 12.5, TEXT_MUTED, line_spacing=1.35)
        bg = add_pill(slide, 1500, cy + 72, 250, 56, badge, badge_bg, 26, txt_rgb, 55, WHITE, size_pt=11)

        events.append((dot, "zoom_in", d, 420))
        events.append((tt, "float_up", d + 60, 520))
        events.append((ds, "fade", d + 160, 480))
        events.append((bg, "zoom_in", d + 190, 440))

    add_fade_transition(slide)
    add_slide_animations(slide, events)


def build_slide_4(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_bg(slide, PLATES / "plate_04_photo_bokeh.png")

    hk = add_textbox(slide, 100, 62, 1300, 30, "LAYOUT C • ẢNH TƯ LIỆU HD TRÊN NỀN BOKEH 1/4-RES", 10.5, GOLD, bold=True, letter_spacing=1.4)
    ht = add_textbox(slide, 100, 98, 1700, 56, "Ảnh sắc nét nổi bật trên nền đã làm mờ quang học", 22.5, WHITE, bold=True)

    pic = slide.shapes.add_picture(
        str(PLATES / "slide4_photo_sharp.png"),
        px_x(130), px_y(205), width=px_x(920), height=px_y(640)
    )
    chip = add_pill(slide, 158, 235, 315, 48, "ẢNH HD • OBJECT-FIT COVER", DARK_GLASS, 68, WHITE, 48, WHITE, size_pt=9.5)

    rt = add_pill(slide, 1180, 235, 255, 44, "TÁCH LỚP CHIỀU SÂU", CYAN_BAR, 26, CYAN, 52, WHITE, size_pt=9.5)
    rh = add_textbox(slide, 1180, 312, 585, 115, "Cùng một bức ảnh:\nSắc nét trước, mờ sau", 22, WHITE, bold=True, line_spacing=1.22)
    rd = add_textbox(
        slide, 1180, 452, 580, 145,
        "Hậu cảnh dùng đúng công thức 1/4-res Gaussian Bokeh + brightness 82% + saturate 118% để giữ màu ấm sang trọng mà không làm rối chữ.",
        13, TEXT_SOFT, line_spacing=1.46
    )

    b1 = add_soft_box(slide, 1180, 650, 276, 148, radius=0.16)
    b1n = add_textbox(slide, 1208, 678, 220, 52, "1/4 Res", 22, CYAN, bold=True)
    b1l = add_textbox(slide, 1208, 738, 225, 36, "Bokeh chuẩn phim", 10.5, TEXT_MUTED)

    b2 = add_soft_box(slide, 1484, 650, 276, 148, radius=0.16)
    b2n = add_textbox(slide, 1512, 678, 220, 52, "300 dpi", 22, GOLD, bold=True)
    b2l = add_textbox(slide, 1512, 738, 225, 36, "Sắc nét khi chiếu lớn", 10.5, TEXT_MUTED)

    ft = add_textbox(slide, 100, 955, 1720, 40, "Mẹo: Mở bằng PowerPoint / Keynote để xem full animation tự chạy mượt + bật Morph nếu muốn chuyển cảnh sâu hơn.", 10.5, TEXT_MUTED, align=PP_ALIGN.CENTER)

    add_fade_transition(slide)
    add_slide_animations(slide, [
        (hk, "fade", 60, 400),
        (ht, "float_up", 140, 560),
        (pic, "zoom_in", 240, 680),
        (chip, "fade", 560, 420),
        (rt, "fade", 360, 400),
        (rh, "float_up", 440, 560),
        (rd, "fade", 620, 500),
        (b1, "fade", 780, 400),
        (b1n, "zoom_in", 820, 480),
        (b1l, "fade", 900, 400),
        (b2, "fade", 920, 400),
        (b2n, "zoom_in", 960, 480),
        (b2l, "fade", 1040, 400),
        (ft, "fade", 1180, 500),
    ])


def main():
    prs = Presentation()
    prs.slide_width = Inches(SLIDE_W_IN)
    prs.slide_height = Inches(SLIDE_H_IN)

    build_slide_1(prs)
    build_slide_2(prs)
    build_slide_3(prs)
    build_slide_4(prs)

    prs.save(str(OUT_PPTX))
    print(f"[OK] Saved animated {OUT_PPTX} ({OUT_PPTX.stat().st_size // 1024} KB | {len(prs.slides)} slides)")


if __name__ == "__main__":
    main()
