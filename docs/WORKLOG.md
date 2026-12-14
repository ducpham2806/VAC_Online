# Nhật ký công việc

Nhật ký chính duy nhất, giữ ≤ 3 mục mới nhất. Mục cũ nguyên văn ở `docs/archive/` ([trước 10/11](archive/WORKLOG-2026-11-03-VIEC_CAN_LAM-muc-F.md)); tóm tắt bền vững ở [COMPLETED](COMPLETED.md); quy trình ở [WORKFLOW](WORKFLOW.md).

## 14/12/2026 · Một thửa đất P2 · codex/p2-chapter2-fixture
- PO muốn thấy các công trình trên cùng đất và đổi kiểu model. `c037910` dựng mái ngói, giếng, vườn, cây và bảng thao tác liền cảnh. [Ảnh và kiểm thử](qa/P2-LAND-2026-12-14.md).
- Đã kiểm 28 lượt Godot, chuyển công trình trên Chrome ở hai kích thước, lưu và mở lại bản mẫu. Mẫu cục bộ tách cổng khỏi lượt mới.
- Chưa thử máy di động thật, đồng bộ staging hoặc phát hành. Chờ đánh giá bố cục và độ dễ đọc khi mở hết đất.

## 13/12/2026 · Server thử Chương 2 · codex/p2-chapter2-fixture
- `58a8b0f` dùng chung luật chọn hướng, nhận thưởng và sổ giao dịch. [Phiếu kiểm](qa/P2-SERVER-CH2-2026-12-13.md). PO yêu cầu commit và push sau mỗi lượt làm việc.
- Đạt 593 Vitest, typecheck, build, 28 lượt Godot, 10 lượt Chrome, CI, kiểm 20 bản lưu cũ và ba lần khởi động lại. Hai yêu cầu đồng thời chỉ nhận một lần trên cùng server thử.
- Còn kiểm tài khoản và giao dịch trên staging. Chưa merge, deploy hay ghi DB thật. [Mục cũ nguyên văn](archive/WORKLOG-2026-12.md).

## 13/12/2026 · Gia Phả Chương 2 · codex/p2-chapter2-fixture
- Từ main `eafae0a`, thêm [hồ sơ thử riêng](qa/P2-CHUONG-2-2026-12-13.md) ở `6e2632a`. Đếm vét và bón bùn, kiểm cấp 3, Chương 1, lựa chọn riêng và nhận một lần.
- Đạt 588 Vitest, typecheck, build, kiểm dữ liệu, 28 lượt Godot và hai ca Chương 2 trên Chrome. Bản thường vẫn khóa. Chưa merge, triển khai hoặc ghi DB.
- Tiếp theo kiểm tương thích lưu và luật phía server trước khi đề xuất mở thật. [Mục cũ nguyên văn](archive/WORKLOG-2026-12.md).
