# VAC P2 · Lối đất chữ thập 3D

**LT-02 / AR-60, 03/12/2026.** Mẫu rời chờ duyệt, chưa gắn. Main đối chiếu `4fe51b8e5335291d2697fd5344b09a0ff77eeb79`.

## Phạm vi và cao độ
- Director: gộp hình hai lối đất hiện có thành một mẫu 3D mờ, không đổi gameplay, đi lại, vùng bấm, kinh tế, HUD, P1 hoặc DB.
- Design: [`farm.gd`](../../prototypes/vac-low-poly/farm.gd#L168-L170) hai nhánh có dấu chân X[−5.325,5.325], Z[−1.47,−.17] và X[−.825,.825], Z[−4.75,4.95]. Diện tích hợp 27.705 m² theo đơn vị cảnh. Gốc X/Z giữ 0, không kéo vào tâm hộp bao có Z=.10.
- Cỏ Y=.140; hai mặt đường cũ Y=.155/.164. Nếu gắn mẫu đáy Y=0 trực tiếp lên cỏ, mặt mới sẽ cao hơn cả hai mặt cũ. Trước khi gắn cần duyệt cao độ, thử tiếp giáp cỏ, đá trang trí phía Tây, chân hàng rào, nhân vật, chum và bậc Bếp/HTX trong cảnh. Không suy ra va chạm hay che khuất từ các số danh nghĩa.
- Art: một GLB tĩnh mờ, 300 tam giác, 19.512 byte, bốn màu đất. Đáy Y=0; cao tối đa .04002. Viền vát .024 vào phía trong; không có texture, hiệu ứng, va chạm hay clip. Blender 4.3.2 xuất lại trùng byte; SHA-256 `7e455cb0e61756c171058ef0f5516d5bb81a24172568b3df8b9cd4cced33ab70`.
- Dev: hai ảnh thật 1280×720/844×390 từ GLB trong studio; không phải bản đồ đang chơi.
- QC: lưới kín, một khối; 24 tia trong các nhánh, 9 tại giao điểm và 16 ngoài vùng. Các tia giao điểm không gặp mặt lặp, các góc lõm không bị lấp. Godot 4.7.2 nạp và tạo instance tĩnh; mẫu tốt đối chứng đạt, bốn đối chứng bị loại (vùng lõm bị lấp, lớp chồng tạo bốn mặt dọc tia, cao độ bị nhấc, URI ngoài).
- Tool: Game Studio Agents `game-production-scrum`, `evidence-collector`, `code-reviewer`. Graphify 0.9.105 AST mới `scripts/graphify-build.sh --force` và query `P2 farm paths dirt grass boundaries AR-60 LT-02 farm.gd`, 3.249 nút / 8.996 cạnh; xác nhận phần GDScript từ đúng đoạn nguồn. Sprite Forge/Pixelfx không dùng cho mesh.

## Tái tạo
Từ `prototypes/vac-low-poly/art`:
```sh
blender -b --python-exit-code 1 --python build_farm_dirt_cross.py -- /tmp/farm_dirt_cross.glb
cmp farm_dirt_cross.glb /tmp/farm_dirt_cross.glb
blender -b -t 6 --python-exit-code 1 --python preview_farm_dirt_cross.py -- farm_dirt_cross.glb /tmp/farm-path-previews
python3 check_farm_dirt_cross.py farm_dirt_cross.glb --godot godot --logs-dir /tmp/farm-path-qa
```

Không gắn bản đồ, không kiểm WebGL2 hay thiết bị thật; không push, merge, deploy.
