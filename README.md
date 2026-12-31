# Satellite Map Documentary & Liquid Glass Video Skill (`Skill_video_bd`) — v3

Agent Skill để tự động tạo **video bản đồ vệ tinh dọc 9:16 (Liquid Glass v3)** hoặc **phim tài liệu bản đồ điện ảnh (Cinema v2)** — zoom vệ tinh mượt, khoanh vùng hành chính chuẩn xác tiền/hậu 2025, thẻ kính trong suốt Liquid Glass (`backdrop-filter`), lời thoại kể chuyện Vbee Thanh Long / Anh Khôi, nhạc nền & SFX thật từ Mixkit, và render đa luồng 60 fps siêu ổn định bằng **[seek2mp4](https://github.com/TongDucThanhNam/seek2mp4)**.

## Điểm mới ở phiên bản v3 (Mobile-First Liquid Glass & Clean Cartography)

- **Hệ thống thẻ kính trong suốt Liquid Glass (`templates/liquid_glass_9x16.html` + `templates/liquid_glass.css`)**:
  - Hiệu ứng kính lỏng trong suốt thực sự (`backdrop-filter: blur(26px) saturate(185%) brightness(0.84)` + viền sáng specular) để bản đồ vệ tinh mờ xuyên qua lớp kính mà chữ trắng `Be Vietnam Pro` vẫn cực kỳ sắc nét, dễ đọc trên điện thoại.
  - **Bỏ hoàn toàn thanh chương phía trên** để khung hình gọn và thoáng tối đa.
  - **Tuân thủ tuyệt đối vùng an toàn 9:16 (TikTok / Reels / Shorts Safe Zone)**: `top >= 200px`, `bottom >= 380px`, `left >= 60px`, `right >= 150px` (kèm công cụ kiểm định tự động `scripts/qa_safezone_overlay.py`).
  - **3 bố cục dọc luân phiên**: Full bản đồ + nhãn tọa độ kính mờ (Layout A), Bản đồ trên + Thẻ kính KPI/Biểu đồ động dưới (Layout B), Khung ảnh HD tư liệu kính mờ trên nền bản đồ Gaussian Blur 1/4-res siêu nhanh (Layout C).
- **Animation ranh giới tỉnh thành sạch, không vệt sáng (`drawCleanProvince` & `drawCleanRoute`)**:
  - Làm mượt đường biên đa giác bằng thuật toán Chaikin, tô nền trong suốt sắc nét kết hợp viền biên tập sắc cạnh — **loại bỏ hoàn toàn hiệu ứng glow, tia lửa hay vệt sáng rối mắt**.
  - Chuyển cảnh sáp nhập địa giới 2025 (`11 → 6` tỉnh hoặc xã/phường mới) bằng hiệu ứng hòa tan ranh giới cũ sang vùng màu mới gọn gàng.
- **Nhạc nền & SFX thật từ Mixkit (`scripts/mix_mixkit_audio.py`)**:
  - Tự động tải, chuẩn hóa RMS và crossfade mượt 3 bản nhạc nền tài liệu thật + 4 SFX bản quyền mở từ Mixkit, hòa âm cùng giọng đọc **Vbee Thanh Long** (`hn_male_thanhlong_talk_48k-fhg`) với `sidechaincompress` ducking `-21dB` và master `-15.5 LUFS`.
- **Render 60 fps phân đoạn nối tiếp không lo timeout (`scripts/render_chunked_60fps.sh`)**:
  - Hỗ trợ tham số `?offset=<sec>` ngay trong template HTML để render video 3–5 phút 60 fps thành các đoạn 27 giây, tự động bỏ qua đoạn đã xong và ghép lossless với `+faststart`.
- **Quy chuẩn kể chuyện dễ hiểu (`references/liquid-glass-and-storytelling.md`)**:
  - Tập trung giải thích **vì sao** theo mạch nhân quả đời thường cho người xem phổ thông, tránh văn phong báo cáo hành chính khô cứng và tránh từ ngữ hoa mỹ sáo rỗng.

## Bộ 7 Skill Tách Rời Độc Lập (Có thể gọi riêng hoặc phối tùy ý)

| Skill | Đường dẫn trong repo | Phạm vi (Tách biệt hoàn toàn) |
| :--- | :--- | :--- |
| **`cool-motion-video`** | [`skills/cool-motion-video/`](./skills/cool-motion-video/SKILL.md) | **Video Motion 9:16 & 16:9 (60fps · v2):** Dual-Mode Cool (Sáng Học Thuật & True Obsidian Dark `#06080B`, 0 màu nóng), font `Inter` đồng nhất, 0 thanh ngang, bố cục mở không spam thẻ, biểu đồ Spline phát sáng trên dot-matrix + laser crosshair, Radial Arcs, Dumbbell, vật lý Spring ColorOS/One UI/macOS |
| **`cool-deck-pptx`** | [`skills/cool-deck-pptx/`](./skills/cool-deck-pptx/SKILL.md) | **PowerPoint 16:9 100% Native Editable (`.pptx` · v2 Cardless):** Dual-Mode Cool (Sáng Học Thuật & True Obsidian Dark), font `Inter`, **0% spam thẻ bọc thông tin**, chữ watermark kiến trúc cỡ đại, góc hình học tối giản, biểu đồ vector Spline dot-matrix + laser crosshair / Arc / Dumbbell / Roadmap mở sửa trực tiếp trong PowerPoint + OOXML animations + Morph |
| **`news-press-highlight`** | [`skills/news-press-highlight/`](./skills/news-press-highlight/SKILL.md) | **Chụp Báo Thật & Highlight Không Lem (VN & Quốc tế · v2):** Tự chụp URL bài báo thật bằng Playwright (VnExpress, Tuổi Trẻ, CafeF, The Guardian, Reuters, BBC...), xóa sạch quảng cáo/cookie, đo chuẩn `fontSize` & cưỡng bức khoảng trắng sạch giữa các dòng (0% lem mực/chồng dòng), giấy trắng tinh sắc nét + quét highlight tông lạnh Ice Cyan / Mint (`mix-blend-mode: multiply` + `clip-path`) theo 3 chế độ (2.5D Tilt, Spotlight Zoom, Multi-Press Stack) cho Video 60fps & PPTX |
| **`satellite-map-video`** | [`SKILL.md`](./SKILL.md) (root) | Bản đồ vệ tinh đa tầng zoom, ranh giới OSM + GADM, đường nối hành lang, audio Vbee/Mixkit |
| **`liquid-glass-presentation`** | [`skills/liquid-glass-presentation/`](./skills/liquid-glass-presentation/SKILL.md) | **Độc lập nội dung & không dính bản đồ:** Thẻ kính lỏng Apple Liquid Glass, typography 9:16/16:9, 4 mẫu thẻ (Hero, KPI+Biểu đồ, Stack, Khung ảnh), Safe Zone QA + [Demo tương tác](./skills/liquid-glass-presentation/demos/demo_liquid_glass_presentation.html) |
| **`cinematic-blur-backdrop`** | [`skills/cinematic-blur-backdrop/`](./skills/cinematic-blur-backdrop/SKILL.md) | **Độc lập nội dung & không dính thẻ:** Blur hậu cảnh Gaussian 1/4-res 60fps, chuyển nét rack-focus cho Canvas, `<video>` và FFmpeg MP4, chống viền đen, Vignette + [Demo tương tác](./skills/cinematic-blur-backdrop/demos/demo_cinematic_blur_backdrop.html) |
| **`liquid-glass-pptx`** | [`skills/liquid-glass-pptx/`](./skills/liquid-glass-pptx/SKILL.md) | **Hybrid PowerPoint 16:9 (`.pptx`):** Nền kính lỏng khúc xạ CSS + Bokeh 1/4-res ghép với 100% chữ, KPI, biểu đồ thanh & badge native sửa trực tiếp trong PowerPoint / Google Slides |

## Cấu trúc thư mục

```text
Skill_video_bd/
├── SKILL.md                                     # Skill 1: satellite-map-video (v3 — Bản đồ vệ tinh)
├── README.md                                    # Tài liệu tổng quan
├── skills/
│   ├── cool-motion-video/                       # Skill 5: Video Motion 9:16 & 16:9 (Obsidian Dark & Light + Mixkit UI SFX)
│   │   ├── SKILL.md
│   │   ├── tokens/{design_tokens.json,tokens.css,tokens.py,sfx_catalog.json,build_tokens.py}
│   │   ├── templates/{motion_physics.js,video_9x16_starter.html,video_16x9_starter.html}
│   │   └── scripts/{render_video.py,mix_motion_sfx.py}
│   ├── cool-deck-pptx/                          # Skill 6: Cardless Native Editable 16:9 PowerPoint (.pptx)
│   │   ├── SKILL.md
│   │   ├── tokens/{design_tokens.json,tokens.css,tokens.py}
│   │   ├── templates/{cool_deck_light_16x9.pptx,cool_deck_dark_16x9.pptx,preview/}
│   │   └── scripts/build_cool_deck.py
│   ├── news-press-highlight/                    # Skill 7: Live Press Capture + Zero-Bleed Highlight + Foley SFX
│   │   ├── SKILL.md
│   │   ├── tokens/{design_tokens.json,tokens.css,tokens.py,sfx_catalog.json}
│   │   ├── templates/press_highlight_stage.html
│   │   └── scripts/{capture_article.py,mix_press_sfx.py,render_press_highlight.py}
│   ├── liquid-glass-presentation/               # Skill 2: Liquid Glass & Trình bày (độc lập nội dung)
│   │   ├── SKILL.md
│   │   ├── templates/
│   │   │   ├── liquid-glass.css
│   │   │   └── presentation-starter.html
│   │   ├── scripts/qa_safezone_overlay.py
│   │   └── demos/demo_liquid_glass_presentation.html
│   ├── cinematic-blur-backdrop/                 # Skill 3: Blur hậu cảnh & Rack-Focus (Canvas, <video>, FFmpeg)
│   │   ├── SKILL.md
│   │   ├── templates/
│   │   │   ├── blur-backdrop.js
│   │   │   └── blur-layers.css
│   │   └── demos/demo_cinematic_blur_backdrop.html
│   └── liquid-glass-pptx/                       # Skill 4: Hybrid Liquid Glass PowerPoint (.pptx)
│       ├── SKILL.md
│       ├── templates/
│       │   ├── liquid_glass_template_16x9.pptx  # File mẫu 4 slide 16:9 sửa chữ trực tiếp
│       │   └── preview/slide-1..4.png           # Ảnh mẫu đối chiếu QA
│       └── scripts/
│           ├── render_glass_plates.py
│           └── build_hybrid_pptx.py
├── scripts/
│   ├── setup_seek2mp4.sh                        # Cài đặt ffmpeg, font tiếng Việt, Python libs và seek2mp4
│   ├── fetch_boundary.py                        # Tải ranh giới OSM (mới) & GADM 4.1 (tiền-2025)
│   ├── build_tile_atlases.py                    # Tải song song tile vệ tinh z5–z20 và ghép atlas
│   ├── generate_vbee_voiceover.py               # Tạo giọng đọc Vbee (Thanh Long / Anh Khôi) + timeline JSON
│   ├── mix_mixkit_audio.py                      # Tải & hòa âm BGM + SFX Mixkit thật với sidechain ducking
│   ├── qa_safezone_overlay.py                   # Xuất bộ khung hình QA phủ lưới Safe Zone 9:16
│   └── render_chunked_60fps.sh                  # Render 60 fps phân đoạn có thể tiếp tục & ghép lossless
├── templates/
│   ├── liquid_glass_9x16.html                   # Mẫu v3: Liquid Glass 9:16, không thanh chương, ranh giới không vệt sáng
│   ├── liquid_glass.css                         # Hệ thống thiết kế CSS Liquid Glass trong suốt + biểu đồ động
│   └── scene_template.html                      # Mẫu Cinema v2 điện ảnh khí quyển cho phim sử liệu
└── references/
    ├── liquid-glass-and-storytelling.md         # Quy chuẩn Liquid Glass, bản đồ sạch & văn phong kể chuyện
    ├── historical-fact-check.md                 # Quy trình kiểm chứng dữ liệu & ranh giới cũ/mới
    ├── camera-math.md                           # Công thức Web Mercator, pan-zoom theo tỉ lệ & bay vòng cung
    └── vbee-and-seek2mp4-notes.md               # Lưu ý kỹ thuật về Vbee API, Mixkit và seek2mp4
```

## Cài đặt làm Skill cho Agent

```bash
# Cài toàn bộ bộ skill
git clone https://github.com/QTRUNGGG/Skill_video_bd.git .agents/skills/satellite-map-video

# Hoặc trích riêng từng skill độc lập vào Workspace / Global
cp -r .agents/skills/satellite-map-video/skills/cool-motion-video .agents/skills/
cp -r .agents/skills/satellite-map-video/skills/cool-deck-pptx .agents/skills/
cp -r .agents/skills/satellite-map-video/skills/news-press-highlight .agents/skills/
cp -r .agents/skills/satellite-map-video/skills/liquid-glass-presentation .agents/skills/
cp -r .agents/skills/satellite-map-video/skills/cinematic-blur-backdrop .agents/skills/
cp -r .agents/skills/satellite-map-video/skills/liquid-glass-pptx .agents/skills/
```

### Khởi tạo môi trường render (Linux / Ubuntu 24.04)

```bash
bash scripts/setup_seek2mp4.sh
```

### Biến môi trường cho giọng đọc Vbee

- `TTS_API_KEY`: Bearer token từ bảng điều khiển Vbee.
- `VBEE_APP_ID_RAW`: App ID của ứng dụng Vbee (truyền trong JSON body khi gọi `https://vbee.vn/api/v1/tts`).
