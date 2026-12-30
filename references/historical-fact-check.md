# Quy trình Kiểm chứng Sử liệu & Địa giới (Bắt buộc trước khi Tạo Giọng đọc)

Mọi kịch bản phim tài liệu lịch sử – địa lý Việt Nam tạo bằng skill `satellite-map-video` **PHẢI** vượt qua checklist này **trước khi gọi Vbee TTS** và **trước khi render 60 fps**. Sai một địa danh hay vẽ nhầm một ranh giới cũ/mới sẽ làm mất hoàn toàn uy tín của cả video.

---

## 1. Nguồn Sử liệu & Pháp lý Ưu tiên

Chỉ xác thực mốc thời gian, nhân vật, chiến dịch và văn bản hành chính từ các nguồn uy tín sau (không suy diễn từ trí nhớ):

1. **Văn bản hành chính & sáp nhập**:
   - Cổng Xây dựng Chính sách, Pháp luật của Chính phủ (`xaydungchinhsach.chinhphu.vn`)
   - Cơ sở dữ liệu Quốc gia về Văn bản Pháp luật (`phapluat.gov.vn`, `vietlaw.quochoi.vn`)
   - Cổng Thông tin Điện tử tỉnh/thành phố & Tỉnh ủy (`*.gov.vn`, `tinhuy*.vn`)
2. **Lịch sử, quân sự, khảo cổ**:
   - Báo Quân đội Nhân dân (`qdnd.vn`), Báo Nhân Dân (`nhandan.vn`), Thông tấn xã Việt Nam (`vietnamplus.vn`)
   - Bảo tàng Lịch sử Quốc gia (`baotanglichsu.vn`), *Đại Nam nhất thống chí*, *Hoàng Lê nhất thống chí*
   - Báo địa phương chính thống (`bao*.org.vn`) và trang chính thức của doanh nghiệp/đơn vị lịch sử khi nhắc mốc kinh tế – công nghiệp.

---

## 2. Năm Lỗi Kinh điển Phải Kiểm tra Trước Khi Ghi âm

### Lỗi A — Tên địa danh / di chỉ không có thật
- Mỗi di chỉ khảo cổ, hang động, đền chùa, tuyến đường, nhà máy xuất hiện trong kịch bản **phải được tra cứu xác nhận có thật** kèm vị trí `(lat, lon)` thực tế.
- Không bao giờ ghép thêm tên "nghe quen tai" theo suy diễn. Nếu một vùng chỉ có 2 di chỉ khảo cổ nổi bật được xác thực (ví dụ **Thung Lang** và **Núi Ba** ở Tam Điệp), chỉ nêu đúng 2 di chỉ đó.

### Lỗi B — Nhầm mốc sáng tác / quyết định với mốc khắc bia / hiệu lực
- **Di tích có bia đá / sắc phong**: tách rõ năm sự kiện xảy ra với năm dựng bia (ví dụ: vua Thiệu Trị làm thơ *Quá Tam Điệp sơn* năm **1842**, khắc bia dựng nhà bia năm Thiệu Trị thứ 3 — **1843**).
- **Chia tách / hợp nhất tỉnh & đơn vị hành chính**:
  - Phân biệt rõ **ngày Quốc hội/UBTVQH thông qua nghị quyết** và **ngày chính thức đi vào hoạt động** (ví dụ: Quốc hội quyết định tách tỉnh Hà Nam Ninh ngày **26/12/1991**, tỉnh Ninh Bình chính thức tách ra hoạt động từ **01/04/1992**).
  - Dùng đúng động từ bản chất sự kiện (ví dụ **"tách ra"** khi tách khỏi tỉnh hợp nhất; **"hợp nhất / sáp nhập"** khi gộp đơn vị).

### Lỗi C — Đánh đồng đường cổ với quốc lộ hiện đại
- Nhiều tuyến **Đường Thiên Lý cổ** leo qua đèo hiểm trở (như Đèo Ba Dội), trong khi **Quốc lộ 1A hiện đại** đã được nắn thẳng từ thời Pháp thuộc hoặc sau này (như qua Dốc Xây). Khi mô tả cần tách rõ đoạn trùng và đoạn rẽ.

### Lỗi D — Không tách bạch Chính sử và Truyền thuyết dân gian
- Mọi giai thoại thần tích (như hiển linh giúp quân, cầu kế ở đền miếu) **bắt buộc** gắn cụm từ chỉ dấu như **"tương truyền"**, **"theo truyền thuyết dân gian"** để tách bạch rạch ròi với chính sử.

### Lỗi E — Nhầm Ranh giới Cũ (Tiền-2025) với Ranh giới Mới (Sau 01/07/2025) & Bỏ sót Xã/Phường
- **Bẫy OpenStreetMap sau 01/07/2025**: Sau đợt sắp xếp đơn vị hành chính năm 2025, OpenStreetMap đã cập nhật đa giác theo tên phường/xã **MỚI**. Nếu bạn truy vấn OSM cho tên một xã/phường trùng tên cũ–mới (ví dụ *"Phường Trung Sơn"*), OSM sẽ trả về **đa giác lớn đã gộp** — nếu dùng đa giác đó để minh họa cho xã cũ thành phần (như *Xã Đông Sơn cũ*), bản đồ sẽ **sai hoàn toàn**!
- **Giải pháp bắt buộc**:
  1. Dùng `scripts/fetch_boundary.py --source gadm41 --level 3 --province "<Tỉnh>" --district "<Huyện/TP cũ>" --export-dir workspace/old_units` để xuất **ĐẦY ĐỦ 100% các xã/phường tiền-2025** của huyện/thành phố đó — tuyệt đối không chỉ vẽ 2–3 phường rồi bỏ sót các xã/phường còn lại!
  2. Dùng `scripts/fetch_boundary.py --source osm --query "<Phường/Xã mới>"` cho ranh giới sau 01/07/2025.
  3. Chạy kiểm tra đối chiếu (`--compare-with`) để đảm bảo diện tích và tâm đa giác xã cũ khác rõ rệt với phường mới sau sáp nhập.
  4. Với các xã từ huyện lân cận sáp nhập vào một phường mới (theo Nghị quyết UBTVQH 2025), vẽ **viền mảnh & nhãn nhẹ** để giữ chuẩn pháp lý mà không làm loãng vùng lõi câu chuyện.

---

## 3. Bảng Tự duyệt Nhanh Trước Khi Chạy Vbee

- [ ] Mọi mốc năm & số hiệu nghị quyết/quyết định đã đối chiếu nguồn chính thống.
- [ ] Không còn địa danh/di chỉ nào chưa xác minh tồn tại và tọa độ.
- [ ] Truyền thuyết đã gắn từ *"tương truyền"* / *"dân gian kể lại"*.
- [ ] Đủ 100% các xã/phường cũ của thị xã/thành phố/huyện đang kể (lấy từ GADM 4.1), không vẽ nhầm polygon mới sang tên cũ.
- [ ] Ranh giới mới 2025 khớp từng khoản trong Nghị quyết UBTVQH.
