# P2 · Cuốc bổ đất · 02/12/2026

**LT-02 / AR-60.** Biến thể chuyển động để duyệt từ [Cuốc làm vườn tĩnh](P2-GARDEN-HOE-3D.md) tại `557e784`. GP-14 và luồng xác nhận khai hoang thuộc engine. Mẫu studio chỉ dùng để xem nhịp và đường lưỡi cuốc.

## Model và clip

- `garden_hoe_strike.glb` nặng 28.992 byte. Kế thừa 424 tam giác, cán gỗ và đầu bản rộng của model tĩnh.
- `HoeStrike` dài 1 giây, khung 1–31 ở 30 fps trong Blender. Điểm cầm `GripPivot` giữ vị trí. Nhịp nhấc đạt 68° ở 0,3 giây. Nhịp bổ hạ lưỡi ở 0,6 giây, cuối clip về tư thế đầu.
- `BladeTip` là mốc ở mép lưỡi. Khi nhập Godot, chiều cao tại bốn mẫu 0, 0,3, 0,6 và 1 giây lần lượt khoảng 0, 1,004, −0,088, 0 m so với gốc asset. Kiểm cao độ lại khi gắn vào tay hoặc nền trong game.

## Tái kiểm

```sh
art=prototypes/vac-low-poly/art
out=$(mktemp -d)
blender -b --python-exit-code 1 -P "$art/build_garden_hoe_strike.py" -- \
  "$art/tools/garden_hoe.glb" "$out/garden_hoe_strike.glb"
cmp "$art/tools/garden_hoe_strike.glb" "$out/garden_hoe_strike.glb"
blender -b -t 6 --python-exit-code 1 -P "$art/render_garden_hoe_strike.py" -- \
  "$art/tools/garden_hoe_strike.glb" "$out/previews"

cp prototypes/vac-low-poly/qa/check_garden_hoe_strike.gd "$out/"
printf '[application]\nconfig/name="VAC Hoe QA"\n' >"$out/project.godot"
"${GODOT_BIN:-godot}" --headless --path "$out" --editor --import
"${GODOT_BIN:-godot}" --headless --path "$out" --script res://check_garden_hoe_strike.gd
```

Blender 4.3.2 tái xuất GLB trùng byte và mở được nguồn .blend. Ảnh Blender studio có hai cỡ 1280×720 và 844×390, GIF 15 khung trong 1 giây. Ảnh nghỉ và ảnh cuối khớp từng pixel. Godot 4.7.2 nhập và kiểm phát clip đạt. Reviewer đã đối chiếu độc lập. Đối chứng đổi tên clip bị bắt. Typecheck, 527 test và build đạt. Phạm vi chơi trong Vườn, WebGL2 và điện thoại còn chờ.

O-W-R dùng technical-artist, game-feel và game-qa-playtest. Graphify AST 0.9.105 tại `557e784` có 1.118 nút, 3.539 cạnh. Kiểm chuyển động bằng Blender và Godot.
