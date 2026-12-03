# P2 · Sen Ao 3D đung đưa

Mẫu rời để duyệt dáng và nhịp gió theo [LT-02](../07_LO_TRINH.md) và [AR-60](../05_ART_AUDIO.md). [Hồ sơ Sen Ao tĩnh](P2-POND-LOTUS-3D.md) lưu mốc dáng, neo dự kiến và lưu ý giao nhau. Model tĩnh và cảnh Ao giữ nguyên.

## Model và clip

- [GLB đung đưa](../../prototypes/vac-low-poly/art/pond_lotus_sway.glb) nặng 57.468 byte, dùng hình học của mẫu tĩnh. Tổng cộng 890 tam giác, gồm 180 cho lá và gân, 710 cho hoa và nhụy. Hình học, thứ tự đỉnh và vật liệu của lá trùng mẫu tĩnh.
- `PondLotusSway` và `LotusLeaf` cố định. `FlowerPivot` giữ điểm neo tại chân nhụy và xoay `LotusFlower` quanh trục X. Clip `LotusSway` chạy 2,4 giây. Góc tại 0, 0,6, 1,2, 1,8 và 2,4 giây lần lượt là 0°, +9°, 0°, −9° và 0°.
- Nguồn Blender chỉnh sửa được, khung 1–73 tại 30 fps. Trong Godot, chọn `LotusSway` ở AnimationPlayer và bật lặp để phát liên tục.

## Kiểm trên cloud

- Blender 4.3.2 xuất lại từ GLB tĩnh, cho tệp trùng từng byte. SHA-256 của GLB động là `d9fed2b243269e599695edf33743565f362f5dd9cef800d98850908a0f39bf7e`.
- Godot 4.7.2 import native headless và phát clip đến năm mốc trên. Checker xác nhận góc, lá, root, neo và đường nối vòng. Đối chứng đổi tên clip thành `LotusAway` làm checker trả mã 1.
- Blender Cycles CPU render ảnh studio tại 1280×720 và 844×390. Ảnh đầu/cuối ở 844×390 trùng từng pixel. GIF 24 khung tương ứng 2,4 giây. Cảnh thật, mặt nước, giao nhau khi đặt nhiều cụm, WebGL2 và thiết bị thật còn chờ kiểm.
- Typecheck, build và 527/527 test dự án đạt. Lượt thực hiện dùng playbook Game Studio technical-artist, game-feel và game-qa-playtest. Graphify 0.9.105 chạy AST cục bộ trên nền `9c43a48`; nguồn GDScript được đọc trực tiếp.

## Tái lập

Chạy tại gốc repo. Đặt `GODOT_BIN` nếu tên executable Godot khác mặc định.

```sh
art=prototypes/vac-low-poly/art
qa=prototypes/vac-low-poly/qa
out=$(mktemp -d)
blender -b --python-exit-code 1 -P "$art/build_pond_lotus_sway.py" -- \
  "$art/pond_lotus.glb" "$out/pond_lotus_sway.glb"
cmp "$art/pond_lotus_sway.glb" "$out/pond_lotus_sway.glb"
blender -b -t 6 --python-exit-code 1 -P "$qa/render_pond_lotus_sway.py" -- \
  "$art/pond_lotus_sway.glb" "$out/previews"
cp "$qa/check_pond_lotus_sway.gd" "$out/"
printf '[application]\nconfig/name="VAC LotusSway QA"\n' > "$out/project.godot"
"${GODOT_BIN:-godot}" --headless --path "$out" --editor --import
"${GODOT_BIN:-godot}" --headless --path "$out" --script res://check_pond_lotus_sway.gd
```
