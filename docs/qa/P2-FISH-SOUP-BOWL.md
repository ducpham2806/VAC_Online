# P2 · Bát Canh Cải Cá Rô Đồng 3D

Mẫu rời để duyệt hình theo [LT-02](../07_LO_TRINH.md) và [AR-60](../05_ART_AUDIO.md#ar-60--chuyển-hệ-đồ-họa-low-poly-theo-từng-lớp). [Catalog](../../data/catalog.csv) dùng mã `PROD_03`; [Kho P2](../../prototypes/vac-low-poly/integration/Inventory.gd) dùng nhãn **Canh Cải Cá Rô** cho trường `soup`.

## Hợp đồng hình ảnh

- Bát thấp, dùng dáng sứ từ [bát cơm của Bếp](../../prototypes/vac-p2-godot/Godot-Thu-Trung-Hai-O/asset/bat-com.glb). Phần món canh có mặt nước, rau cải và miếng cá nhìn từ góc chéo. Bát và phần món là model tĩnh.
- Phạm vi mẫu rời để duyệt dáng. P2 giữ luồng khám phá, nấu và nhận món hiện có. Giá, công thức, tác dụng, số món trong kho và dữ liệu lưu giữ theo các tuyến hiện hành.
- Mẫu có thể dùng làm nguồn để tạo icon Kho sau khi duyệt. Chờ xác nhận cách hiển thị trong cảnh Bếp và so với mẫu Cơm Trắng ở kích thước icon.

## Kết quả kiểm

- GLB tĩnh 60.072 byte, 1.024 tam giác, không texture. Tệp xuất từ bộ nguồn trong ZIP trùng từng byte với GLB. SHA-256 `c5fde6bd887e605dc800a8b7fa3d4053110336d91d5fbb258060e5b9ccab3151`.
- Godot 4.7.2 headless nhập mẫu trực tiếp. Đáy bát ở Y=0, mép trên vành Y=0,299; nước canh cao tối đa Y=0,277. Các đỉnh nước, rau và cá nằm trong hình bao của vành theo mặt phẳng X/Z. Đối chứng đổi tên node Fish làm checker báo đúng lỗi và trả mã 1.
- Blender Cycles CPU render thẳng từ GLB ở 1280×720 và 844×390. Ở cả hai ảnh studio thấy nước canh, rau và hai lát cá. Reviewer ghi nhận mặt nước phẳng, ít phản sáng. Cần kiểm độ đọc ở vị trí và kích thước thật của Bếp/Kho. Chưa kiểm WebGL2 hay thiết bị thật.
- Typecheck, 527/527 test, build và check:docs đạt. Graphify 0.9.105 AST chạy cục bộ trên `3e8ee9c`, có 3.195 nút và 8.847 cạnh. GDScript được đọc trực tiếp. Dùng create-game-assets, technical-artist và game-qa-playtest.

## Tái lập

Chạy từ gốc repo. Cần Blender 4.3.2 và Godot 4.7.2. Nếu executable Godot có tên khác, đặt `GODOT_BIN`.

```sh
art=prototypes/vac-low-poly/art
qa=prototypes/vac-low-poly/qa
source=prototypes/vac-p2-godot/Godot-Thu-Trung-Hai-O/asset/bat-com.glb
out=$(mktemp -d)
blender -b --python-exit-code 1 -P "$art/build_fish_soup_bowl.py" -- \
  "$out/fish_soup_bowl.glb" --source "$source" --blend "$out/fish_soup_bowl.blend"
cmp "$art/fish_soup_bowl.glb" "$out/fish_soup_bowl.glb"
blender -b -t 6 --python-exit-code 1 -P "$qa/render_fish_soup_bowl.py" -- \
  "$out/fish_soup_bowl.glb" "$out/previews"
cp "$qa/check_fish_soup_bowl.gd" "$out/"
printf '[application]\nconfig/name="VAC Bát Canh QA"\n' > "$out/project.godot"
"${GODOT_BIN:-godot}" --headless --path "$out" --editor --import
"${GODOT_BIN:-godot}" --headless --path "$out" --script res://check_fish_soup_bowl.gd
```
