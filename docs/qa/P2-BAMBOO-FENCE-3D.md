# VAC P2 · Hàng rào tre 3D cạnh Chuồng

**LT-02 / AR-60, mẫu cảnh quan rời.** Sáu cọc và hai thanh ngang dựa trên tám hình khối đang vẽ trong `_make_farm` của `prototypes/vac-low-poly/farm.gd`. Không thay Cổng, không thêm trạng thái sửa, giá/vật tư, chỗ nuôi, vùng chọn, logic, dữ liệu lưu hay tuyến P1. Hàng rào hiện hành vẫn giữ nguyên.

## Phạm vi và rủi ro khi gắn

Mô hình tre mờ, một mesh tĩnh, local X dọc hàng rào, Y lên, +Z hướng mặt chính. Gốc ở giữa đáy; không có va chạm hay tài nguyên ngoài. Neo thử cho lượt tích hợp riêng: `(3.365, 0.164, -1.21)`, chưa chốt. Đáy cọc cũ .145 thấp hơn mặt đường .164; mẫu có thể cao/dày hơn hình khối cũ. Khi gắn, thay đúng tám hình khối, kiểm che khuất và giữ nguyên vùng chọn ở cả hai cỡ. Không lấy hai gà trang trí từ cảnh cũ làm chuẩn trạng thái Chuồng; GP-14 vẫn thuộc engine.

## Kiểm lại

```sh
art=prototypes/vac-low-poly/art
qa=prototypes/vac-low-poly/qa
model="$art/scenery/bamboo_fence.glb"
out=$(mktemp -d)
blender -b --python-exit-code 1 --python "$art/build_bamboo_fence.py" -- "$out/rebuilt.glb"
cmp "$model" "$out/rebuilt.glb"
blender -b -t 6 --python-exit-code 1 --python "$art/render_bamboo_fence.py" -- "$model" "$out"
python3 "$qa/check_bamboo_fence_glb.py" "$model" --godot "${GODOT_BIN:-godot}" --logs-dir "$out/qa"
```

GLB 82.348 byte, 1.488 tam giác, 7 vật liệu mờ; kích thước 3,382 × 0,701 × 0,178.

Hai ảnh 1280×720, 844×390 được dựng từ GLB trong cảnh mẫu, không phải ảnh bản đồ. Không đánh dấu nghiệm thu map, WebGL2 hay điện thoại.

## Studio và bằng chứng

Director dùng game-production-scrum; Design/Art/Dev/QC độc lập, evidence-collector giữ log và ảnh; code-reviewer rà ứng viên đóng băng. Graphify 0.9.105 cập nhật AST/SQL cục bộ từ checkpoint Cuốc, truy vấn lớp cảnh quan. Không dùng Sprite Forge hoặc Pixelfx cho mesh tĩnh này.
