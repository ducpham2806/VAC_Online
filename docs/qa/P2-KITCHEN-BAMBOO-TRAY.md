# P2 · Mẹt tre tròn Bếp Củi

Đạo cụ rời theo [LT-02](../07_LO_TRINH.md) và [AR-01, AR-60](../05_ART_AUDIO.md). Mẹt có dáng tròn lòng nông, mặt nan đan và vành tre nổi. Phần tre dùng sắc nâu mật ong và bề mặt mờ để đọc được cả vành lẫn hướng đan khi nhìn chéo.

## Mốc mẫu

- Gốc ở tâm đáy. Trục Y là chiều cao, đơn vị mét. Đường kính ngoài tham chiếu 0,62 m, đỉnh vành cao 0,052 m. Mặt đan nằm thấp hơn vành.
- [Bàn soạn](P2-KITCHEN-PREP-TABLE.md) có chiều sâu 0,93 m để đối chiếu tỷ lệ. Mẫu chưa có điểm đặt chính thức. Neo Bát Cơm và bố cục hiện hành dùng thông số của cảnh.
- Mẹt là đạo cụ trang trí, chưa được gắn. Công thức, kho, vật phẩm và tương tác thuộc hệ thống hiện hành.

## Kết quả

- GLB 170.940 byte, 3.088 tam giác, hai mesh và bốn surface vật liệu mờ. Hai lớp nan ở cao độ 13 mm và 15 mm tạo mặt đan. Blender 4.3.2 tái xuất khớp từng byte. SHA-256 `a22d0d55df071d11b74d7aae56f2e22aace5f2b72e811be899756a230fad2d86`.
- Godot 4.7.2 nhập lạnh và kiểm 25 tia. Đường kính ngoài đạt 0,620 m. Vành cao 0,052 m và giữa mặt đan cao khoảng 0,015 m. Đối chứng ép thân và vành xuống một nửa chiều cao bị bắt, mã thoát 1.
- Blender Cycles render 1280×720 và 844×390. [Ảnh studio 844×390](../screenshots/p2-kitchen-bamboo-tray-844x390.webp). Chưa kiểm hiển thị ở tỉ lệ cảnh Bếp, WebGL2 hay thiết bị thật.

## Tái lập

Tại gốc repo, dùng Blender 4.3.2 và Godot 4.7.2. Đặt `GODOT_BIN` nếu tên executable khác.

```sh
art=prototypes/vac-low-poly/art
qa=prototypes/vac-low-poly/qa
out=$(mktemp -d)
blender -b --python-exit-code 1 -P "$art/build_kitchen_bamboo_tray.py" -- \
  "$out/kitchen_bamboo_tray.glb" --blend "$out/kitchen_bamboo_tray.blend"
cmp "$art/kitchen_bamboo_tray.glb" "$out/kitchen_bamboo_tray.glb"
blender -b -t 6 --python-exit-code 1 -P "$qa/render_kitchen_bamboo_tray.py" -- \
  "$out/kitchen_bamboo_tray.glb" "$out/previews"
cp "$qa/check_kitchen_bamboo_tray.gd" "$out/"
printf '[application]\nconfig/name="VAC Kitchen Bamboo Tray QA"\n' > "$out/project.godot"
"${GODOT_BIN:-godot}" --headless --path "$out" --editor --import
"${GODOT_BIN:-godot}" --headless --path "$out" --script res://check_kitchen_bamboo_tray.gd
```
