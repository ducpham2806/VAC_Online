# P2 · Nền nông trại 3D · 03/12/2026

AR-60, LT-02. Dựng nền cỏ và mặt cắt đất cho mẫu diorama. Chỉ asset rời, không thay đường, ô trồng, vùng bấm, HUD, vòng chơi, kinh tế, P1 hay DB. Nhánh `mooncat/vac-farm-grass-foundation-20261203`.

| Vai trò | Bằng chứng |
|---|---|
| Director | Cố định phạm vi: đúng nền mẫu 12,8 × 1,16 × 12,8 m; giữ mặt cỏ phẳng, không gắn cảnh. Game Studio Agents: game-production-scrum, evidence-collector, code-reviewer. |
| Design | Nguồn `farm.gd:_make_farm`: đáy Y=−1,02, mặt cỏ Y=.14; gốc GLB mới đặt tại (0,−1,02,0) nếu ghép về sau. Hai lớp cỏ/đất cũ chồng cao độ khoảng 4 mm tại mặt bên; dùng một vỏ thay vì hai bề mặt trùng, chưa kiểm cảnh cũ có nhấp nháy không. Giữ đường, đế công trình, vùng bấm và camera. |
| Art | Một mô hình GLB Y-up, gốc đáy Y=0, mặt cỏ và lớp đất mờ. 608 tam giác, 41.032 byte. SHA-256 `ccc2dfa85daa33e595e669032147aa546f8a92b82e553b78d5d2a9cd31abbb72`. |
| Dev | Studio riêng 1280×720 và 844×390, ảnh thấy lớp cỏ/đất chứ không mô phỏng playtest. |
| QC | Godot 4.7.2 nhập lạnh đạt. 81/81 điểm trên mặt cỏ, đủ bốn góc cực biên; kiểm phủ kín 163,3284 m² ở phần tới sát mép. Bảy ca lỗi bị loại, gồm lõm mặt và cắt góc. Blender xuất lại trùng từng byte. |

Graphify 0.9.105 dựng AST trên nền sạch bằng `bash scripts/graphify-build.sh --force`, truy vấn `graphify query 'farm Godot base stacked landscape grass earth foundation' --budget 350`, 3.877 nút/10.500 cạnh; đối chiếu lại GDScript. Không chạy công cụ pixel art cho mesh. Đóng gói bằng chứng theo định dạng Asset Canvas tĩnh của OhMyGame; chưa thử app và không liên kết provider.

## Tái tạo

Từ gốc checkout. Dùng Blender 4.3.2 và Godot 4.7.2; đặt `GODOT_BIN` nếu Godot chưa có trong PATH.

```sh
cd prototypes/vac-low-poly/art
blender -b -t 4 --python-exit-code 1 -P build_farm_grass_foundation.py -- /tmp/farm-base-replay.glb
cmp farm_grass_foundation.glb /tmp/farm-base-replay.glb
python3 check_farm_grass_foundation.py farm_grass_foundation.glb --godot "${GODOT_BIN:-godot}"
blender -b -t 6 --python-exit-code 1 -P preview_farm_grass_foundation.py -- farm_grass_foundation.glb /tmp/farm-base-preview
```

Typecheck, 544/544 Vitest, build và check:docs đều đạt (build có cảnh báo kích thước chunk đã biết).

**Chờ:** nếu được duyệt ghép, đối chiếu đường, đế công trình, căn chỉnh camera và vùng bấm trong cảnh thực. Chưa xác minh game, WebGL2, điện thoại, staging hay deploy.
