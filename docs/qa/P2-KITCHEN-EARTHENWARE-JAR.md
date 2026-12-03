# P2 · Hũ đất miệng rộng cạnh Bàn soạn

Mẫu rời theo [LT-02](../07_LO_TRINH.md), [AR-01 và AR-60](../05_ART_AUDIO.md). Tham chiếu [khối tròn màu đất sau bàn trong KitchenArt](../../prototypes/vac-p2-godot/Godot-Thu-Trung-Hai-O/KitchenArt.gd). “Hũ đất” là cách diễn giải tạo hình của mẫu này. Khối gốc không mô tả vật chứa hay công dụng.

## Phạm vi

- Trục Godot X/Y/Z. Hình bao nguồn khoảng `(0.49, 0.58, 0.47)` m. Mẫu có gốc tại tâm đáy, Y=0. Điểm đặt tham chiếu trong cảnh là `(2.10, 0.06, -0.81)`, suy ra từ tâm và chiều cao khối cũ.
- Thân đứng, miệng rộng và lòng có chiều sâu. [Chum Nhà Chính](P2-CLAY-JAR-3D.md) và [Nồi Đất có nắp](P2-KITCHEN-CLAY-POT-LID.md) là hai mẫu riêng.
- Cảnh Bếp, Kho, gameplay, tương tác và dữ liệu giữ nguyên. Chờ duyệt trước khi đặt hũ thật cạnh bàn.

## Kết quả

- GLB tĩnh 59.020 byte, 1.076 tam giác, bốn vật liệu đục. Hai lần xuất Blender và bản dựng từ gói khớp từng byte. SHA-256 `305a627825e6726005a16d284272f1c374fb6468edce0870fb81b09c202db36e`.
- Godot 4.7.2 headless nhập mẫu và đo đúng hình bao 0,49 × 0,58 × 0,47 m. Bốn tia qua miệng chạm đáy lòng Y=0,064. Tia vành chạm Y=0,580, cho độ sâu 0,516 m. Bản đối chứng đổi tên `JarInterior` bị bắt đúng lỗi, mã thoát 1.
- Blender Cycles render ảnh studio 1280×720 và 844×390. Vành, thành lòng và dải men nâu đọc rõ. [Ảnh duyệt 844×390](../screenshots/p2-kitchen-earthenware-jar-844x390.webp). Chưa kiểm ảnh trong Bếp, WebGL2 hoặc thiết bị thật.
- Typecheck, 544/544 test, build và check:docs đạt. Graphify 0.9.105 chạy AST cục bộ trên `55daae8` với 4.138 nút và 11.166 cạnh. Dùng technical-artist, create-game-assets và game-qa-playtest.

## Tái lập

Tại gốc repo, dùng Blender 4.3.2 và Godot 4.7.2. Đặt `GODOT_BIN` nếu executable khác.

```sh
art=prototypes/vac-low-poly/art
qa=prototypes/vac-low-poly/qa
out=$(mktemp -d)
blender -b --python-exit-code 1 -P "$art/build_kitchen_earthenware_jar.py" -- \
  "$out/kitchen_earthenware_jar.glb" --blend "$out/kitchen_earthenware_jar.blend"
cmp "$art/kitchen_earthenware_jar.glb" "$out/kitchen_earthenware_jar.glb"
blender -b -t 6 --python-exit-code 1 -P "$qa/render_kitchen_earthenware_jar.py" -- \
  "$out/kitchen_earthenware_jar.glb" "$out/previews"
cp "$qa/check_kitchen_earthenware_jar.gd" "$out/"
printf '[application]\nconfig/name="VAC Hũ đất QA"\n' > "$out/project.godot"
"${GODOT_BIN:-godot}" --headless --path "$out" --editor --import
"${GODOT_BIN:-godot}" --headless --path "$out" --script res://check_kitchen_earthenware_jar.gd
```
