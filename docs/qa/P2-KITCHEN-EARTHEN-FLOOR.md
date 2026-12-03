# P2 · Sàn đất nện Bếp Củi

Mẫu 3D rời theo [LT-02](../07_LO_TRINH.md) và [AR-01, AR-60](../05_ART_AUDIO.md). Điểm đặt lấy từ hai khối sàn trong [cảnh Bếp](../../prototypes/vac-p2-godot/Godot-Thu-Trung-Hai-O/KitchenArt.gd#L20-L21) và [cảnh Editor](../../prototypes/vac-low-poly/editor/KitchenEditable.tscn#L86-L92).

## Mốc đặt

- Gốc ở tâm mặt đất nện. Khi thử trong cảnh Bếp, đặt tại `(0, 0.07, 0)`, tỉ lệ 1 m mỗi đơn vị, góc xoay 0.
- Bao tổng thể rộng 5,70 m theo X, sâu 4,60 m theo Z. Mặt trên Y = 0 và đáy Y = −0,745 m trong hệ mẫu. Mặt làm việc phẳng để đối chiếu điểm đặt dưới khung gỗ, lò, bàn và hũ.
- Lớp trên lấy tông đất nâu vàng `#ae9563`, lớp dưới lấy tông đất đỏ `#86432f` từ cảnh Editor. Hai hộp nguồn có phần giao cao 5 mm. Mẫu giữ cao độ trên và dưới bằng một mesh kín. Vát mép trên 14 mm và cắt bốn góc 35 mm theo mỗi cạnh.
- Mốc đáy trong cảnh Editor thấp hơn mặt sàn 20 mm ở khung và lò, 5 mm ở bàn, 10 mm ở hũ. Đây là mốc ghép sẵn của cảnh nguồn.
- Phạm vi là sàn tĩnh. Vị trí đồ bếp trong cảnh, vùng bấm và va chạm tiếp tục thuộc luồng hiện hành.

## Kết quả

- GLB 5.816 byte, 76 tam giác, một mesh kín và hai surface vật liệu mờ, không dùng texture. Blender 4.3.2 tái xuất khớp từng byte. SHA-256 `c6b656a8bb14661467c17268f2d8881b578ba446fb26a6ff1fd56d6112e5df0e`.
- Godot 4.7.2 nhập mẫu và đạt 81 tia kiểm. Cả 63 điểm lưới bên trong và 6 mốc đạo cụ/lối đi đạt Y = 0,070 m khi đặt thử. Bốn điểm vát đạt Y = 0,061 m, bốn điểm ngoài bao và bốn góc cắt đều trống. Bản nâng mesh 20 mm trả mã thoát 1 vì sai cả mặt phẳng và mép.
- Blender Cycles render 1280×720 và 844×390 từ đúng GLB. [Ảnh studio 844×390](../screenshots/p2-kitchen-earthen-floor-844x390.webp). Cần kiểm hình ảnh khi gắn cảnh, WebGL2 và thiết bị thật.

## Tái lập

Tại gốc repo, dùng Blender 4.3.2 và Godot 4.7.2. Đặt `GODOT_BIN` nếu tên executable khác.

```sh
art=prototypes/vac-low-poly/art
qa=prototypes/vac-low-poly/qa
out=$(mktemp -d)
blender -b --python-exit-code 1 -P "$art/build_kitchen_earthen_floor.py" -- \
  "$out/kitchen_earthen_floor.glb" --blend "$out/kitchen_earthen_floor.blend"
cmp "$art/kitchen_earthen_floor.glb" "$out/kitchen_earthen_floor.glb"
blender -b -t 6 --python-exit-code 1 -P "$qa/render_kitchen_earthen_floor.py" -- \
  "$out/kitchen_earthen_floor.glb" "$out/previews"
cp "$qa/check_kitchen_earthen_floor.gd" "$out/"
printf '[application]\nconfig/name="VAC Kitchen Earthen Floor QA"\n' > "$out/project.godot"
"${GODOT_BIN:-godot}" --headless --path "$out" --editor --import
"${GODOT_BIN:-godot}" --headless --path "$out" --script res://check_kitchen_earthen_floor.gd
```
