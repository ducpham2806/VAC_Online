# P2 · Áo nâu Điền chủ 3D · 03/12/2026

AR-60, LT-02. Asset rời cho thân áo trong mẫu, không làm cả nhân vật. Không đổi cách chơi, kinh tế, UI, pha P1 hay DB. Nhánh `mooncat/vac-farmer-work-shirt-20261203-1205`.

| Vai trò | Bằng chứng |
|---|---|
| Director | Chốt một thân áo .52 × .52 × .35 m, gốc Y=0, mặt trước +Z. Game Studio Agents: game-production-scrum (phạm vi), evidence-collector (ảnh/import), code-reviewer (rà độc lập). |
| Design | `farm.gd:_farmer` đặt khối thân cũ tại (−.25,.68,1.22), gốc đáy mẫu mới dự kiến (−.25,.42,1.22) nếu ghép. Bao hình đầu, tay, chân cũ giao với thân lần lượt .09 m theo Y, .074 m theo X mỗi tay và .16 m theo Y; đây là giao bao, không bảo đảm khớp mesh. Không đổi đầu, tay, chân, trang bị hay ID. |
| Art | Thân áo đất nung, nẹp trước +Z và cổ chữ V. GLB 468 tam giác, 41.960 byte, vật liệu mờ, không rig hoặc texture ngoài. SHA-256 `a780308939ec360eb7dd6c989339698696cca5c5aeec48fbb7c0708312c012bc`. |
| Dev | Ảnh studio 1280×720 và 844×390 để đọc cổ áo và đường giữa thân; không phải ảnh game. |
| QC | Godot 4.7.2 nhập lạnh đạt, sáu tia xác nhận nẹp +Z và cổ lõm thật. Sáu ca lỗi bị loại, gồm cổ bị lấp và nẹp quay ngược. Blender xuất lại trùng từng byte. |

Graphify 0.9.105: `bash scripts/graphify-build.sh --force` và `graphify query 'farm farmer torso shirt AR-60 standalone character shell' --budget 330` trên nền sạch (3.877 nút/10.500 cạnh); bổ sung đọc GDScript nguồn. Không dùng công cụ pixel cho mesh. Gói bằng chứng Canvas tĩnh thêm metadata gốc theo [định dạng project archive OhMyGame](https://github.com/WhiteTowerAI/ohmygame/blob/ae465347b11e4c15b2e4aefdcf9113cfd4dbaf9b/docs/project-archives.md); chưa mở/nhập thật trong app, không dùng provider.

## Tái tạo

Từ gốc checkout. Dùng Blender 4.3.2 và Godot 4.7.2; đặt `GODOT_BIN` nếu Godot chưa có trong PATH.

```sh
cd prototypes/vac-low-poly/art
blender -b -t 4 --python-exit-code 1 -P build_farmer_work_shirt.py -- /tmp/work-shirt-replay.glb
cmp farmer_work_shirt.glb /tmp/work-shirt-replay.glb
python3 check_farmer_work_shirt.py farmer_work_shirt.glb --godot "${GODOT_BIN:-godot}"
blender -b -t 6 --python-exit-code 1 -P preview_farmer_work_shirt.py -- farmer_work_shirt.glb /tmp/work-shirt-preview
```

Typecheck, 544/544 Vitest, build (cảnh báo chunk có sẵn) và check:docs đạt.

**Chờ:** kiểm khe cổ và khớp tay/chân trong cảnh nếu được duyệt gắn. Chưa kiểm animation, WebGL2 hoặc điện thoại.
