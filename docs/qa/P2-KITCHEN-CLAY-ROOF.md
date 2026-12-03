# P2 · Mái ngói đất nung Bếp Củi

Mẫu rời theo [LT-02](../07_LO_TRINH.md) và [AR-01, AR-60](../05_ART_AUDIO.md), dựa trên tấm mái và 11 gờ ngói trong [KitchenArt.gd](../../prototypes/vac-p2-godot/Godot-Thu-Trung-Hai-O/KitchenArt.gd#L25-L29). [Khung gỗ Bếp](P2-KITCHEN-ROOF-FRAME.md) và [mái quầy HTX](P2-HTX-CLAY-ROOF-3D.md) có phiếu và GLB riêng.

## Mốc đặt

- GLB ở tư thế phẳng với gốc tại tâm tấm, kích thước tấm 4,92 × 0,13 × 1,36 m theo X/Y/Z. Khi thử trong cảnh, đặt tại `(0, 2.10, -1.59)` và xoay X đúng một lần `+0.20 rad`.
- Mười một gờ chạy dọc Z, cách tâm 0,43 m theo X, các tim ngoài ở X = ±2,15 m. Tâm gờ trong hệ phẳng có Y xấp xỉ 0,07154 m, Z xấp xỉ −0,01450 m. Với phép xoay trên, mái hạ dần về phía +Z.
- Mẫu giữ vị trí phần mái theo cảnh gốc. Tấm nguồn giao với xà gỗ theo chiều đứng khoảng 11–60 mm trong vùng sâu của xà. Cần xem chỗ tiếp giáp trong cảnh trước khi tích hợp.

## Kết quả

- GLB 70.180 byte, 1.056 tam giác, 2 mesh với 4 surface và 3 vật liệu đất nung đục. Tái xuất Blender 4.3.2 khớp từng byte. SHA-256 `206b63e409e05b2c33eb9b1009bedb40bb9a4ee17776880532391c493a0a0b10`. Nguồn Blender giữ từng gờ chỉnh riêng.
- Godot 4.7.2 headless nhập lạnh và kiểm 11 gờ. Gờ cao hơn rãnh 0,041 m, các tâm sau phép đặt khớp mốc cảnh. Đối chứng chỉ đổi tên `TileRidges` bị báo thiếu cụm gờ, mã thoát 1.
- Blender Cycles CPU render mẫu ở góc nghiêng 0,20 rad, cỡ 1280×720 và 844×390. [Ảnh studio 844×390](../screenshots/p2-kitchen-clay-roof-844x390.webp). Cần kiểm tiếp giáp xà, độ che và hình ảnh WebGL2 khi duyệt lắp cảnh.

## Tái lập

Tại gốc repo, dùng Blender 4.3.2 và Godot 4.7.2. Đặt `GODOT_BIN` nếu tên executable khác.

```sh
art=prototypes/vac-low-poly/art
qa=prototypes/vac-low-poly/qa
out=$(mktemp -d)
blender -b --python-exit-code 1 -P "$art/build_kitchen_clay_roof.py" -- \
  "$out/kitchen_clay_roof.glb" --blend "$out/kitchen_clay_roof.blend"
cmp "$art/kitchen_clay_roof.glb" "$out/kitchen_clay_roof.glb"
blender -b -t 6 --python-exit-code 1 -P "$qa/render_kitchen_clay_roof.py" -- \
  "$out/kitchen_clay_roof.glb" "$out/previews"
cp "$qa/check_kitchen_clay_roof.gd" "$out/"
printf '[application]\nconfig/name="VAC Kitchen Clay Roof QA"\n' > "$out/project.godot"
"${GODOT_BIN:-godot}" --headless --path "$out" --editor --import
"${GODOT_BIN:-godot}" --headless --path "$out" --script res://check_kitchen_clay_roof.gd
```
