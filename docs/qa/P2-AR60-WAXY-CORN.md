# Phiếu AR-60 · Mẫu Ngô Nếp trưởng thành · 03/12/2026

## Phạm vi
Mẫu low-poly rời theo AR-01/AR-60 và QD-98, minh họa thân Ngô Nếp trưởng thành cho mục [CROP_03](../../data/catalog.csv). Không làm cả bộ sinh trưởng, không thay sheet P1, luật chín, số thu hoạch, ID, ô bấm, DB hoặc cảnh Godot.

| Nhóm | Bàn giao |
|---|---|
| Director | Thêm một mẫu Art xem riêng; core, kinh tế, module cũ và DB giữ nguyên. |
| Design/Economy | Đọc catalog, prompt bản P1, stage trưởng thành và màn Vườn P2. Phiếu có đối chiếu lệch giá riêng; không điều chỉnh kinh tế. |
| Art | [Nguồn Blender](../../prototypes/vac-low-poly/art/build_waxy_corn.py) và [GLB](../../prototypes/vac-low-poly/art/waxy_corn.glb): thân dài, lá cong, bắp ngà có bẹ xanh, chất liệu lì. |
| Dev | [Renderer studio](../../prototypes/vac-low-poly/art/preview_waxy_corn.py) cho 1280×720 và 844×390. Không sửa camera game. |
| QC | [Lệnh kiểm](../../prototypes/vac-low-poly/art/check_waxy_corn.py) cho hình học và nhập lạnh Godot 4.7.2. |
| Reviewer | Kiểm diff cuối, ảnh rời và kết quả độc lập trước khi bàn giao. |

## Ranh giới so với gameplay
[P1](../../art/prompts/p1_species.md) mô tả hai bắp trên khung chín của bộ sprite. Số bắp nhìn thấy trên mẫu 3D không quyết định số lượng nhận; ứng dụng dùng engine và catalog. [Bằng chứng Xuân → Hạ](P2-SEASON-PLANT-DISPATCH.md) xác minh gieo/thu và kết quả từ bộ xử lý, không chứng minh Ngô Nếp đã hiển thị trong cảnh. Hai ô Garden P2 đang dành để xem Lúa, chưa có neo 3D cho Ngô.

## Lệch dữ liệu cần đối chiếu riêng
CROP_03 trong [CSV](../../data/catalog.csv) có giá cơ bản/trần chợ 4/8 vàng; [GAME_CATALOG](../../src/data/masterData.ts) và [SQL seed](../../supabase/seed/master_catalog_seed.sql) cùng ghi 8/16 vàng. KY-20 quy định GAME_CATALOG là nguồn hiện tại; xử lý riêng theo [ADR-003](../adr/ADR-003-mot-nguon-du-lieu.md). Lượt art không sửa giá hay kiểm giao dịch thật.

## Mẫu chốt
- GLB SHA-256 `ca3a6386782ca6264a3db750807b366363b70b06eae52748f326c51701ead7d4`; 1.870 tam giác, 148.244 byte, vật liệu mờ.
- Khung bao xấp xỉ 0,792 × 1,643 × 0,708 m (X/Y/Z), chân Y=0. Sáu lá và hai bắp ngà so le có bẹ xanh; năm nhánh cờ ngô.
- QC kiểm mesh và giao nhau tại thân bằng hình học thật, ánh nhìn +Z còn thấy cả hai bắp; Blender tái tạo byte và Godot nhập lạnh. Hai ảnh là render studio, không phải screenshot game.
- Kiểm repo: typecheck, 546/546 test, build và check tài liệu đạt; cảnh báo kích thước chunk Vite là cảnh báo cũ.

## Tái tạo và kiểm
Dùng Blender 4.3.2 và Godot 4.7.2, từ gốc repo trên bản tách riêng.

```bash
art=prototypes/vac-low-poly/art
blender -b --python-exit-code 1 --python "$art/build_waxy_corn.py" -- /tmp/vac-waxy-corn.glb
cmp /tmp/vac-waxy-corn.glb "$art/waxy_corn.glb"
python3 "$art/check_waxy_corn.py" "$art/waxy_corn.glb" --godot /path/to/godot
blender -b -t 6 --python-exit-code 1 --python "$art/preview_waxy_corn.py" -- "$art/waxy_corn.glb" /tmp/vac-waxy-corn-preview
```

Dùng Game Studio Agents `game-production-scrum`, `evidence-collector`, `code-reviewer`. Graphify 0.9.105 dựng AST mới và truy vấn CROP_03/corn/ripe, kiểm lại nguồn trước khi kết luận. Sprite Forge/Pixelfx không dùng cho mesh; gói OhMyGame là Canvas tĩnh ngoại tuyến, chưa mở trong app.

**Giới hạn:** chưa đặt vào ô trồng, chưa thử trong cảnh chơi, WebGL2/PWA hay iPhone/Android. Nếu được duyệt tích hợp, xác minh ID/giai đoạn, vị trí, vùng chạm và che khuất trên hai cỡ, giữ nguyên bản người dùng đang chỉnh.
