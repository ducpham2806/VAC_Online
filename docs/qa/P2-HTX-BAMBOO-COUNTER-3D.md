# VAC P2 · Mặt quầy tre HTX 3D

**LT-02 / AR-60, 03/12/2026.** Mẫu rời, chưa gắn. Main đối chiếu `4fe51b8e5335291d2697fd5344b09a0ff77eeb79`.

## Phạm vi
- Director: mặt tre tông mật ong, chỉ thay hình của tấm ngang khi được duyệt; không kèm cột, mái, biển hay hàng trưng. Không đổi vùng bấm, giao phiếu, đơn hàng, giá/thưởng, P1 hay DB.
- Design: [`farm.gd`](../../prototypes/vac-low-poly/farm.gd#L217-L233) tấm ngang 1.25 × .14 × .41 m. HTX gốc `(5.14,.14,−.03)`; đáy tấm cũ tại `(5.14,.67,.26)` theo tọa độ bản đồ (.53 so với HTX), mặt trên Y=.81. Vùng bấm HTX sẵn có bao cả tấm và không phụ thuộc mesh.
- Mặt cũ chỉ dư .020 m ở hai mép ngoài cạnh cột trước. Đối chiếu vát mép với cột nếu tích hợp; cột sau vốn không chạm tấm. Chưa thử trong cảnh quầy.
- Art: một khối kín, ba dải tre nối liên tục, rãnh nông .0016/.0012 m. Blender 4.3.2 xuất lại trùng byte, 15.300 byte, 266 tam giác, bảy vật liệu mờ. Đáy Y=0, +Z phía trước. SHA-256 `59669c6cbfecacb8602241ea3e3c86cdcd496c673d3c9d280c541ae8508a886e`.
- Dev: ảnh thật từ GLB ở 1280×720 và 844×390, thấy mặt trên/mặt trước. Không phải cảnh quầy đang chơi.
- QC: Godot 4.7.2 nhập và tạo instance; lưới kín 135 đỉnh, 399 cạnh, 266 tam giác sau gộp vị trí. 18 tia trên vùng hai cột trước đều gặp đáy và mặt trên dự kiến; là phép kiểm hình học rời, không thay cho thử quầy đã gắn.
- Tool: Game Studio Agents `game-production-scrum`, `evidence-collector`, `code-reviewer`; Graphify 0.9.105 AST mới `scripts/graphify-build.sh --force`, query `P2 HTX stall display counter crate matte _htx_stall AR-60 LT-02`, 3.389 nút/9.386 cạnh. Đối chiếu đoạn nguồn GDScript. Không dùng Sprite Forge/Pixelfx cho mesh.

## Tái tạo
Từ `prototypes/vac-low-poly/art`:
```sh
blender -b --python-exit-code 1 --python build_htx_bamboo_counter.py -- /tmp/htx_bamboo_counter.glb
cmp htx_bamboo_counter.glb /tmp/htx_bamboo_counter.glb
blender -b -t 6 --python-exit-code 1 --python preview_htx_bamboo_counter.py -- htx_bamboo_counter.glb /tmp/htx-counter-preview
python3 check_htx_bamboo_counter.py htx_bamboo_counter.glb --godot godot --logs-dir /tmp/htx-counter-qa
```

Không gắn quầy, không kiểm WebGL2 hay thiết bị thật; không push, merge, deploy.
