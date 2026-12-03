# P2 · Giọt nước khi thu Cá Rô · kiểm render 30/11/2026

- **Phạm vi:** bản mẫu Godot tách rời tại nền `6c0b780`, AR-30, fixture giả; không sửa asset, gameplay, P1, dữ liệu hay triển khai.
- **Chạy thật:** Godot 4.7.2, OpenGL Compatibility trên desktop Linux (Mesa llvmpipe). Hai cửa sổ 1280×720 và 844×390 đều thấy đầy đủ tiêu đề, nhãn tiếng Việt và các nút. Đã bấm công tắc, chạy biên nhận và nạp ảnh chụp; đã bấm đổi vị trí ở cửa sổ rộng. Khung hình bên trong phép fit là 1280×648 và 769×390.
- **Kết quả:** kiểm tra bảy trạng thái ở mỗi cỡ bằng sự kiện chuột trong viewport và đọc ảnh từ renderer. Ca từ chối không đổi pixel ở cả hai ao. Biên nhận hợp lệ chỉ đổi vùng giọt ở ao đúng; hai bộ đếm độc lập, ao trái tắt trước ao phải. Nạp ảnh chụp xóa hiệu ứng, không phát lại; đổi thứ tự ô giữ đúng ánh xạ biên nhận.
- **Art:** atlas 144×12, tám khung 18×12 có nội dung; màu từ bảng VAC 64 màu, alpha 0/255, không có đen tuyệt đối. Không cần sinh asset mới.
- **Giới hạn:** đây là render desktop của bản mẫu, không phải nghiệm thu web, Android, iPhone, người chơi, hay hiệu năng trên thiết bị. Ảnh dưới do Godot xuất trực tiếp từ vùng nội dung, không chứa dải đen quanh viewport.

[Khung rộng: cue tĩnh ở ao được thu](wide-active.png) · [Khung gọn: sau khi nạp lại](compact-reloaded.png)
