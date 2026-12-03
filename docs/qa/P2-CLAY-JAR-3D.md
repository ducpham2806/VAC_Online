# VAC P2 · Chum đất 3D cạnh Nhà Chính

**LT-02 / AR-60:** mẫu cảnh quan rời dựa vào `_clay_jar` trong `prototypes/vac-low-poly/farm.gd`. Bụng chum đất nung, cổ ngắn, miệng lõm tối. Không đổi Nồi Đất ở Bếp, Kho, Giếng, nguyên liệu, vùng chọn, luật, lưu trữ hay tuyến P1.

## Hai điểm đặt, chưa gắn

Cảnh hiện có chum lớn tại `(-3.94, .14, -1.47)` tỷ lệ 1 và chum nhỏ tại `(-4.24, .14, -1.25)` tỷ lệ .72. Giữ X/Z và tỷ lệ khi thử. Đường ngang cao .164, cỏ cao .140: chum lớn nằm trên mép, nên chưa chốt Y; chum nhỏ có thể thử đặt Y .164. Kiểm khoảng hở giữa hai bụng chum, kiểm bóng vùng tiếp đất và vùng chọn ở hai cỡ. Tiêu chí trên áp khi thay đúng sáu hình khối cũ, không chồng hai bộ hoặc sinh tương tác.

## Kiểm lại

```sh
art=prototypes/vac-low-poly/art
qa=prototypes/vac-low-poly/qa
model="$art/scenery/clay_jar.glb"
out=$(mktemp -d)
blender -b --python-exit-code 1 --python "$art/build_clay_jar.py" -- "$out/rebuilt.glb"
cmp "$model" "$out/rebuilt.glb"
blender -b -t 6 --python-exit-code 1 --python "$art/render_clay_jar.py" -- "$model" "$out"
python3 "$qa/check_clay_jar_glb.py" "$model" --godot "${GODOT_BIN:-godot}" --logs-dir "$out/qa"
```

GLB 51.612 byte, 860 tam giác, 7 vật liệu mờ; kích thước .416 × .472 × .409. Sàn lõm ở Y=.264 trong khi miệng ở Y=.472.

Hai ảnh 1280×720 và 844×390 được render từ GLB trong cảnh mẫu. Không phải kiểm bản đồ, WebGL2 hay điện thoại.

## Studio

Director áp dụng game-production-scrum; evidence-collector giữ ảnh/log theo nhóm; code-reviewer rà bản đóng băng. Graphify 0.9.105 truy vấn cảnh quan trên checkpoint Hàng rào tre; truy vết `_clay_jar` bằng đối chiếu mã vì đồ thị không chỉ đúng hàm. Không dùng Sprite Forge hoặc Pixelfx cho mesh tĩnh.
