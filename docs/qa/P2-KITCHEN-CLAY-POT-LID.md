# P2 · Nồi Đất Bếp Củi có nắp nhấc

Mẫu rời duyệt dáng đất nung và động tác nhấc nắp theo [LT-02](../07_LO_TRINH.md) và [AR-60](../05_ART_AUDIO.md). Dẫn xuất từ [Nồi Đất hiện hữu](../../prototypes/vac-p2-godot/Godot-Thu-Trung-Hai-O/asset/noi-dat.glb). [Chum đất cảnh](P2-CLAY-JAR-3D.md) là một mẫu khác.

## Phạm vi

- Giữ dáng ngoài của thân, vành, nắp và núm. Bản động mở miệng và có thành trong cùng đáy lòng để thấy hốc khi nắp nhấc.
- Clip `PotLidLift` dài 2 giây. Nắp và núm đi cùng nhau, nhấc khoảng 0,12 m trong trục +Y của GLB rồi hạ lại. Thân giữ nguyên trong suốt clip.
- [Cảnh Bếp](../../prototypes/vac-p2-godot/Godot-Thu-Trung-Hai-O/KitchenArt.gd) vẫn đọc model tĩnh. [GP-30](../01_GAMEPLAY.md#gp-30--xưởng-và-bếp-qd-08) giữ hợp đồng khám phá công thức. Đây là chuyển động duyệt hình. Bước nối hiệu ứng vào Bếp cần xác định sự kiện phát, kiểm khu vực và lớp hơi, cùng tùy chọn giảm chuyển động.

## Kết quả kiểm

- Bản GLB 41.904 byte, xuất lại trùng từng byte bằng Blender 4.3.2. SHA-256 là `ae38688cd2c811e3aa6202bac6cc6bf24edda76579be7b903e1b72e5d3011dd9`. Bốn tia qua miệng nồi chạm đáy lòng ở Y=0,071. Mẫu cũ chặn ở Y=0,712. Đối chiếu 442 tam giác gốc còn lại của thân, vành, nắp và núm khớp vị trí và thứ tự đỉnh.
- Godot 4.7.2 nhập GLB và kiểm clip ở 0, 1 và 2 giây. Thân đứng yên. Tại giây 1, neo nắp nâng 0,120 m và mép thấp nhất hở khoảng 0,081 m so với vành. Hai đầu khép cùng vị trí. Đối chứng chỉ đổi tên clip sang `PotLidGone` làm checker trả mã 1.
- Blender Cycles CPU render ảnh 1280×720 và 844×390 từ cùng GLB. Ảnh đóng đầu/cuối trùng từng pixel RGB ở 844×390. GIF có 20 khung trong 2 giây. Cảnh Bếp, click, WebGL2 và thiết bị thật chưa được kiểm.
- Typecheck, 527/527 test, build và check:docs đạt. Graphify 0.9.105 chạy AST cục bộ trên `00c1ae2`. GDScript được đọc trực tiếp. Dùng playbook Game Studio technical-artist, game-feel và game-qa-playtest.

## Chạy lại

Các lệnh chạy từ gốc repo. Dùng Blender 4.3.2, ImageMagick để tạo GIF và Godot 4.7.2. Đặt `GODOT_BIN` cho tên executable khác.

```sh
art=prototypes/vac-low-poly/art
qa=prototypes/vac-low-poly/qa
source=prototypes/vac-p2-godot/Godot-Thu-Trung-Hai-O/asset/noi-dat.glb
out=$(mktemp -d)
blender -b --python-exit-code 1 -P "$art/build_kitchen_clay_pot.py" -- \
  "$out/kitchen_clay_pot.glb" --source "$source" --blend "$out/kitchen_clay_pot.blend"
cmp "$art/kitchen_clay_pot.glb" "$out/kitchen_clay_pot.glb"
blender -b -t 6 --python-exit-code 1 -P "$qa/render_kitchen_clay_pot.py" -- \
  "$out/kitchen_clay_pot.glb" "$out/previews"
cp "$qa/check_kitchen_clay_pot.gd" "$out/"
printf '[application]\nconfig/name="VAC Nồi Đất QA"\n' > "$out/project.godot"
"${GODOT_BIN:-godot}" --headless --path "$out" --editor --import
"${GODOT_BIN:-godot}" --headless --path "$out" --script res://check_kitchen_clay_pot.gd
```
