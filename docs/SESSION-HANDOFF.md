# Bàn giao · 30/11/2026 · P2 Đợt 1

## Tiếp theo
- Vòng phát triển hourly cũ đã dừng ngày 30/11. PO đã xác nhận lịch thay thế: **Culi chạy VAC theo O-W-R mỗi giờ, 24/7**, lượt tự động đầu tiên 15:00 ngày 30/11/2026 (giờ Việt Nam). Culi báo đầu và cuối mỗi lượt; nếu vướng mâu thuẫn đặc tả thì báo PO để chốt, không tự đổi luật. Lịch này không đổi CI, P1, phát hành P2 hay cấu hình triển khai. [Bàn giao P2 và cách kiểm](archive/VAC-P2-BAN-GIAO-2026-11-30.md); [nhật ký từng lượt](archive/WORKLOG-2026-11-30-P2-BAN-GIAO.md). Các mẫu rời không được tuyến P1 import, không phải điều kiện phát hành.
- [Cảnh Godot P2 tách rời](../prototypes/vac-p2-godot/README.md) và QA dispatcher cục bộ đã được gom để nối việc; [bàn giao đầy đủ các lượt](archive/SESSION-HANDOFF-2026-11-29-P2-LOOP.md). Mốc mới: dấu phiếu HTX, hoạt ảnh quà hàng xóm, hơi Bếp Củi; những hiệu ứng này chưa tích hợp vào tuyến chơi chính.
- Tiếp tục LT-02/LT-05/LT-14, chọn một ca P2 có hợp đồng và bằng chứng. Chưa tự quyết lịch cho ăn, bùn khi thu Vịt Cỏ, vụ ra quả Đu Đủ, thêm nguồn đơn Rau Bắc hay ngày lễ. Xem phần bàn giao lịch sử để giữ đúng ranh giới quy tắc.
- Xem [nhật ký](WORKLOG.md) và [việc đã hoàn tất](COMPLETED.md). Dùng dữ liệu giả, không lưu nhật ký người chơi hoặc thông tin truy cập trong Git.

## Giữ nguyên P1
- Godot P1 theo QD-97, thiết bị và staging theo [bàn giao P1](archive/SESSION-HANDOFF-2026-11-22-P1-NGHIEM-THU.md). Thông tin kiểm tra, D1 và dữ liệu chơi thử thuộc [phiếu P1-12](GODOT-ONLINE.md#xuất-theo-mã-và-chốt-báo-cáo), không suy ra D1 hay nghiệm thu phần cứng từ các mẫu P2.
- Production `/?p1` mở Godot; `/?p1&client=phaser` và `/?p1&offline` giữ lối Phaser; `/` vẫn là MVP cũ. Luật TS chạy server, Godot chỉ gửi hành động. Giữ nguyên vùng, bản đồ, asset và tuyến phát hành; chưa triển khai gì từ mẫu rời.
