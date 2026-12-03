# Phiếu AR-60 · Mẫu Cải Xanh trưởng thành · 03/12/2026

## Phạm vi
Mẫu low-poly rời theo AR-01/AR-60 và QD-98. Đây là **một cách thể hiện Cải Xanh trưởng thành** trong mục CROP_05 “Cải Ngọt & Cải Xanh” ([catalog](../../data/catalog.csv)), không phải hình riêng cho Cải Ngọt hay bộ giai đoạn sinh trưởng. Không sửa ID, nguồn hạt, sản lượng, giai đoạn, vùng bấm, màn chơi hoặc các cảnh chỉnh được trong Godot.

| Nhóm | Bàn giao |
|---|---|
| Director | Một GLB rời; không tác động core, kinh tế, P1 hay DB. Chỉ thêm mẫu xem Art. |
| Design/Economy | Đối chiếu CROP_05, mẫu pixel hiện hành và đường hiển thị P2; không diễn giải hình mẫu thành thay đổi luật hay giá. |
| Art | [Nguồn Blender](../../prototypes/vac-low-poly/art/build_mustard_greens.py) và [GLB](../../prototypes/vac-low-poly/art/mustard_greens.glb), lá xanh dạng hoa thị, cuống/gân nhạt, vật liệu lì. |
| Dev | [Renderer studio](../../prototypes/vac-low-poly/art/preview_mustard_greens.py) cho 1280×720 và 844×390; không sửa camera hoặc renderer của game. |
| QC | [Lệnh kiểm riêng](../../prototypes/vac-low-poly/art/check_mustard_greens.py) và chạy nhập lạnh Godot 4.7.2 trên dự án tạm. |
| Reviewer | Kiểm cây chốt, ảnh studio và phạm vi độc lập trước khi bàn giao. |

## Ranh giới hiển thị
Bảng Việc P2 có thể trồng CROP_05 trên LAND thường, nhưng hai ô xem trong Garden lọc CROP_01 và renderer GardenArt hiện chỉ nạp các giai đoạn lúa. Không gán kích thước luống lúa hoặc vị trí cây lúa cho Cải Xanh. Giai đoạn chín vẫn do engine quyết, không dựa vào số lá trên mẫu.

## Lệch dữ liệu cần đối chiếu riêng
Ở cùng ID CROP_05, [CSV](../../data/catalog.csv) có giá bán cơ bản/trần chợ 6/12 vàng, còn [GAME_CATALOG](../../src/data/masterData.ts) và [SQL seed](../../supabase/seed/master_catalog_seed.sql) cùng là 12/24 vàng. KY-20 chỉ định GAME_CATALOG là nguồn chuẩn hiện tại và [ADR-003](../adr/ADR-003-mot-nguon-du-lieu.md) là nơi xử lý lệch nguồn. Lấy CSV làm đầu vào thay thế ngay có thể đổi giá; lượt này không sửa dữ liệu, không chạy giao dịch thật.

## Mẫu chốt
- GLB SHA-256 `cb4091af05a4cfeb29bb614f4067437cff3ee5a89aee60dea4e970b2c7b06ca2`; 1.536 tam giác, 121.300 byte.
- Khung bao xấp xỉ 0,563 × 0,419 × 0,516 m (X/Y/Z); pivot sát đất. Tám lá, cuống và gân nối liền bằng hình học, không phải texture.
- QC: tám vỏ lá/cuống kín, tiếp xúc thật ở cụm gốc, một mesh và bảy vật liệu mờ. Blender tái tạo đúng byte; Godot 4.7.2 nhập lạnh và khởi tạo được mesh.
- Kiểm repo: typecheck, 546/546 test và build đạt. Cảnh báo kích thước chunk Vite đã có từ trước.

## Tái tạo và kiểm
Dùng Blender 4.3.2, Godot 4.7.2. Thao tác từ gốc repo trên bản tách riêng hay checkout sạch.

```bash
art=prototypes/vac-low-poly/art
blender -b --python-exit-code 1 --python "$art/build_mustard_greens.py" -- /tmp/vac-mustard-greens.glb
cmp /tmp/vac-mustard-greens.glb "$art/mustard_greens.glb"
python3 "$art/check_mustard_greens.py" "$art/mustard_greens.glb" --godot /path/to/godot
blender -b -t 6 --python-exit-code 1 --python "$art/preview_mustard_greens.py" -- "$art/mustard_greens.glb" /tmp/vac-mustard-preview
```

Dùng Game Studio Agents `game-production-scrum`, `evidence-collector`, `code-reviewer`. Graphify 0.9.105 dựng AST mới (4.280 node, 11.597 cạnh); truy vấn CROP_05/crop visual rồi kiểm lại catalog và mã hiển thị. Sprite Forge/Pixelfx không dùng cho hình học 3D. OhMyGame Canvas là gói duyệt tĩnh ngoại tuyến, chưa mở trong app.

**Giới hạn:** chưa đặt mẫu trên ô, không thử gameplay, WebGL2/PWA hay iPhone/Android. Nếu tích hợp sau, xác minh mapping đúng ID/giai đoạn và ô hiện có, thử nhìn ở hai cỡ; giữ bản người dùng đang chỉnh.
