# Nhật ký công việc

Nhật ký chính duy nhất, giữ ≤ 3 mục mới nhất. Mục cũ nguyên văn ở `docs/archive/` ([trước 10/11](archive/WORKLOG-2026-11-03-VIEC_CAN_LAM-muc-F.md)); tóm tắt bền vững ở [COMPLETED](COMPLETED.md); quy trình ở [WORKFLOW](WORKFLOW.md).

## 12/12/2026 · Rà Đợt 1 và Chương 2 · codex/vac-plan-20261212
- Từ `40851a4`, [rà 23 ID và mục tiêu Gia Phả](qa/P2-DOT-1-CHUONG-2-2026-12-12.md). Thêm 32 ca cho engine, Việc và mở lại. Bảy loài có đường gieo hoặc thả qua Việc, ba loài có dòng Kho.
- Đạt 582 Vitest, typecheck, build, kiểm dữ liệu và tài liệu. Đọc mã giao diện, chưa chơi trên máy thật. Không thay luật, mở khóa, triển khai hay ghi DB.
- Tiếp theo bổ sung Kho. Chờ chốt lễ hội và cổng P1. [Mục cũ nguyên văn](archive/WORKLOG-2026-12.md).

## 12/12/2026 · ADR-003 · Chuyển nguồn · codex/vac-plan-20261212
- PO duyệt QD-45 sau `15fe4e0`. [Quy trình CSV](adr/ADR-003-mot-nguon-du-lieu.md) sinh TypeScript, SQL và tài liệu. Đã thêm bước kiểm tệp cũ trong CI.
- Đối chiếu trước và sau khớp 166 thực thể, 48 cây có mùa, 16 công thức, 38 dòng nguyên liệu. Hai seed giữ nguyên từng byte. Sinh từ thư mục trống đạt. Đổi thử lượng nguyên liệu bị phát hiện và không ghi đè.
- Typecheck, build, 550 Vitest, 8 bài kiểm Python, kiểm tài liệu, 11 tệp Web và cầu nối Bếp–Kho đạt cục bộ. Chưa merge, deploy hoặc ghi DB thật. Tiếp theo rà Đợt 1 và Chương 2. [Mục cũ nguyên văn](archive/WORKLOG-2026-12.md).

## 12/12/2026 · ADR-003 · Đối chiếu dữ liệu · codex/vac-plan-20261212
- Từ `d549742`, dữ liệu trùng main `3f9ca32`. Thêm lệnh `npm run audit:catalog` và [bảng duyệt](qa/ADR-003-DOI-CHIEU-2026-12-12.md). Đã tách ID thiếu, giá và XP, giá trần, nội dung và hiệu ứng.
- Đạt 7 bài kiểm đối chiếu, 546 Vitest, typecheck, build và kiểm tài liệu. Hai seed khớp code trên đĩa. Không kết nối DB thật, đổi luật, ghi seed hay triển khai.
- Chờ PO duyệt trước khi cập nhật CSV và chuyển nguồn. [Mục cũ nguyên văn](archive/WORKLOG-2026-12.md).
