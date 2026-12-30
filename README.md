# Satellite Map Documentary Video Skill (`Skill_video_bd`) — Cinema v2

Agent Skill để tự động tạo **video tài liệu bản đồ vệ tinh điện ảnh (Cinema v2)** — zoom vệ tinh, khoanh vùng tự vẽ, biến đổi địa giới cũ/mới chuẩn xác, thuyết minh giọng đọc Vbee kèm nhạc nền giao hưởng & SFX đồng bộ (dọc 9:16 cho TikTok/Reels/Shorts hoặc ngang 16:9), render siêu tốc bằng **[seek2mp4](https://github.com/TongDucThanhNam/seek2mp4)**.

## Điểm mới ở phiên bản Cinema v2

- **Ranh giới hành chính 2 nguồn (Chống nhầm xã cũ ↔ phường mới sau sáp nhập 2025)**:
  - Hỗ trợ trực tiếp **`--source gadm41`** trong `fetch_boundary.py` để trích xuất **đầy đủ 100% các xã/phường tiền-2025** của cả huyện/thị xã/thành phố (xuất hàng loạt bằng `--export-dir`), kèm kiểm tra đối chiếu diện tích & tâm (`--compare-with`) để không bao giờ vẽ nhầm đa giác phường mới 2025 cho tên xã cũ.
  - Hỗ trợ **`--source osm`** cho ranh giới hiện hành sau 01/07/2025 và tự động phát hiện đường biên lãnh hải ngoài khơi đối với các tỉnh ven biển.
- **Khung hình Điện ảnh Trầm hùng & Sạch tuyệt đối**:
  - **Bỏ thanh timeline** và **bỏ hộp phụ đề đáy** để bản đồ vệ tinh thoáng 100%.
  - **Tiêu đề tự do (`setFreeTitle`)**: đặt lệch linh hoạt vào các góc thoáng của từng cảnh thay vì căn giữa cứng nhắc.
  - **Nhãn dính trực tiếp vào tọa độ bản đồ (`drawMapPinnedCallouts`)**: có điểm neo sáng + đường dẫn mảnh tự trượt theo camera + thuật toán tự giãn chống đè chữ khi hiển thị đồng thời nhiều xã/phường.
  - **Lớp khí quyển & hiệu ứng động xác định (deterministic)**: mây/sương núi trôi parallax, ánh sáng địa hình nổi khối, bụi lửa chiến trường nhẹ, viền mảnh cho xã huyện lân cận, và tia sáng hội tụ sáp nhập.
- **Quy trình Kiểm chứng Sử liệu Bắt buộc (`references/historical-fact-check.md`)**: checklist đối chiếu nguồn sử liệu chính thống, tách bạch chính sử vs. truyền thuyết (*"tương truyền"*), tách rõ mốc sáng tác/quyết định vs. khắc bia/hiệu lực trước khi tổng hợp giọng đọc Vbee.

## Tính năng cốt lõi

- **Tải ảnh vệ tinh đa tầng tự động** (`z5` → `z20`) từ Google Satellite (`lyrs=s`, sạch chữ) và ghép thành các atlas khu vực nhỏ gọn, có fallback tầng cha khi gặp ô biển 404.
- **Chuyển động camera mượt chuẩn điện ảnh**: zoom logarit đồng bộ tỉ lệ (Google Earth style) và bay vòng cung parabol (arc-flight) giữa các địa danh.
- **Giọng đọc tiếng Việt Vbee TTS + Mix âm thanh đa tầng**: tự động cắt khoảng lặng, chuẩn hóa `-16 LUFS`, xuất `audio_timeline.json` khớp từng chặng video đến từng mili-giây, hỗ trợ trộn nhạc nền giao hưởng (sidechain ducking) + SFX đồng bộ từng animation.
- **Render đa luồng bằng `seek2mp4`**: kiểm duyệt nhanh `1 fps` trước khi xuất bản chính thức `1080×1920 @ 60 fps` ghép sẵn âm thanh `AAC 48kHz`.

## Cấu trúc thư mục

```text
Skill_video_bd/
├── SKILL.md                             # Hướng dẫn chuẩn Cinema v2 cho AI Agent
├── README.md                            # Tài liệu sử dụng
├── scripts/
│   ├── setup_seek2mp4.sh                # Cài đặt ffmpeg, font Noto tiếng Việt, Python libs và seek2mp4
│   ├── fetch_boundary.py                # Tải ranh giới OSM (mới) & GADM 4.1 (tiền-2025) + kiểm tra chống nhầm
│   ├── build_tile_atlases.py            # Tải song song tile vệ tinh z5–z20 và ghép atlas
│   └── generate_vbee_voiceover.py       # Tạo giọng đọc Vbee theo từng chặng + trộn file master + timeline JSON
├── templates/
│   └── scene_template.html              # Mẫu Cinema v2: không timeline, không phụ đề đáy, nhãn dính tọa độ & khí quyển
└── references/
    ├── historical-fact-check.md         # Quy trình bắt buộc kiểm chứng sử liệu & ranh giới cũ/mới
    ├── camera-math.md                   # Công thức Web Mercator, pan-zoom theo tỉ lệ và bay vòng cung
    └── vbee-and-seek2mp4-notes.md       # Các lưu ý kỹ thuật quan trọng về Vbee API và seek2mp4
```

## Cài đặt làm Skill cho Agent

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

## Ví dụ sử dụng nhanh `fetch_boundary.py`

```bash
# 1. Xuất đầy đủ TẤT CẢ xã/phường cũ (tiền-2025) của TP Tam Điệp từ GADM 4.1
python3 scripts/fetch_boundary.py \
  --source gadm41 --level 3 \
  --province "Ninh Bình" --district "Tam Điệp" \
  --export-dir workspace/old_units

# 2. Tải ranh giới phường mới sau 01/07/2025 từ OpenStreetMap
python3 scripts/fetch_boundary.py \
  --source osm \
  --query "Phường Trung Sơn, Ninh Bình, Vietnam" \
  --out workspace/trung_son_new.geojson
```
