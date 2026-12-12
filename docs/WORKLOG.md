# Nhật ký công việc

Nhật ký chính duy nhất, giữ ≤ 3 mục mới nhất. Mục cũ nguyên văn ở `docs/archive/` ([trước 10/11](archive/WORKLOG-2026-11-03-VIEC_CAN_LAM-muc-F.md)); tóm tắt bền vững ở [COMPLETED](COMPLETED.md); quy trình ở [WORKFLOW](WORKFLOW.md).

## 12/12/2026 · E2 · Sửa hiển thị và triển khai Preview · codex/vac-plan-20261212
- `b20deb9` chuyển biểu tượng chi phí và phản hồi sang chữ trong bảng Việc. [Bằng chứng và phiếu thử](qa/P2-WEB-E2-2026-12-12.md).
- Typecheck, build, 546 test, 26 lượt Godot và 6 lượt Chrome đạt sau khi chạy lại hai ca 1280×720. Vercel Preview READY, khớp 11 tệp nguồn, Production P1 không đổi.
- Chờ máy thật. Chưa merge main, không đổi DB hay luật. [Mục cũ nguyên văn](archive/WORKLOG-2026-12.md).

## 12/12/2026 · E1 · Kiểm Web P2 · codex/vac-plan-20261212
- Từ main `3f9ca32`, xuất P2 cục bộ, kiểm tệp và WebGL2. Chạy chuột 1280×720 và chạm mô phỏng 844×390 trên Chrome. Thu, giao, nấu, ăn và mở lại Kho khớp. [Phạm vi và SHA-256](qa/P2-WEB-2026-12-12.md).
- 546 test, typecheck, build, kiểm GLB và 26 lượt Godot có đồ họa đạt. Chỉ kiểm phần nâng cao trên Web qua cầu nối, có ca riêng trong Godot.
- Còn lỗi biểu tượng chi phí và búa khi sửa Bếp trên Web. Tiếp E2 trên thiết bị thật. Chưa deploy hay sửa P1, gameplay và DB. [Mục cũ nguyên văn](archive/WORKLOG-2026-12.md).

## 12/12/2026 · Lập kế hoạch từ main · codex/vac-plan-20261212
- Đối chiếu `3f9ca32` với gói Preview, script xuất Web, kiểm trình duyệt, phiếu QA và cổng P1-12. Bài kiểm quà bị ghét trên nhánh local trùng nội dung trên main.
- [Kế hoạch E1–E3](../VIEC_CAN_LAM.md#e1-kiểm-bản-web-p2-hiện-tại--done) ưu tiên kiểm thao tác Web và Kho sau khi tải lại. Đối chiếu D1 riêng khi có mã thật. Bản Windows dùng CRLF làm lệch kiểm tra bản ghim, kiểm lại trên bản LF từ Git.
- Chỉ lập kế hoạch. Chưa chạy game, thu số liệu, đổi luật, áp DB hay triển khai. Điểm tiếp tục là E1. [Mục cũ nguyên văn](archive/WORKLOG-2026-12.md).
