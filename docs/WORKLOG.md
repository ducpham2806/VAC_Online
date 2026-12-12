# Nhật ký công việc

Nhật ký chính duy nhất, giữ ≤ 3 mục mới nhất. Mục cũ nguyên văn ở `docs/archive/` ([trước 10/11](archive/WORKLOG-2026-11-03-VIEC_CAN_LAM-muc-F.md)); tóm tắt bền vững ở [COMPLETED](COMPLETED.md); quy trình ở [WORKFLOW](WORKFLOW.md).

## 12/12/2026 · ADR-003 · Đối chiếu dữ liệu · codex/vac-plan-20261212
- Từ `d549742`, dữ liệu trùng main `3f9ca32`. Thêm lệnh `npm run audit:catalog` và [bảng duyệt](qa/ADR-003-DOI-CHIEU-2026-12-12.md). Đã tách ID thiếu, giá và XP, giá trần, nội dung và hiệu ứng.
- Đạt 7 bài kiểm đối chiếu, 546 Vitest, typecheck, build và kiểm tài liệu. Hai seed khớp code trên đĩa. Không kết nối DB thật, đổi luật, ghi seed hay triển khai.
- Chờ PO duyệt trước khi cập nhật CSV và chuyển nguồn. [Mục cũ nguyên văn](archive/WORKLOG-2026-12.md).

## 12/12/2026 · E3 · Bếp Củi 3D · codex/vac-plan-20261212
- PO yêu cầu tích hợp trước mốc máy thật. `9bf2a2f` dùng chung cảnh Bếp trên bản đồ và trong phòng, thêm nắp, hơi, giảm chuyển động và đúng bát khi chín.
- [Phiếu, ảnh và Preview](qa/P2-BEP-CUI-3D-2026-12-12.md). 546 test, typecheck, build, 261 kiểm GLB, 26 lượt Godot, WebGL2 và 6 lượt Chrome đạt. Đã sửa lỗi đọc biên nhận trong bài kiểm mới.
- Chờ duyệt bố cục và hai máy thật. Chưa merge, không sửa luật, DB hay Production P1. [Mục cũ nguyên văn](archive/WORKLOG-2026-12.md).

## 12/12/2026 · E2 · Sửa hiển thị và triển khai Preview · codex/vac-plan-20261212
- `b20deb9` chuyển biểu tượng chi phí và phản hồi sang chữ trong bảng Việc. [Bằng chứng và phiếu thử](qa/P2-WEB-E2-2026-12-12.md).
- Typecheck, build, 546 test, 26 lượt Godot và 6 lượt Chrome đạt sau khi chạy lại hai ca 1280×720. Vercel Preview READY, khớp 11 tệp nguồn, Production P1 không đổi.
- Chờ máy thật. Chưa merge main, không đổi DB hay luật. [Mục cũ nguyên văn](archive/WORKLOG-2026-12.md).
