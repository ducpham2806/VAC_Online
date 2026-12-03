# VAC P2 · Cây tán bờ trại 3D

**LT-02 / AR-60, 02/12/2026.** Mẫu rời chờ duyệt, chưa gắn. Main đối chiếu `4fe51b8e5335291d2697fd5344b09a0ff77eeb79`.

## Phạm vi và đối chiếu
- Director: cây cảnh tán xanh, thân gỗ mờ theo AR-01. Không đổi gameplay, giá/thưởng, HUD, module cũ/P1 hoặc DB. Không phải cây thu hoạch, điểm lấy gỗ hoặc đối tượng TREE/CLEAR.
- Design: bốn vị trí và scale trong [`farm.gd`](../../prototypes/vac-low-poly/farm.gd#L180-L183). Khối cũ có một thân và bảy cụm tán; bao hình đơn vị bảo thủ X[−1.1725,1.0800], Y[−.0100,2.5750], Z[−1.0696,1.0665]. Cây Tây lớn nhất có thể vượt mép nền theo bao hình; kiểm vùng Bếp, Chuồng, tiếp đất và tầm nhìn ở hai cỡ trước khi gắn. Với mẫu mới và giữ nguyên X/Z + scale, X cực Tây theo bao hình khoảng −6.60 so với mép −6.40; phía Đông khoảng 6.33 so với mép 6.40. Chưa đo che khuất trong cảnh.
- Art: Blender 4.3.2 xuất trùng byte; một mesh tĩnh với 7 vật liệu mờ, 958 tam giác, 69.868 byte. Kích thước X/Y/Z 2.244 × 2.574 × 2.050 m, đáy Y=0; SHA-256 `3b34e501d5125e57fd2df6c9dff058aa936399f6392213f19999b93deaf597ee`. Không có quả, collision, ảnh nhúng hay clip.
- Dev: render GLB thật ở 1280×720 và 844×390 trong nền studio, không dùng ảnh thay cho kiểm cảnh.
- QC: Godot 4.7.2 nhập và tạo một instance tĩnh. 8 khối gỗ + 7 khối lá kín; kiểm giao cạnh–mặt lập mạng nối tất cả với thân, gồm 18 tiếp xúc gỗ–lá trực tiếp. Khối ghép kín đối chứng đạt; 5 ca sai bị loại: tán tách, mặt hở, URI ngoài, đáy nhấc và quá cao.
- Công cụ: playbook `game-production-scrum`, `evidence-collector`, `code-reviewer`. Graphify 0.9.105 AST mới dùng `scripts/graphify-build.sh --force`, query `P2 farm decorative trees _tree outline AR-60 LT-02`, 3.209 nút/8.887 cạnh; đọc nguồn GDScript có phạm vi để xác nhận. Không dùng Sprite Forge/Pixelfx cho mesh.

## Tái tạo
Từ `prototypes/vac-low-poly/art`:
```sh
blender -b --python-exit-code 1 --python build_farm_boundary_tree.py -- /tmp/farm_boundary_tree.glb
cmp farm_boundary_tree.glb /tmp/farm_boundary_tree.glb
blender -b -t 6 --python-exit-code 1 --python preview_farm_boundary_tree.py -- farm_boundary_tree.glb /tmp/farm-tree-previews
python3 check_farm_boundary_tree.py farm_boundary_tree.glb --godot godot --logs-dir /tmp/farm-tree-qa
```

Chưa gắn bản đồ, chưa kiểm WebGL2 hay thiết bị thật. Không push, merge, deploy.
