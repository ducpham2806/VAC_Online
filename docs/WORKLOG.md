# Nhật ký công việc

Nhật ký chính duy nhất, giữ ≤ 3 mục mới nhất. Mục cũ nguyên văn ở `docs/archive/` ([trước 10/11](archive/WORKLOG-2026-11-03-VIEC_CAN_LAM-muc-F.md)); tóm tắt bền vững ở [COMPLETED](COMPLETED.md); quy trình ở [WORKFLOW](WORKFLOW.md).

## 14/12/2026 · Vật liệu và nhân vật P2 · codex/p2-chapter2-fixture
- PO yêu cầu tăng chi tiết công trình, texture và dáng đi. `d514ce5` thêm vật liệu theo bề mặt, mái ngói so le, biển, cửa và người làm vườn có khớp. [Ảnh và kiểm thử](qa/P2-HARVEST-2026-12-14.md).
- Đã sửa lỗi biên dịch shader cỏ khi xuất Web. Kiểm bước chân và giảm chuyển động trong bài Chuồng. Đạt 593 Vitest, 28 lượt Godot và 16 lượt Chrome. Chưa đo trên điện thoại thật, chưa merge hoặc triển khai.

## 14/12/2026 · Mua đất và thao tác trên bản đồ · codex/p2-chapter2-fixture
- PO ưu tiên model, địa hình, kéo và thu phóng, báo thu hoạch, cử động và mở rộng bằng mua đất. `cb1565f` dùng lệnh khai hoang cùng mức phí hiện hành. [Ảnh và phiếu kiểm](qa/P2-VALLEY-2026-12-14.md).
- 593 Vitest, kiểm kiểu, build và 28 lượt Godot đạt. Chrome đã mua cả hai lô, gieo và tải lại ở hai cỡ. Lỗi nối nút mở đất phát hiện trong lượt đầu đã sửa.
- Chờ thử cảm ứng và tốc độ trên thiết bị thật. Chưa merge, đưa lên staging, production hay đổi DB.

## 14/12/2026 · Một thửa đất P2 · codex/p2-chapter2-fixture
- PO muốn thấy các công trình trên cùng đất và đổi kiểu model. `c037910` dựng mái ngói, giếng, vườn, cây và bảng thao tác liền cảnh. [Ảnh và kiểm thử](qa/P2-LAND-2026-12-14.md).
- Đã kiểm 28 lượt Godot, chuyển công trình trên Chrome ở hai kích thước, lưu và mở lại bản mẫu. Mẫu cục bộ tách cổng khỏi lượt mới.
- Chưa thử máy di động thật, đồng bộ staging hoặc phát hành. Chờ đánh giá bố cục và độ dễ đọc khi mở hết đất.
