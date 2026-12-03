# P2 · Ống quần Điền chủ 3D · AR-60

Một mẫu tĩnh dùng cho cả hai chân theo AR-01/AR-60 và LT-02. Nền GitHub `55daae8`. Không thêm giày, không gắn cảnh, không đổi vùng bấm, core, kinh tế, P1/Phaser hay DB.

- **Art:** 0,17 × 0,42 × 0,19 m, Y=0, nếp trước +Z, 396 tam giác/34.084 byte, mờ, không giày hay rig. SHA-256 `6161fe9efd29f050416305c7b897292f37c28f7ea79ace5b3fc96b5a2c3acfc1`.
- **Design/Economy:** `farm.gd` giữ hai khối cũ. Nếu có lượt ráp riêng, hai gốc đáy là `(-.37,.16,1.22)` và `(-.13,.16,1.22)` không xoay; biên danh nghĩa cách 0,07 m, đáy cao hơn đường 0,005 m. Gấu áo GLB hiện có rộng 0,444 m, sâu 0,288 m; ở Y=.42 hai tiết diện chân cũ nằm trong gấu ít nhất 0,0169 m, nhưng góc bao hộp tương ứng có thể vượt gấu 0,0127 m. Hai GLB thật, đo tiết diện tại đường gấu Y=.42 với gốc dự kiến: chừa tối thiểu 24,83 mm ở mỗi bên. Quét 161 mặt cắt mỗi bên từ Y=.42 đến .58 theo bước 1 mm: dư ít nhất 14,42 mm tại Y=.524, không cắt biên ở các mẫu. Đây là phép đo ngoại tuyến rời rạc, không phải đảm bảo giữa các mẫu hay trong cảnh. Lượt ráp sau cần kiểm tiết diện chân tại Y cục bộ .26–.42 và ảnh thật.
- **Dev:** Ảnh Blender 1280×720 và 844×390 ở hai góc, nếp trước và gấu không bị cắt, render lại trùng RGB. Không phải ảnh game.
- **QC:** Godot 4.7.2 nhập lạnh, mesh kín và một đối tượng; đo đáy, biên và nếp trước. Blender xuất lại trùng byte; tám mẫu lỗi bị từ chối đúng điều kiện. Không cần texture hoặc tài nguyên ngoài.
- **Kiểm chung:** `npm run typecheck`, `npm test` (544/544), `npm run build` (cảnh báo kích thước chunk có sẵn), `npm run check:docs`.
- **Reviewer:** Phạm vi mẫu đứng riêng; không phải kiểm WebGL2, thiết bị thật, hoạt ảnh, hoặc ráp trên nhân vật.

## Tái tạo
Từ `prototypes/vac-low-poly/art`, chạy `blender -b --python-exit-code 1 --python build_farmer_trouser_leg.py -- /tmp/farmer_trouser_leg.glb` rồi so SHA-256. Dùng `preview_farmer_trouser_leg.py` cho ảnh studio và `check_farmer_trouser_leg.py --help` để chạy kiểm GLB/Godot.

Graphify 0.9.105: dựng AST chính xác cây Git bằng `bash scripts/graphify-build.sh --force` (4.138 nút/11.166 cạnh), truy vấn `P2 AR-60 farmer trouser leg low poly geometry front asset`; kiểm `farm.gd` trực tiếp vì kết quả không đủ cho số đo. Game Studio Agents: `game-production-scrum` (phạm vi), `evidence-collector` (ghi bằng chứng), `code-reviewer` (kiểm độc lập). Sprite Forge/Pixelfx không phù hợp với mesh tĩnh; gói OhMyGame Asset Canvas chỉ kiểm định dạng ngoại tuyến, chưa mở bằng app.
