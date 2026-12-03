# P2 · Muôi gỗ cán dài Bếp Củi

Đạo cụ rời theo [LT-02](../07_LO_TRINH.md) và [AR-01, AR-60](../05_ART_AUDIO.md). Bề mặt gỗ mờ, bát lõm và cán thuôn làm rõ dáng muôi ở góc nhìn chéo. [Nồi Đất](P2-KITCHEN-CLAY-POT-LID.md), [Bát Canh](P2-FISH-SOUP-BOWL.md) và [Bàn soạn](P2-KITCHEN-PREP-TABLE.md) dùng để đối chiếu tỷ lệ.

## Mốc mẫu

- Gốc ở dưới lòng muôi, trục Y hướng lên, cán kéo về −Z. Bát muôi là hình học lõm có đáy kín. Gỗ dùng tông ấm, có sắc khác nhẹ ở lòng muôi để đọc độ sâu.
- Mẫu chỉ để duyệt hình dáng và tỷ lệ. Chưa có điểm đặt trên bàn hoặc cơ chế cầm muôi. Công thức và trạng thái Bếp dùng hệ thống hiện hành.

## Kết quả

- Dài 0,323 m, rộng 0,092 m, cao toàn mẫu 0,050 m. GLB 39.016 byte, 696 tam giác, hai mesh và ba surface dùng hai vật liệu mờ. Blender 4.3.2 tái xuất khớp từng byte. SHA-256 `e7757abb4cb4d5f37e9f63f444545c7fa6649fdc4ebeed49974870d0a7f4c3e7`.
- Godot 4.7.2 nhập lạnh. Tia xác nhận lòng sâu khoảng 20,3 mm so với hai điểm trên vành, đáy tâm dày 4,5 mm và cán chạm bát ở cổ muôi. Đối chứng nâng riêng cán 25 mm bị phát hiện ở cổ, mã thoát 1.
- Blender Cycles render 1280×720 và 844×390. [Ảnh studio 844×390](../screenshots/p2-kitchen-wooden-ladle-844x390.webp) thấy rõ vành, lòng và toàn cán. Chưa kiểm ở kích thước trong game, WebGL2 hoặc thiết bị thật.

## Tái lập

Tại gốc repo, dùng Blender 4.3.2 và Godot 4.7.2. Đặt `GODOT_BIN` nếu tên executable khác.

```sh
art=prototypes/vac-low-poly/art
qa=prototypes/vac-low-poly/qa
out=$(mktemp -d)
blender -b --python-exit-code 1 -P "$art/build_kitchen_wooden_ladle.py" -- \
  "$out/kitchen_wooden_ladle.glb" --blend "$out/kitchen_wooden_ladle.blend"
cmp "$art/kitchen_wooden_ladle.glb" "$out/kitchen_wooden_ladle.glb"
blender -b -t 6 --python-exit-code 1 -P "$qa/render_kitchen_wooden_ladle.py" -- \
  "$out/kitchen_wooden_ladle.glb" "$out/previews"
cp "$qa/check_kitchen_wooden_ladle.gd" "$out/"
printf '[application]\nconfig/name="VAC Wooden Ladle QA"\n' > "$out/project.godot"
"${GODOT_BIN:-godot}" --headless --path "$out" --editor --import
"${GODOT_BIN:-godot}" --headless --path "$out" --script res://check_kitchen_wooden_ladle.gd
```
