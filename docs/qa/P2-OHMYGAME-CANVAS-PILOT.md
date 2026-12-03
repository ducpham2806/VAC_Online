# VAC · Thử bảng duyệt mẫu OhMyGame ngoại tuyến

## Vai trò và phạm vi
- Game Studio Agents giữ O-W-R: Director/Design chốt AR-60; Art tạo GLB; Dev gói ảnh xem trước; QC kiểm tệp và nguồn; Reviewer xác nhận độc lập. Git/VAC là bản chuẩn. Không giao kế hoạch, sửa game hay publish cho OhMyGame.
- Gói thử dùng đúng nón lá và ảnh đã duyệt ở [PR #19](https://github.com/ducpham2806/VAC_Online/pull/19). Xuất một bảng với ghi chú bàn giao, mô hình và ba ảnh, tách khỏi cây game. Không thêm engine, SDK hay phụ thuộc; không có provider, key, MCP, plugin native, live hay deploy.
- Dựa trên contract tại [mốc nguồn ae465347](https://github.com/WhiteTowerAI/ohmygame/tree/ae465347b11e4c15b2e4aefdcf9113cfd4dbaf9b) và [tài liệu Canvas](https://github.com/WhiteTowerAI/ohmygame/blob/ae465347b11e4c15b2e4aefdcf9113cfd4dbaf9b/docs/canvas-agent.md). Đây chỉ là đối chiếu tĩnh, không phải chứng nhận OhMyGame đọc được dự án. Các phần còn lại của app chưa được audit hay chạy.

## Tái tạo và mở kết quả
Dùng nguyên ba PNG của mẫu đã duyệt. Từ gốc checkout, thay PREVIEWS bằng thư mục có các PNG original do renderer tạo:

```sh
python3 prototypes/vac-low-poly/qa/export_ohmygame_hat_canvas.py \
  --previews PREVIEWS --output /tmp/VAC-Hat-Canvas.zip
unzip -t /tmp/VAC-Hat-Canvas.zip
```

Gói ZIP hợp lệ có một index, một asset manifest, một board và một editor layout. Mở PNG hoặc GLB trực tiếp từ thư mục media; không ghi đè canvas đang dùng. Tool chỉ chấp nhận GLB/PNG khớp dấu vân tay mẫu đã duyệt và từ chối ghi đè ZIP. Nếu xuất từ thiết lập Blender mới làm đổi byte ảnh, cần duyệt lại tập ảnh rồi cập nhật dấu vân tay.

## Bước sau
Giữ kiểm import Godot và ảnh QA hiện hành. Với phần 3D có lợi từ bảng duyệt, đăng ký mẫu tĩnh trên một bản sao riêng; nếu cần ứng dụng thực, xác minh môi trường hỗ trợ trước, dùng thư mục mẫu cô lập và xem xét quyền native/provider riêng. Chưa kiểm giao diện OhMyGame, nút import, playtest, WebGL2 hay thiết bị.
