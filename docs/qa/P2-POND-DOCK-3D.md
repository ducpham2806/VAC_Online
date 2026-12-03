# VAC P2 · Sàn gỗ bờ Ao 3D

**LT-02 / AR-60:** mẫu cảnh quan rời dựa vào năm ván và hai cọc đang vẽ trong `_pond`, `prototypes/vac-low-poly/farm.gd`. Năm ván gỗ mờ có khe; cọc ở đầu +X, hướng vào Ao. Không phải cầu qua Ao, không tạo lối đi, vật cản, vùng bấm, điểm câu cá, tài nguyên, kinh tế hay dữ liệu lưu. Giữ nguyên hình khối cũ ở cảnh đang chạy.

## Điểm đặt dự kiến, chưa gắn

Neo giữa đáy `Vector3(.81, .15, 1.66)` tính theo hệ tọa độ của farm, không xoay, tỷ lệ 1. Sàn cũ vượt mép hộp bấm phía trái; không đổi hộp bấm, không lấy lưới mới làm vùng chọn. Mặt nước cao khoảng .255–.2595 và có đá viền chồng hình trong hộp bao cũ. Nếu được duyệt, thay đúng năm ván và hai cọc cũ, kiểm che đá, độ chìm/nổi và vùng bấm ở hai cỡ. Chưa có kết quả thử cảnh hay thiết bị.

## Kiểm lại

```sh
art=prototypes/vac-low-poly/art
qa=prototypes/vac-low-poly/qa
model="$art/scenery/pond_dock.glb"
out=$(mktemp -d)
blender -b --python-exit-code 1 --python "$art/build_pond_dock.py" -- "$out/rebuilt.glb"
cmp "$model" "$out/rebuilt.glb"
blender -b -t 6 --python-exit-code 1 --python "$art/render_pond_dock.py" -- "$model" "$out"
python3 "$qa/check_pond_dock_glb.py" "$model" --godot "${GODOT_BIN:-godot}" --logs-dir "$out/qa"
```

GLB 35.552 byte, 572 tam giác và 9 vật liệu mờ. Mẫu đầu có mặt ván thấp; đã nâng mặt ván .10 theo trục Y. Với neo cũ, đỉnh năm ván tính được là .358–.368 so với .370 của ván cũ, cao hơn mức nước biểu diễn. Không coi phép tính này là kiểm cảnh.

Hai ảnh 1280×720 và 844×390 render trực tiếp từ GLB trong cảnh mẫu. Không coi đây là kiểm bản đồ, WebGL2 hay điện thoại.

## Studio

Director dùng game-production-scrum; evidence-collector giữ ảnh và đối chứng; code-reviewer rà ứng viên đã đóng băng. Graphify 0.9.105 dựng chỉ mục cục bộ, truy vấn lớp cảnh quan rồi đối chiếu đúng đoạn `_pond` trong mã. Không dùng Sprite Forge/Pixelfx cho mesh tĩnh.
