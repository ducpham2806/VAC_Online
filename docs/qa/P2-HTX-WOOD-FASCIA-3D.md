# VAC P2 · Diềm gỗ biển HTX 3D

**LT-02 / AR-60, 03/12/2026.** Mẫu rời, chưa gắn. Main đối chiếu `4fe51b8e5335291d2697fd5344b09a0ff77eeb79`.

## Phạm vi
- Director: một tấm gỗ nâu đậm làm nền biển; không ghép chữ, cột hoặc mái. Vùng bấm, đơn hàng, giá/thưởng, HUD, P1 và DB giữ nguyên.
- Design: [`farm.gd`](../../prototypes/vac-low-poly/farm.gd#L225-L233) diềm cũ 1.41 × .18 × .08 m, tâm `(5.14,1.270,.540)`; nếu được duyệt gắn, gốc đáy ở `(5.14,1.180,.540)`. Mặt trước Z=.580; neo Label3D Z=.590 cách .010 m. Cột trước không chạm tấm cũ, không kéo dày để bắc cầu. Vùng bấm vẫn dùng hộp riêng.
- Mép mái cũ hơi vượt mặt tấm ở phần trên theo bao hình, chưa kiểm che chữ thật. Chừa mặt trung tâm phẳng và kiểm từ camera quầy khi tích hợp.
- Art: GLB 14.664 byte, 310 tam giác, SHA-256 `b3f01796f36fbdb493e241b70dc4bbb879032643e09635144876a132d8ee636c`; đáy Y=0, +Z hướng trước. Màu gỗ nâu đậm, bo cạnh; không có ký tự, họa tiết trung tâm hay decal.
- Dev: hai ảnh studio từ GLB 1280×720 và 844×390. Ảnh tấm trơn, không kiểm độ đọc chữ trong game.
- QC: Godot 4.7.2 nhập và tạo instance; một khối kín 157 đỉnh/465 cạnh/310 tam giác sau gộp. 42 tia ở vùng chữ dự kiến chỉ trúng hai mặt Z=±.040. Chiếu mảng mặt trước trung tâm đo .090 m², một vật liệu mờ. Chưa thử chữ trong cảnh.
- Tool: Game Studio Agents `game-production-scrum`, `evidence-collector`, `code-reviewer`. Graphify 0.9.105 AST mới bằng `scripts/graphify-build.sh --force`, query `P2 HTX wooden fascia Label3D _htx_stall AR-60 LT-02`, 3.458 nút/9.566 cạnh; xác minh đúng đoạn GDScript. Không dùng Sprite Forge/Pixelfx cho mesh.

## Tái tạo
Từ `prototypes/vac-low-poly/art`, dùng Blender 4.3.2:
```sh
blender -b --python-exit-code 1 --python build_htx_wood_fascia.py -- /tmp/htx_wood_fascia.glb
cmp htx_wood_fascia.glb /tmp/htx_wood_fascia.glb
blender -b -t 6 --python-exit-code 1 --python preview_htx_wood_fascia.py -- htx_wood_fascia.glb /tmp/htx-fascia-preview
python3 check_htx_wood_fascia.py htx_wood_fascia.glb --godot godot --logs-dir /tmp/htx-fascia-qa
```

Không gắn quầy, không kiểm WebGL2 hay thiết bị thật; không push, merge, deploy.
