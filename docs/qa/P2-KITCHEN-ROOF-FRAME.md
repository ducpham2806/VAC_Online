# P2 · Khung gỗ đỡ mái Bếp Củi

Mẫu rời theo [LT-02](../07_LO_TRINH.md) và [AR-01, AR-60](../05_ART_AUDIO.md), dựng theo hai cột và xà ngang trong [cảnh Bếp tham chiếu](../../prototypes/vac-p2-godot/Godot-Thu-Trung-Hai-O/KitchenArt.gd#L22-L24).

## Mốc đặt mẫu

- Gốc dưới giữa hai cột. Tọa độ tham chiếu trong cảnh Godot là `(0, 0.05, -1.40)`. Tỉ lệ 1 đơn vị = 1 m.
- Hai tim cột ở X = ±2,20 m. Xà rộng 4,70 m, mặt dưới cao 1,775 m và đỉnh cao 1,985 m so với gốc. Lòng giữa hai cột rộng 4,23 m. Toàn khung có biên Z từ −0,14 tới +0,10 m.
- Hai chốt gỗ chìm ở mặt trước xà. Mái nghiêng và thanh ngói thuộc cảnh tham chiếu. Asset rời chưa được gắn vào Bếp hoặc Kho.
- Vật liệu gỗ mờ, màu phẳng. Asset dùng GLB tự chứa và không có clip hoặc collider.

## Bằng chứng mẫu rời

- GLB 21.816 byte, 284 tam giác, 3 vật liệu, 0 ảnh texture. Blender 4.3.2 xuất lại khớp từng byte. SHA-256 `628cfea5822ae72dec340dd14ea42fc6be8ce68f11ea31af05df52b48080fb5f`.
- Godot 4.7.2 headless import mới đo bao 4,70 × 1,985 × 0,24 m, đáy tại Y=0. Chín tia xuyên khoảng thông giữa hai cột, gồm Y=1,774 m ngay dưới xà. Tia đối chiếu chạm cả hai cột và xà. Bản chỉ đổi tên `Crossbeam` bị báo thiếu xà và trả mã thoát 1.
- Blender Cycles CPU render 1280×720 và 844×390. Có thể thấy trọn hai chân, xà và chốt trong [ảnh studio 844×390](../screenshots/p2-kitchen-roof-frame-844x390.webp).
- Cần kiểm hướng nhìn, độ che người chơi, WebGL2 và thiết bị thật sau khi được duyệt gắn vào cảnh.

## Tái lập

Tại gốc repo, dùng Blender 4.3.2 và Godot 4.7.2. Đặt `GODOT_BIN` nếu tên executable khác.

```sh
art=prototypes/vac-low-poly/art
qa=prototypes/vac-low-poly/qa
out=$(mktemp -d)
blender -b --python-exit-code 1 -P "$art/build_kitchen_roof_frame.py" -- \
  "$out/kitchen_roof_frame.glb" --blend "$out/kitchen_roof_frame.blend"
cmp "$art/kitchen_roof_frame.glb" "$out/kitchen_roof_frame.glb"
blender -b -t 6 --python-exit-code 1 -P "$qa/render_kitchen_roof_frame.py" -- \
  "$out/kitchen_roof_frame.glb" "$out/previews"
cp "$qa/check_kitchen_roof_frame.gd" "$out/"
printf '[application]\nconfig/name="VAC Kitchen Roof Frame QA"\n' > "$out/project.godot"
"${GODOT_BIN:-godot}" --headless --path "$out" --editor --import
"${GODOT_BIN:-godot}" --headless --path "$out" --script res://check_kitchen_roof_frame.gd
```
