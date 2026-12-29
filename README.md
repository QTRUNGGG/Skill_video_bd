# Satellite Map Documentary Video Skill (`Skill_video_bd`)

Agent Skill để tự động tạo **video bản đồ vệ tinh zoom-in + khoanh vùng tự vẽ + thuyết minh giọng đọc Vbee** (dọc 9:16 cho TikTok/Reels/Shorts hoặc ngang 16:9), render siêu tốc bằng **[seek2mp4](https://github.com/TongDucThanhNam/seek2mp4)**.

## Tính năng chính

- **Tải ảnh vệ tinh đa tầng tự động** (`z5` → `z20`) từ Google Satellite (`lyrs=s`, sạch chữ) và ghép thành các atlas khu vực nhỏ gọn, có fallback tầng cha khi gặp ô biển 404.
- **Lấy ranh giới hành chính chuẩn OpenStreetMap (Nominatim)** và tự động cắt đường biên lãnh hải ngoài khơi đối với các tỉnh ven biển.
- **Chuyển động camera mượt chuẩn điện ảnh**:
  - Zoom logarit đồng bộ tỉ lệ (Google Earth style) không bị giật/lệch tâm ở mức zoom cao.
  - Bay vòng cung parabol (arc-flight) giữa các địa danh lịch sử.
  - Đường viền phát sáng tự vẽ chạy đều theo chiều dài cung kèm đốm sáng dẫn đầu, phủ màu mờ bên trong và làm dịu vùng xung quanh.
- **Giọng đọc tiếng Việt Vbee TTS** tự động cắt khoảng lặng, chuẩn hóa âm lượng `-16 LUFS`, xuất `audio_timeline.json` khớp từng chặng video đến từng mili-giây.
- **Render đa luồng bằng `seek2mp4`**: hỗ trợ kiểm duyệt nhanh `1 fps` trước khi xuất bản chính thức `1080×1920 @ 60 fps` ghép sẵn âm thanh `AAC 48kHz`.

## Cấu trúc thư mục

```text
Skill_video_bd/
├── SKILL.md                          # Hướng dẫn chuẩn cho AI Agent (Antigravity / Claude Code / Codex / Cursor)
├── README.md                         # Tài liệu sử dụng
├── scripts/
│   ├── setup_seek2mp4.sh             # Cài đặt ffmpeg, font Noto tiếng Việt, Python libs và seek2mp4
│   ├── fetch_boundary.py             # Tải ranh giới OSM GeoJSON + làm sạch đường bờ biển
│   ├── build_tile_atlases.py         # Tải song song tile vệ tinh z5–z20 và ghép atlas
│   └── generate_vbee_voiceover.py    # Tạo giọng đọc Vbee theo từng chặng + trộn file master + timeline JSON
├── templates/
│   └── scene_template.html           # Mẫu trang HTML5 Canvas + DOM dùng window.seek(t) cho seek2mp4
└── references/
    ├── camera-math.md                # Công thức Web Mercator, pan-zoom theo tỉ lệ và bay vòng cung
    └── vbee-and-seek2mp4-notes.md    # Các lưu ý kỹ thuật quan trọng về Vbee API và seek2mp4
```

## Cài đặt làm Skill cho Agent

### Antigravity / Workspace Skill
Clone vào thư mục skills của dự án hoặc global config:

```bash
# Workspace skill
git clone https://github.com/QTRUNGGG/Skill_video_bd.git .agents/skills/satellite-map-video

# Hoặc Global skill (Antigravity)
git clone https://github.com/QTRUNGGG/Skill_video_bd.git ~/.gemini/config/skills/satellite-map-video

# Hoặc Claude Code global skill
git clone https://github.com/QTRUNGGG/Skill_video_bd.git ~/.claude/skills/satellite-map-video
```

### Khởi tạo môi trường render (Linux / Ubuntu 24.04)

```bash
bash scripts/setup_seek2mp4.sh
```

### Biến môi trường cho giọng đọc Vbee (tùy chọn)

- `TTS_API_KEY`: Bearer token từ bảng điều khiển Vbee.
- `VBEE_APP_ID_RAW`: App ID của ứng dụng Vbee (dùng trong JSON body khi gọi `https://vbee.vn/api/v1/tts`).

## Ví dụ prompt gọi Skill

> *"Dùng skill satellite-map-video tạo video dọc 9:16 zoom từ vệ tinh Việt Nam vào Cố đô Hoa Lư (Ninh Bình), khoanh vùng các di tích Đền Vua Đinh, Đền Vua Lê kèm giọng đọc Vbee kể lịch sử triều Đinh – Tiền Lê."*
