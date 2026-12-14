# Nhật ký công việc

Nhật ký chính duy nhất, giữ ≤ 3 mục mới nhất. Mục cũ nguyên văn ở `docs/archive/` ([trước 10/11](archive/WORKLOG-2026-11-03-VIEC_CAN_LAM-muc-F.md)); tóm tắt bền vững ở [COMPLETED](COMPLETED.md); quy trình ở [WORKFLOW](WORKFLOW.md).

## 14/12/2026 · Kéo bản đồ và Bếp · codex/p2-mobile-frames
- `9bbc55f` cập nhật theo ô, gom tính camera và tiếp tục kéo sau khi nhấc một ngón. [Preview và kiểm Bếp](qa/P2-TOUCH-2026-12-14.md).
- Đạt 595 Vitest, build, 10 lượt Godot và 6 lượt Chrome sau khi sửa mô phỏng nhả chuột. Chờ đo máy thật. Chưa merge hoặc đổi production.

## 14/12/2026 · Đo nhịp khung hình P2 · codex/p2-mobile-frames
- Từ main `fe4fed9`, thêm nút đo trên bản Web phục vụ [thử thiết bị](qa/P2-FRAMES-2026-12-14.md). Giữ nguyên giao diện khi không bật.
- Preview `116a6ad` đạt kiểm kiểu, 595 Vitest, build, kiểm gói và hai cỡ Chrome. Đã sửa lỗi Node khi thiếu DOM. Còn thử Safari iPhone và Chrome Android trên máy thật. Chưa merge hoặc đổi production.

## 14/12/2026 · Vật liệu và nhân vật P2 · codex/p2-chapter2-fixture
- PO yêu cầu tăng chi tiết công trình, texture và dáng đi. `d514ce5` thêm vật liệu theo bề mặt, mái ngói so le, biển, cửa và người làm vườn có khớp. [Ảnh và kiểm thử](qa/P2-HARVEST-2026-12-14.md).
- Đã sửa lỗi biên dịch shader cỏ khi xuất Web. Kiểm bước chân và giảm chuyển động trong bài Chuồng. Đạt 593 Vitest, 28 lượt Godot và 16 lượt Chrome. Chưa đo trên điện thoại thật, chưa merge hoặc triển khai.
