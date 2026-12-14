# Thành quả tháng 12/2026

## 03/12/2026 · Gộp mẫu 3D VAC P2
- Năm mẫu rời gồm ba phần Điền chủ và hai mẫu Bếp.
- Không đổi luật hay tuyến chơi.
- [Phiếu nghiệm thu và ref](../qa/P2-ART-BACKLOG-MERGE-2026-12-03.md).

## 03/12/2026 · Gom bàn giao VAC P2
- Thêm 10 đầu ra đã kiểm.
- Bàn soạn được kiểm cao độ bát.
- Mẫu rời chờ gắn cảnh.
- [Phạm vi và bằng chứng](../qa/P2-REVIEWED-ADDENDUM-2026-12-03.md).

## 01/12/2026 · Bản chơi thử P2
- Gom năm GLB Bếp, Vườn, Ao và hồi quy P2.
- Xuất Godot Web 4.7.2; kiểm 11 tệp và bridge. Chờ WebGL2 và máy thật.
- [Cách xuất và kiểm](../../prototypes/vac-low-poly/README.md#xuất-web-cho-vercel-preview).

## Hoạt ảnh nông trại Godot · 19/11/2026 · codex/godot-living-farm-animation
- Theo prompt nguồn và AR-30. Gà/vịt nghỉ và bước. Cá xoay theo cung nhảy.
- Điền chủ đi bốn hướng theo mẫu Walk của PO. NPC nhấc chân, cây/lúa có gió.
- F6 `godot/animation_preview.tscn` xem riêng.
- Motion 35/35, Chương 1 50/50, P1-9 41/41, Chrome hai cỡ qua.
- Typecheck, 305 test, build, test art qua. Đã merge, chưa phát hành.
- [Scene nông trại đã merge](COMPLETED-2026-11.md). Tiếp LT-14.

## Gói staging Web/PWA · 19/11/2026 · codex/godot-pwa-staging-qa
- Hai client cùng commit, một origin, có mã bản dựng và checksum.
- Staging: `3fb5ea0 → e26571b`, `ca63b20 → 5687b0e`, `5687b0e → d325444`.
- Chrome/WebKit giữ phiên qua Godot và quay lui Phaser trên Vercel Preview.
- Mở lại offline, đồng bộ hàng chờ qua Phaser, 317 test và build qua.
- PO thử `d325444` trên iPhone/Android thật, đạt 5/5 mỗi máy. Safari và icon tách phiên.
- URL chính P1 đã sang Godot. [Phiếu nghiệm thu](../qa/GODOT-PWA-STAGING-2026-11-19.md).

## 12/12/2026 · Kế hoạch từ main `3f9ca32`
- Đã đối chiếu QD-42 đến QD-44 với mã xuất Web và phiếu QA.
- [Việc tiếp theo](../../VIEC_CAN_LAM.md#e1-kiểm-bản-web-p2-hiện-tại--done) gồm kiểm thao tác và mở lại Kho.
- Tách kết quả P1-12 khỏi bản thử P2.
- Chưa thử thiết bị hay triển khai bản mới.

## 12/12/2026 · E1 · Kiểm P2 từ main `3f9ca32`
- [Phiếu Web](../qa/P2-WEB-2026-12-12.md) kèm mã băm 11 tệp.
- Chrome mở và vẽ WebGL2 ở hai cỡ.
- Kho sau tải lại khớp hai lượt thử mỗi cỡ.
- Godot có đồ họa đạt 26/26 lượt.
- Lỗi biểu tượng sửa Bếp trên Web còn mở. Chưa deploy. Chờ E2.

## 12/12/2026 · E2 · Bảng Việc và Preview P2
- `b20deb9` sửa chữ chi phí và thông báo trên Web.
- 33/33 kiểm xác nhận mỗi cỡ. Hồi quy đạt sau chạy lại.
- [Phiếu và bản dựng](../qa/P2-WEB-E2-2026-12-12.md) đã đối chiếu với Vercel.
- Production P1 giữ nguyên.
- Chờ thử trên hai điện thoại thật.

## 12/12/2026 · ADR-003 · Đối chiếu catalog
- [Bảng duyệt](../qa/ADR-003-DOI-CHIEU-2026-12-12.md) tách 20 ID thiếu và 43 ô giá hoặc XP.
- Phân loại riêng 34 trần giá, văn bản và năng lượng.
- Hai seed khớp code. Đạt 7 bài kiểm đối chiếu.
- Chưa đổi nguồn. Chờ PO duyệt.

## 12/12/2026 · ADR-003 · CSV làm nguồn chuẩn
- PO duyệt QD-45. Đã sinh [catalog](../generated/catalog.md) và công thức từ CSV.
- Dữ liệu game và hai seed khớp bản trước.
- Thêm kiểm tự động khi CSV và đầu ra lệch nhau.
- Đạt 550 Vitest và 8 bài kiểm Python. Chưa triển khai.

## 12/12/2026 · Rà Đợt 1
- [Bảng 23 loài](../qa/P2-DOT-1-CHUONG-2-2026-12-12.md) phân biệt 21 loài phù hợp Bắc Bộ.
- Bảy vòng qua Việc giữ tồn khi mở lại.
- Hai mục tiêu Chương 2 đạt, nhận thưởng vẫn khóa.
- 32 ca mới đạt. Chưa mở nội dung.

## 12/12/2026 · E3 · Bếp Củi 3D
- `9bf2a2f` dùng chung mô hình ở bản đồ và trong phòng.
- Hơi và nắp nồi có chế độ giảm chuyển động.
- Mẹt hiện đúng cơm hoặc canh. Nhận xong, tải lại Kho khớp.
- [Bằng chứng và Preview](../qa/P2-BEP-CUI-3D-2026-12-12.md). Chờ máy thật và duyệt bố cục.

## 12/12/2026 · Kho P2
- [Kho](../qa/P2-KHO-2026-12-12.md) hiện đủ bảy loài đã thu qua Việc.
- Hai cột vừa màn hình ngang, giữ số 0 khi hết hàng.
- Nấu canh trừ đúng cá, cải và hành. Rau Muống và Ngô giữ nguyên.
- Đã kiểm bản lưu sau khi mở lại. Chờ điện thoại thật.

## 13/12/2026 · Vườn và Chuồng 3D
- [Ngô, Cải và Gà Ri](qa/P2-LUONG-GA-RI-2026-12-13.md) dùng GLB theo từng ô.
- Luống có số ô, lịch chín và nút thu. Hai ô lúa giữ nguyên.
- Trứng theo lứa, gà theo ô đã thả.
- Đã kiểm ở hai cỡ trên máy tính. Chờ điện thoại thật.

## 13/12/2026 · Server và lưu Chương 2
- [Luật thưởng](qa/P2-SERVER-CH2-2026-12-13.md) dùng chung cho hồ sơ thử và máy chủ P2 cục bộ.
- Giữ khóa P1 và tách hồ sơ.
- Ba lần khởi động lại, một lần trả thưởng khi nhận đồng thời.
- 20 mốc lưu cũ giữ nguyên tiến độ. Chưa thử trên DB thật.

## 13/12/2026 · Chương 2 thử riêng
- [Gia Phả](qa/P2-CHUONG-2-2026-12-13.md) hiện tiến độ vét và bón bùn.
- Đủ cấp 3, đã nhận Chương 1 và đủ hai mục tiêu mới chọn hướng.
- Giữ lựa chọn từng chương, không trả thưởng trùng sau mở lại.
- Bản thường vẫn khóa. Không thay P1 hoặc DB.

## 14/12/2026 · Nông trại liền cảnh
- [Ảnh P2](qa/P2-LAND-2026-12-14.md) trên máy tính.
- Chạm công trình để đổi thao tác cùng camera.
- Ô đất theo bản lưu, vàng và thể lực theo phiên.
- Hồ sơ mẫu riêng có sẵn vật nuôi và cây trồng.

## 14/12/2026 · Chi tiết nông trại
- [Ảnh và bài kiểm](qa/P2-HARVEST-2026-12-14.md).
- Ngói, gỗ, đá và vải có vân riêng.
- Kho và Chuồng có huy hiệu riêng.
- Nông dân bước, dừng, vẫy tay và quay đầu.
- Giảm chuyển động giữ tư thế đứng.

## 14/12/2026 · Đo nhịp khung hình P2
- [Phiếu đo trên trình duyệt](qa/P2-FRAMES-2026-12-14.md).
- Bật theo URL và bấm đo trên bản Web.
- Ghi FPS, P95 và số khoảng khung hình dài.
- Hủy mẫu khi đổi tab hoặc đổi kích thước.
- Mẫu chỉ ở trong bộ nhớ.

## 14/12/2026 · Cảm ứng P2
- [Kiểm Bếp](qa/P2-TOUCH-2026-12-14.md).
- Giữ ô không đổi.
- Thu phóng theo tâm hai ngón.
- Nhấc một ngón để kéo tiếp.
- Kiểm cơm và canh sau tải lại.

## 14/12/2026 · Luống màu
- [Ảnh và kiểm Vườn](qa/P2-GREENS-2026-12-14.md).
- Thêm Rau Muống và Hành Lá vào Vườn.
- Cây lớn theo trạng thái ô.
- Thu theo số ô, giữ ô bên cạnh.
- Mở lại kiểm tồn Kho.

## 14/12/2026 · Chạm ô
- [Bảng theo ô](qa/P2-PLOT-2026-12-14.md).
- Chọn giống theo ô và mùa.
- Xem vàng còn lại trước khi gieo.
- Tưới hoặc bón khi đủ điều kiện.
- Thu cây chín theo ô.
