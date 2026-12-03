# P2 · Nền ruộng lúa 3D · 03/12/2026

**Scope:** asset riêng cho lớp thế giới AR-60, LT-02; không phải tích hợp cảnh. Không sửa lúa, đất logic, core, kinh tế, thao tác/điểm chạm, P1 hay DB. Nhánh `mooncat/vac-rice-plot-earth-20261203-1005`.

| Vai trò | Bằng chứng |
|---|---|
| Director | Đối chiếu cây lúa GLB, bờ ao, đường đất đã có. Chỉ thay mô hình nền 1,98 × 0,09 × 3,25 m, không đụng Phiên VAC riêng. Game Studio Agents: game-production-scrum (chốt phạm vi), evidence-collector (đo/import/render), code-reviewer (rà diff độc lập). |
| Design/Economy | `farm.gd` _rice_plot dùng nền tại (−4,50; 0,14; 2,28) và (−2,32; 0,14; 2,28), cách 0,20 m. Giữ mặt trên tại Y=.09 local để tương thích 28 điểm trồng mỗi luống. Mép hình hiện vượt vùng nhấn 0,005 m ở đầu −Z; không nới và không sửa hitbox. |
| Art | Blender 4.3.2 → GLB Y=0; đất mờ, không cây, nước, texture hoặc animation. 378 tam giác, 23.192 byte; SHA-256 `3ecba2d72f823610490ad7e01cb3c4cd091d89cd2702e3fb9ea5489d3098c402`. |
| Dev | Renderer Blender tách biệt, góc trực giao, ảnh studio 1280×720 và 844×390; không phải ảnh game. |
| QC | Godot 4.7.2 import lạnh thành công, 7 vật liệu mờ, 28/28 ô tiếp xúc phẳng quanh các neo. Sáu ca sai bị loại: URI ngoài, lệch gốc, lưới hở, bóng, quá ngân sách, mặt đất lõm dưới cây. |

## Cách kiểm

Typecheck, Vitest 544/544, build (cảnh báo chunk có sẵn) và check:docs qua. Trong `prototypes/vac-low-poly/art`: nguồn `build_rice_plot_earth.py`, mô hình `rice_plot_earth.glb`, công cụ `preview_rice_plot_earth.py` và `check_rice_plot_earth.py`. Graphify 0.9.105, từ gốc checkout: `bash scripts/graphify-build.sh --force` và `graphify query 'farm Godot source scenery props produce crate sign rural Vietnamese diorama AR-60'` trên bản nền lưu riêng; 3.877 nút/10.500 cạnh, AST được bổ sung bằng đọc GDScript gốc. Không dùng Pixelfx/Sprite Forge cho mesh 3D.

Chạy từ gốc checkout. Đặt `GODOT_BIN` nếu Godot 4.7.2 không có trong PATH.

```sh
cd prototypes/vac-low-poly/art
blender -b -t 4 --python-exit-code 1 -P build_rice_plot_earth.py -- /tmp/rice-plot-replay.glb
cmp rice_plot_earth.glb /tmp/rice-plot-replay.glb
python3 check_rice_plot_earth.py rice_plot_earth.glb --godot "${GODOT_BIN:-godot}"
blender -b -t 4 --python-exit-code 1 -P preview_rice_plot_earth.py -- rice_plot_earth.glb /tmp/rice-plot-preview
```

**Chờ:** so sánh trong cảnh khi được duyệt ghép; lần này không xác minh tương tác trong game, WebGL2, iPhone/Android, staging hay deploy.
