# P2 · Bó củi chẻ dự trữ Bếp Củi

Mẫu rời theo [LT-02](../07_LO_TRINH.md) và [AR-01, AR-60](../05_ART_AUDIO.md). Ba thanh củi trong [cảnh Bếp](../../prototypes/vac-p2-godot/Godot-Thu-Trung-Hai-O/KitchenArt.gd#L33-L35) là mốc tỷ lệ. Chúng vẫn thuộc [GLB Lò đất](P2-CLAY-WOOD-STOVE.md) khi dùng mẫu lò.

## Mốc mẫu

- Bó gồm năm thanh gỗ chẻ chưa đốt xếp hai tầng, ba thanh dưới và hai thanh trên, với hai đai buộc. Vỏ gỗ sẫm và lát gỗ chẻ sáng giúp phân biệt từng thanh khi nhìn từ đầu bó.
- Gốc tại tâm đáy. Đơn vị mét, trục Y hướng lên và đầu bó tham chiếu hướng +Z. Củi nguồn trong cửa lò dài 0,48 m theo Z dùng để so tỷ lệ.
- Mẫu chưa có vị trí đặt chính thức. Chỉ dùng làm đạo cụ trang trí; không thêm ID, giá, tài nguyên hoặc tiêu hao khi nấu.

## Kết quả

- Bao tổng thể 0,384 × 0,2039 × 0,480 m theo X/Y/Z, đáy Y = 0. GLB 34.160 byte, 580 tam giác, 2 mesh và 4 surface vật liệu mờ. Blender 4.3.2 tái xuất khớp từng byte. SHA-256 `4edafb060114dff157457a857643c2ca9dc355eee76dde1eb0d0ca837cfdac3f`.
- Godot 4.7.2 nhập lạnh, xác nhận năm thanh, năm mặt đầu theo +Z và hai đai tại Z = ±0,115 m. Đối chứng dịch riêng hai đai 20 mm bị phát hiện ở cả hai vị trí, mã thoát 1.
- Blender Cycles render 1280×720 và 844×390. [Ảnh studio 844×390](../screenshots/p2-kitchen-firewood-bundle-844x390.webp) thấy đủ năm đầu gỗ và hai đai. Chưa kiểm hiển thị ở vị trí trong Bếp, WebGL2 hay thiết bị thật.

## Tái lập

Tại gốc repo, dùng Blender 4.3.2 và Godot 4.7.2. Đặt `GODOT_BIN` nếu tên executable khác.

```sh
art=prototypes/vac-low-poly/art
qa=prototypes/vac-low-poly/qa
out=$(mktemp -d)
blender -b --python-exit-code 1 -P "$art/build_kitchen_firewood_bundle.py" -- \
  "$out/kitchen_firewood_bundle.glb" --blend "$out/kitchen_firewood_bundle.blend"
cmp "$art/kitchen_firewood_bundle.glb" "$out/kitchen_firewood_bundle.glb"
blender -b -t 6 --python-exit-code 1 -P "$qa/render_kitchen_firewood_bundle.py" -- \
  "$out/kitchen_firewood_bundle.glb" "$out/previews"
cp "$qa/check_kitchen_firewood_bundle.gd" "$out/"
printf '[application]\nconfig/name="VAC Kitchen Firewood QA"\n' > "$out/project.godot"
"${GODOT_BIN:-godot}" --headless --path "$out" --editor --import
"${GODOT_BIN:-godot}" --headless --path "$out" --script res://check_kitchen_firewood_bundle.gd
```
