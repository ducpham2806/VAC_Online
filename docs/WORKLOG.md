# Nhật ký công việc

Nhật ký chính duy nhất, giữ ≤ 3 mục mới nhất. Mục cũ nguyên văn ở `docs/archive/` ([trước 10/11](archive/WORKLOG-2026-11-03-VIEC_CAN_LAM-muc-F.md)); tóm tắt bền vững ở [COMPLETED](COMPLETED.md); quy trình ở [WORKFLOW](WORKFLOW.md).

## 12/12/2026 · E3 · Bếp Củi 3D · codex/vac-plan-20261212
- PO yêu cầu tích hợp trước mốc máy thật. `9bf2a2f` dùng chung cảnh Bếp trên bản đồ và trong phòng, thêm nắp, hơi, giảm chuyển động và đúng bát khi chín.
- [Phiếu, ảnh và Preview](qa/P2-BEP-CUI-3D-2026-12-12.md). 546 test, typecheck, build, 261 kiểm GLB, 26 lượt Godot, WebGL2 và 6 lượt Chrome đạt. Đã sửa lỗi đọc biên nhận trong bài kiểm mới.
- Chờ duyệt bố cục và hai máy thật. Chưa merge, không sửa luật, DB hay Production P1. [Mục cũ nguyên văn](archive/WORKLOG-2026-12.md).

## 12/12/2026 · E2 · Sửa hiển thị và triển khai Preview · codex/vac-plan-20261212
- `b20deb9` chuyển biểu tượng chi phí và phản hồi sang chữ trong bảng Việc. [Bằng chứng và phiếu thử](qa/P2-WEB-E2-2026-12-12.md).
- Typecheck, build, 546 test, 26 lượt Godot và 6 lượt Chrome đạt sau khi chạy lại hai ca 1280×720. Vercel Preview READY, khớp 11 tệp nguồn, Production P1 không đổi.
- Chờ máy thật. Chưa merge main, không đổi DB hay luật. [Mục cũ nguyên văn](archive/WORKLOG-2026-12.md).

## 12/12/2026 · E1 · Kiểm Web P2 · codex/vac-plan-20261212
- Từ main `3f9ca32`, xuất P2 cục bộ, kiểm tệp và WebGL2. Chạy chuột 1280×720 và chạm mô phỏng 844×390 trên Chrome. Thu, giao, nấu, ăn và mở lại Kho khớp. [Phạm vi và SHA-256](qa/P2-WEB-2026-12-12.md).
- 546 test, typecheck, build, kiểm GLB và 26 lượt Godot có đồ họa đạt. Chỉ kiểm phần nâng cao trên Web qua cầu nối, có ca riêng trong Godot.
- Còn lỗi biểu tượng chi phí và búa khi sửa Bếp trên Web. Tiếp E2 trên thiết bị thật. Chưa deploy hay sửa P1, gameplay và DB. [Mục cũ nguyên văn](archive/WORKLOG-2026-12.md).
