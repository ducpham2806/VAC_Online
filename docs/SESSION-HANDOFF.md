# Bàn giao · 12/12/2026 · P2 Đợt 1

## Tiếp theo
- [E1 · Đã kiểm bản Web từ main `3f9ca32`](qa/P2-WEB-2026-12-12.md). Còn lỗi ô vuông thay biểu tượng chi phí và búa khi sửa Bếp. Tiếp E2 trên iPhone và Android khi có Preview trùng mã băm. Chưa deploy bản mới. QD-42 đã duyệt gói map gồm Chuồng.
- Sáu mẫu 3D rời đã gom; [phiếu nghiệm thu](COMPLETED.md#03122026--sáu-mẫu-3d-p2). Chưa đặt vào cảnh hoặc thử thiết bị.
- [Mái](qa/P2-KITCHEN-CLAY-ROOF.md) và [sàn Bếp](qa/P2-KITCHEN-EARTHEN-FLOOR.md) là GLB rời, chờ duyệt lắp vào cảnh.
- [Bàn giao P2 ngày 03/12](qa/P2-REVIEWED-ADDENDUM-2026-12-03.md) gom thêm mẫu rời và công cụ QA. [Kiểm gói Web](../prototypes/vac-low-poly/README.md#xuất-web-cho-vercel-preview).
- [Bản Web P2](qa/P2-GOI-MAP-2026-11-30.md#vercel-preview-cho-điện-thoại): gói `2af7f20`, QD-43/44; chờ thử iPhone/Android.
- Theo quyết định PO ngày 30/11, dừng vòng hourly của VAC. [Bàn giao P2 và cách kiểm](archive/VAC-P2-BAN-GIAO-2026-11-30.md); [nhật ký từng lượt](archive/WORKLOG-2026-11-30-P2-BAN-GIAO.md). Các mẫu rời không được tuyến P1 import, không phải điều kiện phát hành.
- [Cảnh Godot P2 tách rời](../prototypes/vac-p2-godot/README.md) và QA dispatcher cục bộ đã được gom để nối việc; [bàn giao đầy đủ các lượt](archive/SESSION-HANDOFF-2026-11-29-P2-LOOP.md). Mốc mới: dấu phiếu HTX, hoạt ảnh quà hàng xóm, hơi Bếp Củi; những hiệu ứng này chưa tích hợp vào tuyến chơi chính.
- Luồng giao phiếu HTX đã chạy qua nút thật trên nhánh `codex/p2-htx-local-flow-20261130`. [Cách chạy P2 cục bộ](../prototypes/vac-p2-godot/README.md#giao-phiếu-htx-trên-p2-cục-bộ). PO đã nghiệm thu và duyệt đưa vào main.
- Tiếp tục LT-02/LT-05/LT-14, chọn một ca P2 có hợp đồng và bằng chứng. Chưa tự quyết lịch cho ăn, bùn khi thu Vịt Cỏ, vụ ra quả Đu Đủ, thêm nguồn đơn Rau Bắc hay ngày lễ. Xem phần bàn giao lịch sử để giữ đúng ranh giới quy tắc.
- Xem [nhật ký](WORKLOG.md) và [việc đã hoàn tất](COMPLETED.md). Dùng dữ liệu giả, không lưu nhật ký người chơi hoặc thông tin truy cập trong Git.

## Giữ nguyên P1
- Godot P1 theo QD-97, thiết bị và staging theo [bàn giao P1](archive/SESSION-HANDOFF-2026-11-22-P1-NGHIEM-THU.md). Thông tin kiểm tra, D1 và dữ liệu chơi thử thuộc [phiếu P1-12](GODOT-ONLINE.md#xuất-theo-mã-và-chốt-báo-cáo), không suy ra D1 hay nghiệm thu phần cứng từ các mẫu P2.
- Production `/?p1` mở Godot; `/?p1&client=phaser` và `/?p1&offline` giữ lối Phaser; `/` vẫn là MVP cũ. Luật TS chạy server, Godot chỉ gửi hành động. Giữ nguyên vùng, bản đồ, asset và tuyến phát hành; chưa triển khai gì từ mẫu rời.
