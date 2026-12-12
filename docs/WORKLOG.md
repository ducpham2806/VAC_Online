# Nhật ký công việc

Nhật ký chính duy nhất, giữ ≤ 3 mục mới nhất. Mục cũ nguyên văn ở `docs/archive/` ([trước 10/11](archive/WORKLOG-2026-11-03-VIEC_CAN_LAM-muc-F.md)); tóm tắt bền vững ở [COMPLETED](COMPLETED.md); quy trình ở [WORKFLOW](WORKFLOW.md).

## 12/12/2026 · Kho P2 · codex/vac-plan-20261212
- `1e609fd` bổ sung Rau Muống, Ngô, Hành và Cải. [Phiếu và ảnh](qa/P2-KHO-2026-12-12.md). Kho và HTX lấy số từ cùng bản lưu.
- Đạt 583 Vitest, typecheck, build, kiểm dữ liệu, 26 lượt Godot và 6 lượt Chrome. Bổ sung kiểm tra bảng Việc đã tải trước khi đọc số ô sau một lượt quá hạn.
- Tiếp theo nối mô hình cây và Gà Ri. Chờ thử máy thật. Chưa merge, deploy hay ghi DB. [Mục cũ nguyên văn](archive/WORKLOG-2026-12.md).

## 12/12/2026 · Rà Đợt 1 và Chương 2 · codex/vac-plan-20261212
- Từ `40851a4`, [rà 23 ID và mục tiêu Gia Phả](qa/P2-DOT-1-CHUONG-2-2026-12-12.md). Thêm 32 ca cho engine, Việc và mở lại. Bảy loài có đường gieo hoặc thả qua Việc, ba loài có dòng Kho.
- Đạt 582 Vitest, typecheck, build, kiểm dữ liệu và tài liệu. Đọc mã giao diện, chưa chơi trên máy thật. Không thay luật, mở khóa, triển khai hay ghi DB.
- Tiếp theo bổ sung Kho. Chờ chốt lễ hội và cổng P1. [Mục cũ nguyên văn](archive/WORKLOG-2026-12.md).

## 12/12/2026 · ADR-003 · Chuyển nguồn · codex/vac-plan-20261212
- PO duyệt QD-45 sau `15fe4e0`. [Quy trình CSV](adr/ADR-003-mot-nguon-du-lieu.md) sinh TypeScript, SQL và tài liệu. Đã thêm bước kiểm tệp cũ trong CI.
- Đối chiếu trước và sau khớp 166 thực thể, 48 cây có mùa, 16 công thức, 38 dòng nguyên liệu. Hai seed giữ nguyên từng byte. Sinh từ thư mục trống đạt. Đổi thử lượng nguyên liệu bị phát hiện và không ghi đè.
- Typecheck, build, 550 Vitest, 8 bài kiểm Python, kiểm tài liệu, 11 tệp Web và cầu nối Bếp–Kho đạt cục bộ. Chưa merge, deploy hoặc ghi DB thật. Tiếp theo rà Đợt 1 và Chương 2. [Mục cũ nguyên văn](archive/WORKLOG-2026-12.md).
