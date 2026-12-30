#!/usr/bin/env python3
"""Build a 4-slide 16:9 Hybrid Liquid Glass PowerPoint deck (.pptx).
- Background plates carry real Chromium-rendered CSS backdrop-filter refraction,
  1/4-res optical bokeh, and 1.5px specular glass rims.
- ALL text, KPI numbers, rounded chart bars, tags, pills, and captions are
  100% native, editable PowerPoint objects using Be Vietnam Pro.
- NOTE on 16:9 typography scale: 13.333" x 7.5" == 960 x 540 pt, so 1 pt on
  a PowerPoint slide == 2 px on a 1920x1080 canvas. All font sizes below are
  precisely calibrated for generous breathing room & zero overflow.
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
    srgb = shape._element.spPr.find(".//{http://schemas.openxmlformats.org/drawingml/2006/main}srgbClr")
    if srgb is not None:
        alpha = etree.SubElement(srgb, "{http://schemas.openxmlformats.org/drawingml/2006/main}alpha")
        alpha.set("val", str(alpha_pct * 1000))


def set_shape_line_alpha(shape, rgb: RGBColor, alpha_pct: int, width_pt: float = 1.0):
    shape.line.color.rgb = rgb
    shape.line.width = Pt(width_pt)
    ln = shape._element.spPr.find(".//{http://schemas.openxmlformats.org/drawingml/2006/main}ln")
    srgb = ln.find(".//{http://schemas.openxmlformats.org/drawingml/2006/main}srgbClr")
    if srgb is not None:
        alpha = etree.SubElement(srgb, "{http://schemas.openxmlformats.org/drawingml/2006/main}alpha")
        alpha.set("val", str(alpha_pct * 1000))


def add_text_shadow(run, blur_pt=5, dist_pt=1.5, alpha_pct=52):
    rPr = run._r.get_or_add_rPr()
    ns = "http://schemas.openxmlformats.org/drawingml/2006/main"
    effectLst = rPr.find(f"{{{ns}}}effectLst")
    if effectLst is not None:
        rPr.remove(effectLst)
    effectLst = etree.SubElement(rPr, f"{{{ns}}}effectLst")
    outer = etree.SubElement(effectLst, f"{{{ns}}}outerShdw")
    outer.set("blurRad", str(int(blur_pt * 12700)))
    outer.set("dist", str(int(dist_pt * 12700)))
    outer.set("dir", "5400000")
    outer.set("algn", "t")
    outer.set("rotWithShape", "0")
    srgb = etree.SubElement(outer, f"{{{ns}}}srgbClr")
    srgb.set("val", "040A16")
    al = etree.SubElement(srgb, f"{{{ns}}}alpha")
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
    ns_p = "http://schemas.openxmlformats.org/presentationml/2006/main"
    trans = etree.SubElement(slide._element, f"{{{ns_p}}}transition")
    trans.set("spd", spd)
    fade = etree.SubElement(trans, f"{{{ns_p}}}fade")
    fade.set("thruBlk", "0")


def add_bg(slide, img_path: Path):
    slide.shapes.add_picture(str(img_path), Inches(0), Inches(0), width=Inches(SLIDE_W_IN), height=Inches(SLIDE_H_IN))


def build_slide_1(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_bg(slide, PLATES / "plate_01_cover.png")

    # Left Hero Liquid Glass Panel (110,170,1180,740)
    add_pill(slide, 185, 250, 295, 48, "MẪU SLIDE HYBRID 16:9", GOLD_BAR, 28, GOLD, 55, RGBColor(254, 243, 199), size_pt=9.5)
    add_textbox(slide, 185, 345, 1020, 200, "HỆ THỐNG TRÌNH BÀY\nLIQUID GLASS", 36, WHITE, bold=True, line_spacing=1.18)
    add_textbox(
        slide, 185, 578, 980, 125,
        "Kết hợp quang học kính lỏng thật (CSS Blur + Gaussian Bokeh)\n"
        "với chữ, số liệu & biểu đồ native sửa trực tiếp 100% trong PowerPoint.",
        14, TEXT_SOFT, bold=False, line_spacing=1.45
    )

    # Bottom metadata pills inside hero card
    add_pill(slide, 185, 768, 245, 54, "16:9 Widescreen", WHITE, 14, WHITE, 36, WHITE, size_pt=10.5)
    add_pill(slide, 452, 768, 295, 54, "Sửa chữ 100% Native", CYAN_BAR, 22, CYAN, 48, WHITE, size_pt=10.5)
    add_pill(slide, 768, 768, 255, 54, "Sẵn hiệu ứng Morph", EMERALD_BAR, 22, EMERALD, 48, WHITE, size_pt=10.5)

    # Right Top Glass Tile (1335,170,475,350)
    add_textbox(slide, 1385, 232, 375, 36, "ĐỘ MỜ KÍNH LỎNG", 10, CYAN, bold=True, letter_spacing=1.0)
    add_textbox(slide, 1385, 285, 375, 96, "28px", 36, WHITE, bold=True)
    add_textbox(slide, 1385, 396, 375, 78, "Khúc xạ màu nền thật\nsaturate 185% • bright 84%", 12, TEXT_MUTED, line_spacing=1.38)

    # Right Bottom Glass Tile (1335,560,475,350)
    add_textbox(slide, 1385, 622, 375, 36, "QUY CHUẨN HIỂN THỊ", 10, GOLD, bold=True, letter_spacing=1.0)
    add_textbox(slide, 1385, 675, 375, 96, "4 Layout", 34, GOLD, bold=True)
    add_textbox(slide, 1385, 786, 375, 78, "Hero • KPI + Bar Chart\nStack 3 ý • Photo Bokeh", 12, TEXT_MUTED, line_spacing=1.38)

    add_fade_transition(slide)


def build_slide_2(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_bg(slide, PLATES / "plate_02_kpi_chart.png")

    add_textbox(slide, 110, 68, 1300, 32, "LAYOUT B1 • KPI & BIỂU ĐỒ NATIVE", 10.5, CYAN, bold=True, letter_spacing=1.4)
    add_textbox(slide, 110, 108, 1650, 72, "Số liệu nổi bật & Biểu đồ thanh sửa trực tiếp", 25, WHITE, bold=True)

    # Left Glass Card: Big KPI (110,245,620,690)
    add_pill(slide, 168, 305, 250, 44, "CHỈ SỐ TRỌNG TÂM", GOLD_BAR, 28, GOLD, 55, RGBColor(254, 243, 199), size_pt=9.5)
    add_textbox(slide, 168, 398, 510, 135, "86,4%", 52, CYAN, bold=True)
    add_textbox(slide, 168, 555, 500, 56, "Mức độ giữ chú ý của người xem", 15, WHITE, bold=True)
    add_textbox(slide, 168, 622, 495, 115, "Tăng gần gấp đôi khi chuyển từ slide chữ dày sang bố cục phân cấp Liquid Glass tối giản.", 12.5, TEXT_MUTED, line_spacing=1.42)
    add_soft_box(slide, 168, 775, 504, 106, radius=0.18)
    add_textbox(slide, 200, 795, 240, 30, "SO VỚI BẢN CŨ", 9.5, GOLD, bold=True, letter_spacing=1.0)
    add_textbox(slide, 200, 828, 445, 40, "+45,4 điểm % mức độ rõ ràng", 14, WHITE, bold=True)

    # Right Glass Card: 4-Row Native Editable Horizontal Bar Chart (770,245,1040,690)
    add_textbox(slide, 832, 305, 915, 44, "So sánh hiệu quả theo kiểu trình bày (minh họa)", 17.5, WHITE, bold=True)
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
        add_textbox(slide, bar_x, ry, 720, 36, label, 14, WHITE, bold=True)
        add_textbox(slide, bar_x + 730, ry, 180, 36, val_txt, 14.5, val_rgb, bold=True, align=PP_ALIGN.RIGHT)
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

    add_textbox(slide, 832, 868, 910, 32, "Nguồn: Dữ liệu minh họa mẫu — click vào từng thanh & con số để sửa trực tiếp.", 10, TEXT_MUTED, shadow=False)
    add_fade_transition(slide)


def build_slide_3(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_bg(slide, PLATES / "plate_03_stack.png")

    add_textbox(slide, 110, 68, 1300, 32, "LAYOUT B3 • SO SÁNH & TỔNG HỢP 3 Ý CHÍNH", 10.5, EMERALD, bold=True, letter_spacing=1.4)
    add_textbox(slide, 110, 108, 1680, 72, "3 nguyên tắc để slide lúc nào cũng sang & dễ đọc", 25, WHITE, bold=True)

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
    for cy, dot_rgb, txt_rgb, title, desc, badge, badge_bg in items:
        dot = slide.shapes.add_shape(MSO_SHAPE.OVAL, px_x(172), px_y(cy + 82), px_x(36), px_y(36))
        dot.fill.solid()
        dot.fill.fore_color.rgb = dot_rgb
        dot.line.color.rgb = WHITE
        dot.line.width = Pt(1.5)

        add_textbox(slide, 240, cy + 54, 1200, 44, title, 16.5, WHITE, bold=True)
        add_textbox(slide, 240, cy + 108, 1200, 52, desc, 12.5, TEXT_MUTED, line_spacing=1.35)
        add_pill(slide, 1500, cy + 72, 250, 56, badge, badge_bg, 26, txt_rgb, 55, WHITE, size_pt=11)

    add_fade_transition(slide)


def build_slide_4(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_bg(slide, PLATES / "plate_04_photo_bokeh.png")

    add_textbox(slide, 100, 62, 1300, 30, "LAYOUT C • ẢNH TƯ LIỆU HD TRÊN NỀN BOKEH 1/4-RES", 10.5, GOLD, bold=True, letter_spacing=1.4)
    add_textbox(slide, 100, 98, 1700, 56, "Ảnh sắc nét nổi bật trên nền đã làm mờ quang học", 22.5, WHITE, bold=True)

    # Sharp rounded photo framed inside Left Glass Card (100,175,980,700)
    slide.shapes.add_picture(
        str(PLATES / "slide4_photo_sharp.png"),
        px_x(130), px_y(205), width=px_x(920), height=px_y(640)
    )
    add_pill(slide, 158, 235, 315, 48, "ẢNH HD • OBJECT-FIT COVER", DARK_GLASS, 68, WHITE, 48, WHITE, size_pt=9.5)

    # Right Glass Card Content (1120,175,700,700)
    add_pill(slide, 1180, 235, 255, 44, "TÁCH LỚP CHIỀU SÂU", CYAN_BAR, 26, CYAN, 52, WHITE, size_pt=9.5)
    add_textbox(slide, 1180, 312, 585, 115, "Cùng một bức ảnh:\nSắc nét trước, mờ sau", 22, WHITE, bold=True, line_spacing=1.22)
    add_textbox(
        slide, 1180, 452, 580, 145,
        "Hậu cảnh dùng đúng công thức 1/4-res Gaussian Bokeh + brightness 82% + saturate 118% để giữ màu ấm sang trọng mà không làm rối chữ.",
        13, TEXT_SOFT, line_spacing=1.46
    )

    # 2 Editable Stat Boxes inside right glass card
    add_soft_box(slide, 1180, 650, 276, 148, radius=0.16)
    add_textbox(slide, 1208, 678, 220, 52, "1/4 Res", 22, CYAN, bold=True)
    add_textbox(slide, 1208, 738, 225, 36, "Bokeh chuẩn phim", 10.5, TEXT_MUTED)

    add_soft_box(slide, 1484, 650, 276, 148, radius=0.16)
    add_textbox(slide, 1512, 678, 220, 52, "300 dpi", 22, GOLD, bold=True)
    add_textbox(slide, 1512, 738, 225, 36, "Sắc nét khi chiếu lớn", 10.5, TEXT_MUTED)

    add_textbox(slide, 100, 955, 1720, 40, "Mẹo: Trong PowerPoint hoặc Keynote, chọn cả 4 slide → Transitions → chọn Morph để các khối kính chuyển động mượt mà.", 10.5, TEXT_MUTED, align=PP_ALIGN.CENTER)
    add_fade_transition(slide)


def main():
    prs = Presentation()
    prs.slide_width = Inches(SLIDE_W_IN)
    prs.slide_height = Inches(SLIDE_H_IN)

    build_slide_1(prs)
    build_slide_2(prs)
    build_slide_3(prs)
    build_slide_4(prs)

    prs.save(str(OUT_PPTX))
    print(f"[OK] Saved {OUT_PPTX} ({OUT_PPTX.stat().st_size // 1024} KB | {len(prs.slides)} slides)")


if __name__ == "__main__":
    main()
