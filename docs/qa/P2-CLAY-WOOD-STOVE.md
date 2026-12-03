# P2 · Lò đất Bếp Củi 3D

Mẫu rời theo [LT-02](../07_LO_TRINH.md) và [AR-60](../05_ART_AUDIO.md#ar-60--chuyển-hệ-đồ-họa-low-poly-theo-từng-lớp), lấy mốc hình học trong [nội thất Bếp](../../prototypes/vac-p2-godot/Godot-Thu-Trung-Hai-O/KitchenArt.gd).

## Phạm vi

- Bệ và thân lò đất nung mờ, cửa hướng +Z trong hệ trục Godot, có mặt trong và củi tĩnh. Gốc ở cao độ đáy, thẳng dưới tâm thân lò, tương ứng `(-0,43; 0,05; 0,23)` theo X/Y/Z trong cảnh nguồn. Tâm bệ lệch `(-0,01; 0; +0,02)` so với gốc.
- Bệ nguồn rộng 2,80 và sâu 1,92 đơn vị mô hình. Điểm kê Nồi tham chiếu cục bộ là `(0; 0,715; 0,05)`. Mẫu riêng để duyệt trước khi thay khối hình trong cảnh Bếp.
- Củi là chi tiết trang trí. Luồng nấu, chế độ Bếp, Nồi Đất, Bát Canh, giao diện Kho và dữ liệu giữ nguyên.

## Kết quả

- GLB dài 22.712 byte, 348 tam giác, tái xuất từ gói bằng Blender 4.3.2 khớp từng byte. SHA-256 `5a541bf1087be3287fad2e78305b2e0f96b7989ab10e003e6d3f4096e9a687a0`.
- Godot 4.7.2 headless nhập mẫu tĩnh. Bao tổng thể 2,800 × 0,715 × 1,920 m, đáy Y=0. Tia từ +Z chạm mặt khung ở Z=0,810 và vách trong ở Z=0,175, xác nhận hốc sâu 0,635 m. Checker bắt đối chứng đổi tên `Firebox`, mã thoát 1.
- Hai ảnh Blender Cycles CPU từ GLB đúng cỡ 1280×720 và 844×390. Reviewer xem rõ mặt khung, cửa và ba thanh củi. Cảnh Bếp, vị trí Nồi khi đặt thực, WebGL2 và thiết bị thật còn chờ kiểm.
- Typecheck, 544/544 test, build và check:docs đạt. Graphify 0.9.105 AST chạy cục bộ trên `8b52149` với 3.877 nút, 10.500 cạnh. Dùng technical-artist, create-game-assets và game-qa-playtest.

## Tái lập

Tại gốc repo, dùng Blender 4.3.2 và Godot 4.7.2. Đặt `GODOT_BIN` nếu executable Godot có tên khác.

```sh
art=prototypes/vac-low-poly/art
qa=prototypes/vac-low-poly/qa
out=$(mktemp -d)
blender -b --python-exit-code 1 -P "$art/build_clay_wood_stove.py" -- \
  "$out/clay_wood_stove.glb" --blend "$out/clay_wood_stove.blend"
cmp "$art/clay_wood_stove.glb" "$out/clay_wood_stove.glb"
blender -b -t 6 --python-exit-code 1 -P "$qa/render_clay_wood_stove.py" -- \
  "$out/clay_wood_stove.glb" "$out/previews"
cp "$qa/check_clay_wood_stove.gd" "$out/"
printf '[application]\nconfig/name="VAC Lò đất QA"\n' > "$out/project.godot"
"${GODOT_BIN:-godot}" --headless --path "$out" --editor --import
"${GODOT_BIN:-godot}" --headless --path "$out" --script res://check_clay_wood_stove.gd
```
