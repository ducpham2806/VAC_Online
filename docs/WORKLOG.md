# Nhật ký công việc

Nhật ký chính duy nhất, giữ ≤ 3 mục mới nhất. Mục cũ nguyên văn ở `docs/archive/` ([trước 10/11](archive/WORKLOG-2026-11-03-VIEC_CAN_LAM-muc-F.md)); tóm tắt bền vững ở [COMPLETED](COMPLETED.md); quy trình ở [WORKFLOW](WORKFLOW.md).

## 14/12/2026 · Luống màu · codex/p2-garden-greens
- Từ main `7e3c7d4`, [Vườn](qa/P2-GREENS-2026-12-14.md) ở `aeafd9c` nhận Rau Muống và Hành Lá. Dùng cùng lệnh thu và bản lưu.
- 595 Vitest đạt. Đã sửa kiểu dữ liệu dựng lá. Ca Godot mở Vườn lỗi lúc chạy song song, chạy lại riêng đạt 220/220 ở cả hai cỡ. Chưa kiểm máy thật, merge hay triển khai.

## 14/12/2026 · Kéo bản đồ và Bếp · codex/p2-mobile-frames
- `9bbc55f` cập nhật theo ô, gom tính camera và tiếp tục kéo sau khi nhấc một ngón. [Preview và kiểm Bếp](qa/P2-TOUCH-2026-12-14.md).
- Đạt 595 Vitest, build, 10 lượt Godot và 6 lượt Chrome sau khi sửa mô phỏng nhả chuột. Chờ đo máy thật. Chưa merge hoặc đổi production.

## 14/12/2026 · Đo nhịp khung hình P2 · codex/p2-mobile-frames
- Từ main `fe4fed9`, thêm nút đo trên bản Web phục vụ [thử thiết bị](qa/P2-FRAMES-2026-12-14.md). Giữ nguyên giao diện khi không bật.
- Preview `116a6ad` đạt kiểm kiểu, 595 Vitest, build, kiểm gói và hai cỡ Chrome. Đã sửa lỗi Node khi thiếu DOM. Còn thử Safari iPhone và Chrome Android trên máy thật. Chưa merge hoặc đổi production.
