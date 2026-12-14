# Bàn giao · 15/12/2026 · P2 Đợt 1

## Tiếp theo
- [Kế hoạch P2](qa/P2-PLAN-2026-12-15.md). Ưu tiên máy thật.
- Thử [kéo qua luống và hủy phần còn lại](qa/P2-QUEUE-2026-12-14.md) trên điện thoại.
- [E3 · Bếp Củi 3D](qa/P2-BEP-CUI-3D-2026-12-12.md) từ `9bf2a2f`. Đã kiểm trên máy tính. Chờ duyệt bố cục và thử Safari iPhone, Chrome Android trên Preview mới.
- [E2](qa/P2-WEB-E2-2026-12-12.md) giữ phiếu thử chung. Năm mẫu còn lại trong [lô ngày 03/12](COMPLETED.md#03122026--sáu-mẫu-3d-p2) vẫn là mẫu rời. PO duyệt ADR-003 theo QD-45. [Catalog và công thức](adr/ADR-003-mot-nguon-du-lieu.md) chuyển sang CSV. Chạy `npm run data:gen` sau khi sửa và `npm run data:check` trước khi commit.
- [Đã rà Đợt 1 và Chương 2](qa/P2-DOT-1-CHUONG-2-2026-12-12.md). [Kho đủ bảy loài](qa/P2-KHO-2026-12-12.md) trên nhánh tại `1e609fd`. [Ngô, Cải và Gà Ri 3D](qa/P2-LUONG-GA-RI-2026-12-13.md) đã nối tại `3424141`. [Chương 2 thử riêng](qa/P2-CHUONG-2-2026-12-13.md) tại `6e2632a`. Giữ khóa bản thường. [Server thử và lưu](qa/P2-SERVER-CH2-2026-12-13.md) đã kiểm tại `58a8b0f`. Còn kiểm đồng bộ tài khoản trên staging trước mở thật. Mốc Lễ Cơm Mới còn chờ chốt giữa TG-50 và LT-05.
- [Bàn giao P2 ngày 03/12](qa/P2-REVIEWED-ADDENDUM-2026-12-03.md) gom thêm mẫu rời và công cụ QA. [Kiểm gói Web](../prototypes/vac-low-poly/README.md#xuất-web-cho-vercel-preview).
- Theo quyết định PO ngày 30/11, dừng vòng hourly của VAC. [Bàn giao P2 và cách kiểm](archive/VAC-P2-BAN-GIAO-2026-11-30.md); [nhật ký từng lượt](archive/WORKLOG-2026-11-30-P2-BAN-GIAO.md). Các mẫu rời không được tuyến P1 import, không phải điều kiện phát hành.
- [Cảnh Godot P2 tách rời](../prototypes/vac-p2-godot/README.md) và QA dispatcher cục bộ đã được gom để nối việc; [bàn giao đầy đủ các lượt](archive/SESSION-HANDOFF-2026-11-29-P2-LOOP.md). Hơi Bếp Củi dùng lại atlas từ mẫu rời trong phòng Bếp P2.
- Luồng giao phiếu HTX đã chạy qua nút thật trên nhánh `codex/p2-htx-local-flow-20261130`. [Cách chạy P2 cục bộ](../prototypes/vac-p2-godot/README.md#giao-phiếu-htx-trên-p2-cục-bộ). PO đã nghiệm thu và duyệt đưa vào main.
- Tiếp tục LT-02/LT-05/LT-14, chọn một ca P2 có hợp đồng và bằng chứng. Chưa tự quyết lịch cho ăn, bùn khi thu Vịt Cỏ, vụ ra quả Đu Đủ, thêm nguồn đơn Rau Bắc hay ngày lễ. Xem phần bàn giao lịch sử để giữ đúng ranh giới quy tắc.
- Xem [nhật ký](WORKLOG.md) và [việc đã hoàn tất](COMPLETED.md). Dùng dữ liệu giả, không lưu nhật ký người chơi hoặc thông tin truy cập trong Git.

## Giữ nguyên P1
- Godot P1 theo QD-97, thiết bị và staging theo [bàn giao P1](archive/SESSION-HANDOFF-2026-11-22-P1-NGHIEM-THU.md). Thông tin kiểm tra, D1 và dữ liệu chơi thử thuộc [phiếu P1-12](GODOT-ONLINE.md#xuất-theo-mã-và-chốt-báo-cáo), không suy ra D1 hay nghiệm thu phần cứng từ các mẫu P2.
- Production `/?p1` mở Godot; `/?p1&client=phaser` và `/?p1&offline` giữ lối Phaser; `/` vẫn là MVP cũ. Luật TS chạy server, Godot chỉ gửi hành động. Giữ nguyên vùng, bản đồ, asset và tuyến phát hành; chưa triển khai gì từ mẫu rời.
