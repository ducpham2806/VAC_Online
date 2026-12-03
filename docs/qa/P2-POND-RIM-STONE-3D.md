# VAC P2 · Đá viền Ao 3D

**LT-02 / AR-60, 02/12/2026.** Mẫu rời chờ duyệt hình, chưa gắn. Mốc main đối chiếu `4fe51b8e5335291d2697fd5344b09a0ff77eeb79`.

## Thiết kế và ranh giới
- Director: lớp cảnh quan Ao tĩnh theo AR-01 và AR-60, tông xám nâu ấm. Không đổi core, giá/thưởng, HUD, module cũ/P1 hoặc DB. Không tạo đối tượng ROCK để dọn hay vật phẩm đá.
- Design: vòng 16 khối trong [`farm.gd`](../../prototypes/vac-low-poly/farm.gd#L276-L286) quanh tâm (2.65, .15, 2.30). `θ=(i+.35)τ/16`, tâm mỗi đá `(2.65+2.02cosθ,.26,2.30+1.47sinθ)`, scale `.86/.95/1.04/1.13`, Euler `(.16,θ,.20)`. Mặt bờ .235, hai mặt nước .255/.2595. Màu đối chiếu: đá #938574, bờ #bc9a66, nước #50897e/#37796e.
- Đá 8–10 gần sàn gỗ, đá 14 gần cụm sen số 3 (chỉ bao hình); không suy ra va chạm. GLB có gốc đáy, khối cũ có gốc giữa. Trước khi tích hợp cần đo chuyển đổi Y theo scale và phép xoay từng viên, giữ vùng bấm, kiểm lại bờ/nước/sàn/sen ở hai cỡ thật. Các chỉ số đá dùng i bắt đầu từ 0.

## Tái tạo và kiểm tra
Từ `prototypes/vac-low-poly/art`, dùng Blender 4.3.2:
```sh
blender -b --python-exit-code 1 --python build_pond_rim_stone.py -- /tmp/pond_rim_stone.glb
cmp pond_rim_stone.glb /tmp/pond_rim_stone.glb
blender -b -t 6 --python-exit-code 1 --python preview_pond_rim_stone.py -- pond_rim_stone.glb /tmp/pond-rim-previews
python3 check_pond_rim_stone.py pond_rim_stone.glb --godot godot --logs-dir /tmp/pond-rim-qa
```
- Art: một mesh tĩnh, bốn tông mờ, 166 tam giác, 15.976 byte, khoảng .44 × .35 × .44 m, Y đáy = 0. Không ảnh nhúng/tham chiếu ngoài, va chạm hay clip. SHA-256 `2c0ed455f3399c87b9805234ecefb3c13c43b80c77e923e4f4d6ae6fd0afbc04`.
- Dev: render trực tiếp GLB thật ở 1280×720 và 844×390; so khung chiếu và ảnh thực. Mặt nền là mẫu, không phải cảnh Ao đang chơi.
- QC: Godot 4.7.2 nhập và tạo một instance tĩnh thành công. Lưới kín liên thông thống nhất hướng mặt sau gộp tọa độ: 85 đỉnh, 249 cạnh, 166 mặt. Loại đối chứng hở, ngược mặt, tam giác suy biến, rời khối, URI ngoài và lệch gốc đáy. Khối kín hợp lệ đối chứng qua.
- Tool: Game Studio Agents ghim (`game-production-scrum`, `evidence-collector`, `code-reviewer`). Graphify 0.9.105, `bash scripts/graphify-build.sh --force` và `graphify query "P2 pond decorative stone _pond facets AR-60 LT-02"`, 3.180 nút / 8.807 cạnh. Có cụm tài liệu Ao, không dùng chỉ mục để khẳng định hàm GDScript. Sprite Forge/Pixelfx không dùng cho mesh này.

Không chạy thiết bị thật/WebGL2; không gắn bản đồ, push, merge hoặc deploy.
