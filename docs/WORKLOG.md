# Nhật ký công việc

Nhật ký chính duy nhất, giữ ≤ 3 mục mới nhất. Mục cũ nguyên văn ở `docs/archive/` ([trước 10/11](archive/WORKLOG-2026-11-03-VIEC_CAN_LAM-muc-F.md)); tóm tắt bền vững ở [COMPLETED](COMPLETED.md); quy trình ở [WORKFLOW](WORKFLOW.md).

## 13/12/2026 · Server thử Chương 2 · codex/p2-chapter2-fixture
- `58a8b0f` dùng chung luật chọn hướng, nhận thưởng và sổ giao dịch. [Phiếu kiểm](qa/P2-SERVER-CH2-2026-12-13.md). PO yêu cầu commit và push sau mỗi lượt làm việc.
- Đạt 593 Vitest, typecheck, build, 28 lượt Godot, 10 lượt Chrome, CI, kiểm 20 bản lưu cũ và ba lần khởi động lại. Hai yêu cầu đồng thời chỉ nhận một lần trên cùng server thử.
- Còn kiểm tài khoản và giao dịch trên staging. Chưa merge, deploy hay ghi DB thật. [Mục cũ nguyên văn](archive/WORKLOG-2026-12.md).

## 13/12/2026 · Gia Phả Chương 2 · codex/p2-chapter2-fixture
- Từ main `eafae0a`, thêm [hồ sơ thử riêng](qa/P2-CHUONG-2-2026-12-13.md) ở `6e2632a`. Đếm vét và bón bùn, kiểm cấp 3, Chương 1, lựa chọn riêng và nhận một lần.
- Đạt 588 Vitest, typecheck, build, kiểm dữ liệu, 28 lượt Godot và hai ca Chương 2 trên Chrome. Bản thường vẫn khóa. Chưa merge, triển khai hoặc ghi DB.
- Tiếp theo kiểm tương thích lưu và luật phía server trước khi đề xuất mở thật. [Mục cũ nguyên văn](archive/WORKLOG-2026-12.md).

## 13/12/2026 · Ngô, Cải và Gà Ri 3D · codex/vac-plan-20261212
- `3424141` dùng ba GLB sẵn có trong Vườn và Chuồng. [Phiếu và ảnh](qa/P2-LUONG-GA-RI-2026-12-13.md). Thu từng luống qua Việc, giữ số ô và hai ô lúa.
- Đạt 583 Vitest, typecheck, build, kiểm dữ liệu, 310 kiểm mô hình, 26 lượt Godot và 8 lượt Chrome. Chưa thử điện thoại thật hay ghi DB.
- PO duyệt gộp toàn bộ 13 commit từ nhánh P2 đến `a91a4dc` vào `main`, gồm Web, Bếp, ADR-003, Kho, Vườn và Chuồng. CI nhánh đã đạt cả verify và SQL.
- Tiếp theo rà Chương 2 trên hồ sơ riêng. [Mục cũ nguyên văn](archive/WORKLOG-2026-12.md).
