# LT-02 · P2 · Mẫu Cuốc 3D

**Chờ PO duyệt dáng.** Đây là đạo cụ số cách điệu cho khu Vườn (GP-02/AR-60), không phải vật phẩm Kho, trang bị, điểm bấm hay mẫu chế tạo. Không sửa bản cũ, trạng thái, luật, giá hoặc DB.

## O-W-R

- **Director:** một mẫu rời và hai ảnh duyệt theo AR-60; nền main `4fe51b8`, tiếp nối checkpoint MoonCat Liềm gặt nhưng bản vá này không phụ thuộc Liềm. Phiên VAC riêng vẫn tạm dừng.
- **Design/Economy:** GP-02 gợi ý dùng Cuốc cho đất hoang; GP-14 và KT-15 chỉ mở vùng kế tiếp qua xác nhận. Bản cũ chọn HOE theo ngữ cảnh nhưng luồng RECLAIM riêng. P2 hiện xác nhận qua Bảng Việc, không phải chạm đất bằng Cuốc trên map. Chênh lệch trình bày này đã ghi, không đổi luật, trang bị hay chi phí.
- **Art:** một mesh tĩnh `GardenHoe`, cán gỗ tông ấm (424 tam giác, sáu vật liệu, 27.156 byte) và đầu bản rộng bo góc màu mờ. Gốc đáy Y=0; không rig, texture, collider hoặc hoạt ảnh.
- **Dev:** dùng Blender 4.3.2 đọc chính GLB và render 1280×720, 844×390, không dùng hình thay thế hoặc trình diễn game.
- **QC:** Godot 4.7.2 nhập và instantiate riêng, kiểm hình học, vật liệu; ba ca sai tên, URI ngoài và nhấc đáy đều bị loại; không coi là thử gameplay hoặc thiết bị.
- **Reviewer:** GO cho mẫu rời: tái xuất Blender khớp từng byte, nhập native bản dựng độc lập và mở cả hai ảnh thật; không cắt khung.

## Chạy lại

```bash
cd prototypes/vac-low-poly
blender -b --python-exit-code 1 --python art/build_garden_hoe.py -- /tmp/vac-cuoc.glb
cmp art/tools/garden_hoe.glb /tmp/vac-cuoc.glb
blender -b -t 6 --python-exit-code 1 --python art/render_garden_hoe.py -- art/tools/garden_hoe.glb /tmp/vac-cuoc-preview
python3 qa/check_garden_hoe_glb.py art/tools/garden_hoe.glb --godot /path/to/godot-4.7.2
```

Game Studio Agents: `game-production-scrum` cho cổng phạm vi, `evidence-collector` cho ảnh thật và kiểm nhập, `code-reviewer` cho rà độc lập. Graphify 0.9.105 AST+SQL cục bộ trên baseline MoonCat: `bash scripts/graphify-build.sh --force`, `graphify query "GP-02 hoa hoang cuốc RECLAIM Estate visual farm tool AR-60"`; 3.000 nút/8.348 cạnh. Không dùng Sprite Forge/Pixelfx cho mesh. Typecheck, 527/527 test (115 tệp), build và check:docs.

**Chưa kiểm:** vị trí trong map, tay/điểm neo, hình trong gameplay, WebGL2, iPhone/Android. Không push, merge hoặc deploy. Nếu sau này duyệt đặt hoặc cầm, chọn một vai trò riêng và kiểm phối cảnh, điểm neo, vùng bấm và yêu cầu xác nhận trước khi ảnh hưởng người chơi.
