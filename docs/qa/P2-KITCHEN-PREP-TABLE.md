# P2 · Bàn soạn Bếp Củi 3D

Mẫu rời theo [LT-02](../07_LO_TRINH.md) và [AR-60](../05_ART_AUDIO.md#ar-60--chuyển-hệ-đồ-họa-low-poly-theo-từng-lớp), dựng theo mặt tre và giá chân hiện có trong [cảnh Bếp](../../prototypes/vac-p2-godot/Godot-Thu-Trung-Hai-O/KitchenArt.gd).

## Phạm vi

- Gốc mẫu nằm trên mặt đất, thẳng dưới tâm mặt bàn. Mốc trong cảnh có X/Y/Z là `(1.63, 0.065, 0.23)`. Mặt trên rộng 1,52 m, sâu 0,93 m và cao 1,055 m so với gốc.
- Vị trí đáy Bát Cơm tham chiếu theo cảnh là `(-0.04, 1.055, 0.01)` trong tọa độ mẫu. Mặt bàn quanh điểm này phẳng. Bát vẫn thuộc scene cũ và hiện theo trạng thái Bếp.
- Mẫu chỉ gồm mặt bàn, chân và giằng. Giữ nguyên cảnh Bếp, Kho, lò, quầy HTX, công thức, số lượng và dữ liệu lưu.

## Kết quả

- GLB tĩnh 43.064 byte, 780 tam giác. Blender 4.3.2 tái xuất khớp từng byte. SHA-256 `76068be02a87247ea4d0a089ff3f35b390d927148a50fd9e5a8281d956aae38a`.
- Godot 4.7.2 headless đo bao 1,52 × 1,055 × 0,93 m, đáy Y=0. Tia tại vị trí Bát Cơm chạm mặt bàn ở Y=1,055 m. Tia ngang ở giữa chân đi qua, tia đối chiếu chạm chân. Mẫu đổi tên `Legs` bị bắt, mã thoát 1.
- Blender Cycles CPU render hai ảnh studio 1280×720 và 844×390. Mẫu rời chưa qua kiểm hình ảnh trong Bếp, WebGL2 hoặc thiết bị thật.

## Tái lập

Tại gốc repo, dùng Blender 4.3.2 và Godot 4.7.2. Có thể đặt `GODOT_BIN` nếu tên executable khác.

```sh
art=prototypes/vac-low-poly/art
qa=prototypes/vac-low-poly/qa
out=$(mktemp -d)
blender -b --python-exit-code 1 -P "$art/build_kitchen_prep_table.py" -- \
  "$out/kitchen_prep_table.glb" --blend "$out/kitchen_prep_table.blend"
cmp "$art/kitchen_prep_table.glb" "$out/kitchen_prep_table.glb"
blender -b -t 6 --python-exit-code 1 -P "$qa/render_kitchen_prep_table.py" -- \
  "$out/kitchen_prep_table.glb" "$out/previews"
cp "$qa/check_kitchen_prep_table.gd" "$out/"
printf '[application]\nconfig/name="VAC Bàn soạn QA"\n' > "$out/project.godot"
"${GODOT_BIN:-godot}" --headless --path "$out" --editor --import
"${GODOT_BIN:-godot}" --headless --path "$out" --script res://check_kitchen_prep_table.gd
```
