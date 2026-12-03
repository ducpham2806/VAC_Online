# VAC P2 · Mái ngói quầy HTX 3D

**LT-02 / AR-60, 03/12/2026.** Mẫu rời, chưa gắn. Main đối chiếu `4fe51b8e5335291d2697fd5344b09a0ff77eeb79`.

## Phạm vi
- Director: mái ngói đất nung mờ, một khối rời; không kèm cột, mặt quầy, diềm hay chữ. Không đổi vùng bấm, giao phiếu, đơn hàng, kinh tế, HUD, P1 hoặc DB.
- Design: [`farm.gd`](../../prototypes/vac-low-poly/farm.gd#L219-L233) mái cũ 1.49 × .13 × 1.22 m, tâm `(5.14,1.40,−.03)`, nghiêng theo X `+.18 rad`. Mẫu mới chưa xoay, gốc ở đáy. Nếu duyệt gắn, áp góc cũ đúng một lần và dùng điểm đáy `(5.14,1.33605,−.04164)` theo tọa độ bản đồ để giữ tâm cũ.
- Cột sau có khe hình học cũ khoảng .032 m tại tâm cột; không tự thêm vật liệu để lấp. Cần kiểm mép mái, diềm và biển lúc gắn. Mép mái cũ có thể vượt hộp bấm HTX khoảng .035 theo X và .022 theo Z mỗi đầu; vùng bấm giữ nguyên.
- Art: tám dải ngói, bảy rãnh nông trong một khối kín; đã bỏ các đoạn lưới dư để đạt ngân sách 750 tam giác. Bản cuối 716 tam giác, 36.176 byte; đáy Y=0, +Z phía trước. SHA-256 `983a1ca12e12a6452397e8ea9185b1e061af831ec7b46faf60e80e843fc49c3a`.
- Dev: hai ảnh trực tiếp từ GLB ở 1280×720 và 844×390, nền studio, không phải quầy đã gắn.
- QC: Godot 4.7.2 nhập và tạo instance, lưới kín 360 đỉnh/1.074 cạnh/716 mặt sau gộp. 48 tia trên các dải ngói cao .13 và 42 tia ở rãnh cao .118, đều chỉ gặp đáy và mặt trên. Đối chứng phẳng/hở/lệch và bản nháp vượt ngân sách bị loại.
- Tool: Game Studio Agents `game-production-scrum`, `evidence-collector`, `code-reviewer`. Graphify 0.9.105 AST mới `scripts/graphify-build.sh --force`, query `P2 HTX roof clay pitched slab _htx_stall AR-60 LT-02`, 3.423 nút/9.475 cạnh; mở GDScript đúng đoạn. Không dùng Sprite Forge/Pixelfx cho mesh.

## Tái tạo
Từ `prototypes/vac-low-poly/art`, dùng Blender 4.3.2:
```sh
blender -b --python-exit-code 1 --python build_htx_clay_roof.py -- /tmp/htx_clay_roof.glb
cmp htx_clay_roof.glb /tmp/htx_clay_roof.glb
blender -b -t 6 --python-exit-code 1 --python preview_htx_clay_roof.py -- htx_clay_roof.glb /tmp/htx-roof-preview
python3 check_htx_clay_roof.py htx_clay_roof.glb --godot godot --logs-dir /tmp/htx-roof-qa
```

Không gắn quầy, không kiểm WebGL2 hay thiết bị thật; không push, merge, deploy.
