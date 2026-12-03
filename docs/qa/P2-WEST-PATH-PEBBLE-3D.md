# VAC P2 · Đá ven lối Tây 3D

**LT-02 / AR-60, 03/12/2026.** Mẫu rời chờ duyệt, chưa gắn. Main đối chiếu `4fe51b8e5335291d2697fd5344b09a0ff77eeb79`.

## Phạm vi
- Director: một mẫu đá dẹt tông đất xám mờ cho năm điểm cảnh trí. Không tái dùng đá viền Ao. Không thay gameplay, kinh tế, HUD, P1 hay DB. Không thêm bậc đi, va chạm, vùng bấm, điểm dọn đá hoặc vật liệu.
- Design: [`farm.gd`](../../prototypes/vac-low-poly/farm.gd#L191-L194) giữ năm điểm X=−5.48+i×.60, cặp Z=−.34/−.06, yaw=i×.76. Đá cũ rộng .27, cao .11, sâu .22; tâm Y=.160, đáy danh nghĩa .105, đỉnh .215.
- Nếu gắn bản đáy Y=0 tại Y=.160 sẽ nâng đỉnh khoảng .055 so với đá cũ. Để giữ bao theo chiều cao cũ, mốc đáy thử .105; kiểm độ lộ ở cỏ .140 và lối đất .164 trước khi gắn. Mặt .180 chỉ là giả định của mẫu lối mới nếu được duyệt đặt, không phải mặt hiện hành. Chưa kiểm che khuất thực tế.
- Art: Blender 4.3.2 xuất lại trùng byte. GLB 12.324 byte, 118 tam giác, bốn màu đục mờ, X/Y/Z .27/.11/.22, gốc giữa đáy Y=0. SHA-256 `ae6cd138bb7128e2e484f2c8788993e85841324381cf1ad2732dd3f7c87b9654`.
- Dev: hai ảnh thật 1280×720/844×390 từ GLB ở góc thấp để thấy độ dẹt. Không phải ảnh bản đồ đang chơi.
- QC: Godot 4.7.2 nhập và tạo instance mẫu. Gộp vị trí cho lưới 61 đỉnh, 177 cạnh, 118 tam giác, một khối kín. Mẫu tốt đối chứng đạt; bảy mẫu sai bị loại: lưới hở, mặt ngược, tam giác suy biến, khối rời, URI ngoài, đáy nhấc và lệch tâm.
- Tool: Game Studio Agents `game-production-scrum`, `evidence-collector`, `code-reviewer`; Graphify 0.9.105 AST mới `scripts/graphify-build.sh --force`, query `P2 farm west decorative stones along path STONE detail AR-60 LT-02`, 3.287 nút / 9.094 cạnh; đối chiếu từ đoạn GDScript nguồn. Không dùng Sprite Forge/Pixelfx cho mesh.

## Tái tạo
Từ `prototypes/vac-low-poly/art`:
```sh
blender -b --python-exit-code 1 --python build_west_path_pebble.py -- /tmp/west_path_pebble.glb
cmp west_path_pebble.glb /tmp/west_path_pebble.glb
blender -b -t 6 --python-exit-code 1 --python preview_west_path_pebble.py -- west_path_pebble.glb /tmp/west-pebble-previews
python3 check_west_path_pebble.py west_path_pebble.glb --godot godot --logs-dir /tmp/west-pebble-qa
```

Không gắn bản đồ, không kiểm WebGL2 hay máy thật; không push, merge, deploy.
