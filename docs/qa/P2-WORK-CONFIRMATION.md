# Hồi quy xác nhận Điền trang P2

LT-05, GP-14, KT-15 và KT-18. Ca này dùng tín hiệu Godot trên cảnh Bảng Việc thật, gọi dispatcher loopback với hồ sơ giả mới. Không kiểm render, kích thước nút, chạm, phím hay bố cục.

Từ gốc repo có Node dependencies và Godot 4.7.2, mở hai terminal. Mỗi lần chạy khởi động lại dispatcher để có hồ sơ mới:

```sh
VAC_P2_WORK_FIXTURE=estate VAC_P2_EGGS_PORT=8837 node --import tsx \
  prototypes/vac-p2-godot/Godot-Thu-Trung-Hai-O/qa/local-eggs.ts
```

```sh
stage=$(mktemp -d)
mkdir -p "$stage/farm"
cp prototypes/vac-p2-godot/Godot-Thu-Trung-Hai-O/project.godot "$stage/"
cp -R prototypes/vac-low-poly/integration "$stage/farm/"
VAC_P2_EGGS_PORT=8837 godot --headless --path "$stage" \
  --script res://farm/integration/check_work_confirmation.gd
```

Trong CI cách ly thư mục XDG vào nơi ghi được. Kết quả mong đợi: `WORK_CONFIRMATION_SIGNAL 29/29` và mã thoát 0. Bấm lần đầu chỉ chuyển sang xác nhận; đổi việc rồi quay lại phải xác nhận lại. Chỉ lần bấm xác nhận mới gửi ảnh hưởng lên nguồn lực, Bảng Việc khóa trong lúc chờ, và công việc biến mất sau thành công. Kiểm riêng bằng chuột ở 1280×720 và 844×390 vẫn cần bài bản đồ có màn hình.
