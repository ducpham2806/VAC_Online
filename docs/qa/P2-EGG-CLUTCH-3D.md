# P2 · Cụm Trứng Gà Ta 3D · 02/12/2026

**LT-02 / AR-01, AR-60.** Một cụm hai vỏ trứng tĩnh để duyệt hình. Tổ rơm, hitbox và diễn biến của hai ô Chuồng vẫn thuộc phòng gốc. Hai vỏ là minh họa; một lần thu hợp lệ vẫn ghi nhận một trứng. Không thêm hiệu ứng, vật phẩm hay chỉnh kinh tế, DB hoặc tuyến P1.

## O · Hợp đồng
- Trong phòng Chuồng hiện tại, tổ tồn tại riêng với phần trứng; `CoopArt.show_board` chỉ hiện cụm tại ô đã có gà và đủ lứa. Mẫu chỉ thay hình nếu có lượt tích hợp riêng. Giữ trạng thái engine, thứ tự ô và mốc VFX hiện có.
- Tâm X/Z của GLB ở gốc, đáy Y=0. Gốc nội dung cũ nằm gần giữa hai vỏ, khác gốc đáy mới. Không gắn trực tiếp cùng Y rồi coi là đúng: lần lắp cần đo lại khoảng đứng, khoảng hở với vành và đường nhìn của từng tổ. Không đụng ID hoặc số lượng trong dữ liệu.
- Hợp đồng tài sản: một mesh, hai vỏ tách rời, mat mờ, kích thước không quá 0,50 × 0,31 × 0,30 m (X/Y/Z), không quá 700 tam giác, không texture, rig, hoạt ảnh hoặc collider.

## W · Bốn nhóm song song
- **Design/Economy:** đối chiếu mục GP-13/14, KT-21, AR-01/60, nguồn `CoopArt.gd` và bài kiểm nút thu hai ô. Không suy số lượng từ hình vỏ.
- **Art:** `prototypes/vac-low-poly/art/animals/egg_clutch.glb` và `build_egg_clutch.py`. Hai vỏ khép kín, 480 tam giác, 28.948 byte; kích thước X/Y/Z 0,428045 × 0,274347 × 0,241006 m. Blender 4.3.2 tái xuất trùng byte.
- **Dev:** `render_egg_clutch.py` tạo hai ảnh 1280×720, 844×390. Nền phẳng chỉ nằm trong cảnh render, không phải tổ, map hay screenshot gameplay.
- **QC:** `prototypes/vac-low-poly/qa/check_egg_clutch_glb.py` và companion GDScript nhập trong dự án Godot tạm. Godot 4.7.2 nhập đạt: đúng hai thành phần 240 + 240 tam giác, chân Y=0, không cạnh hở hoặc bất thường; ca dương cùng một vật liệu đạt, ca một vỏ và URI ngoài bị từ chối.

## Cách tái kiểm
Đứng ở gốc repo. Đặt `ART=prototypes/vac-low-poly/art`, `OUTPUT` là thư mục xuất riêng và `GODOT_BIN` là Godot 4.7.2.

```sh
blender -b --python-exit-code 1 --python "$ART/build_egg_clutch.py" -- "$OUTPUT/rebuilt"
cmp "$ART/animals/egg_clutch.glb" "$OUTPUT/rebuilt/egg_clutch.glb"
blender -b -t 6 --python-exit-code 1 --python "$ART/render_egg_clutch.py" -- "$ART/animals/egg_clutch.glb" "$OUTPUT/previews"
python3 prototypes/vac-low-poly/qa/check_egg_clutch_glb.py "$ART/animals/egg_clutch.glb" --godot "$GODOT_BIN"
```

Graphify AST 0.9.105 + SQL trên nền vòng: `bash scripts/graphify-build.sh --force`; `graphify query "CoopArt clutch show_board mature eggs harvest slot reward"`: 3.233 nút, 8.760 cạnh; đối chiếu lại đường render và trạng thái tại nguồn. Không semantic/Sprite Forge/Pixelfx.

## R · Rà độc lập và bàn giao
- Reviewer độc lập kiểm `4c22c21` so với `70c344d`: chỉ năm tệp mẫu/công cụ; Blender tái xuất trùng byte, Godot nhập lại đạt, ảnh rõ hai vỏ và không cắt. Bản vá riêng áp thử trên cây exact-main `1d4d96b`, năm tệp trùng byte, chạy lại Godot đạt.
- Typecheck, 548/548 unit tests trên 129 tệp, build và kiểm tài liệu đạt.
- **Chờ duyệt dáng.** Chưa đo fit trong phòng, chưa móc vào hai ô hay kiểm màn WebGL2/PWA/điện thoại. Nếu gắn ở lượt riêng, đo lại Y local; tái dùng bài kiểm `Godot-Thu-Trung-Hai-O/qa/check_live.gd` cho ô chưa đủ lứa, đúng đích, không ảnh hưởng ô kia, cue +1 và thao tác lặp. Không đổi cơ chế thu. Chưa merge hay deploy.
