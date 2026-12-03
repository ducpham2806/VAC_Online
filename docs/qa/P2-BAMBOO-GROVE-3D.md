# AR-60 / LT-02 · Khóm tre trang trí 3D · 03/12/2026

Một khóm tre sống trang trí P2, không phải hàng rào tre, quầy HTX hoặc cây có thể thu hoạch. Không đổi bản chơi, các cảnh Godot đã giao, P1, kinh tế, hitbox, vật phẩm, dữ liệu hoặc DB.

- **Director:** mẫu rời theo [AR-01/60](../05_ART_AUDIO.md), vật liệu mờ và tông tre/xanh trầm, hình dáng ba thân thanh có đốt.
- **Art:** [GLB](../../prototypes/vac-low-poly/art/bamboo_grove.glb) và [nguồn Blender](../../prototypes/vac-low-poly/art/build_bamboo_grove.py). Ba thân có năm đốt mỗi thân, sáu nhánh và 30 lá hẹp. Không texture, rig, collider hoặc chuyển động. Gốc tại Y=0, bao 1,062 × 2,298 × 0,853 m. 1.764 tam giác, 125.312 byte; SHA-256 `68005cf884ba39cdc16a00d8ccd151548eeaae7824f3cc665f5cd40c8ee4e92e`.
- **Design:** [chuẩn tre P1](../../art/prompts/p1_nature.md) là atlas riêng. Khóm này là hình nền. Hai neo thử `(-5.65,.14,-5.62)` và `(5.55,.14,-4.90)`, tỉ lệ 1 và không xoay, cách mép nền tối thiểu 0,214/0,314 m theo bao mặt bằng bảo thủ. Chưa gắn hoặc xác nhận độ che vật tương tác từ camera bản đồ.
- **Dev:** [trình dựng ảnh](../../prototypes/vac-low-poly/art/preview_bamboo_grove.py) chụp mẫu rời 1280×720 và 844×390, không phải ảnh trong game.
- **QC:** [kiểm mẫu](../../prototypes/vac-low-poly/art/check_bamboo_grove.py), nhập lạnh Godot 4.7.2. Kiểm hình học cho thấy nhánh giao thân và lá giao nhánh, không chỉ đứng gần. Typecheck, 546/546, build và check:docs đạt. Chặn bốn GLB lỗi và một đối chứng hình học thiếu thân. Chưa kiểm Bản đồ/WebGL2/PWA/thiết bị thật.

Dùng các playbook `game-production-scrum` chốt phạm vi, `evidence-collector` đối chiếu ảnh/import, `code-reviewer` kiểm độc lập. Graphify 0.9.105 dựng AST đúng cây `61e62fd` (4.280 nút, 11.597 cạnh) và truy vấn `AR-60 bamboo grove Vietnamese low-poly farm scenery bamboo living fence boundary tree`. Không dùng Sprite Forge/Pixelfx cho mesh tĩnh. Asset Canvas kiểm ngoại tuyến, chưa mở trong app OhMyGame.

**Lệch tài liệu phát hiện khi rà:** [ghi chú prompt P1](../../art/prompts/p1_nature.md#L35) còn mô tả cây đa là đối tượng chặt. Nguồn hiện hành [QD-85](../08_QUYET_DINH.md#L51) và [GP-14](../01_GAMEPLAY.md#L87) giữ cây đa, chỉ cây xoan già là gốc chặt lấy Gỗ. Mẫu tre này không kế thừa thuộc tính chặt; đặt việc sửa prompt cũ riêng, không sửa luật trong lượt asset.

Tái lập từ gốc repo với Blender 4.3.2 và Godot 4.7.2:

```bash
ART=prototypes/vac-low-poly/art
OUT=$(mktemp -d)
blender -b --python-exit-code 1 --python "$ART/build_bamboo_grove.py" -- "$OUT/tre.glb"
cmp "$OUT/tre.glb" "$ART/bamboo_grove.glb"
blender -b --python-exit-code 1 --python "$ART/preview_bamboo_grove.py" -- "$ART/bamboo_grove.glb" "$OUT/preview"
python3 "$ART/check_bamboo_grove.py" "$ART/bamboo_grove.glb" --godot godot
```
