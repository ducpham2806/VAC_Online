# Phiếu AR-60 · Bụi hoa bờ ruộng · 03/12/2026

## Phạm vi
Một mẫu trang trí P2 độc lập, theo AR-01/AR-60 và QD-98. Bụi gồm ba hoa kem, nhụy vàng mật và lá nhỏ màu xanh mờ. Không phải loài trong catalog, không có hành động thu hái, phấn hoa, Phong Thủy hay phản hồi khi khai hoang. Không đặt lên map và không sửa các cảnh chỉnh được trong Godot.

| Nhóm | Bàn giao |
|---|---|
| Director | Một GLB rời. Tác động: core, kinh tế, module P1 và DB không đổi; Art chỉ thêm mẫu AR-60. |
| Design/Economy | Đối chiếu [hoa nền 2D cũ](../../src/game/ambient.ts), khác cỏ WILD, cây trồng, GP-74 và GP-76. Không cần luật hay quyết định mới. Neo trên cỏ chỉ là giả thuyết, chưa đo che khuất trong camera hoặc xác nhận chạm. |
| Art | [Nguồn Blender](../../prototypes/vac-low-poly/art/build_field_flower_tuft.py) và [GLB](../../prototypes/vac-low-poly/art/field_flower_tuft.glb). Geometry gốc, chất liệu lì; không texture, rig, collider, animation hoặc URI ngoài. |
| Dev | [Renderer studio](../../prototypes/vac-low-poly/art/preview_field_flower_tuft.py) dùng mặt sàn và camera trực giao, xuất 1280×720 và 844×390. Không sửa renderer game. |
| QC | [Lệnh kiểm riêng](../../prototypes/vac-low-poly/art/check_field_flower_tuft.py) đọc hình học thật, kiểm tiếp xúc các cụm và nhập lạnh Godot 4.7.2. |
| Reviewer | Đối chiếu lại cây chốt, ảnh studio, mẫu âm và ranh giới asset-only trước bàn giao. |

## Mẫu chốt
- GLB SHA-256 `1be4e7a48d8e8e9f0e1b5762827ed91844b16cdff1c5da9d1497a8554efce7c7`; 1.146 tam giác, 84.612 byte.
- Khung bao xấp xỉ 0,553 × 0,526 × 0,426 m (X/Y/Z); Y=0 ở chân. Ba cụm hoa có sáu cánh mỗi cụm, sáu lá nhỏ.
- QC: 30 vỏ kín; 3/3 nhụy chạm cuống, 18/18 cánh chạm nhụy, 6/6 lá chạm cuống. Năm biến thể âm bị từ chối; Blender tái tạo đúng byte; Godot nhập lạnh và khởi tạo được mesh. Hai ảnh studio tái tạo khớp RGB.
- Công cụ repo: typecheck, 546/546 test và build đạt. Vite vẫn báo cảnh báo kích thước chunk đã có.

## Tái tạo và kiểm
Từ gốc repo, dùng Blender 4.3.2 và Godot 4.7.2. Sau khi tạo lại vào thư mục tạm, so SHA với asset đã commit.

```bash
art=prototypes/vac-low-poly/art
blender -b --python-exit-code 1 --python "$art/build_field_flower_tuft.py" -- /tmp/vac-field-flower.glb
cmp /tmp/vac-field-flower.glb "$art/field_flower_tuft.glb"
python3 "$art/check_field_flower_tuft.py" "$art/field_flower_tuft.glb" --godot /path/to/godot
blender -b -t 6 --python-exit-code 1 --python "$art/preview_field_flower_tuft.py" -- "$art/field_flower_tuft.glb" /tmp/vac-field-flower-preview
```

Dùng Game Studio Agents: `game-production-scrum` để chốt phạm vi, `evidence-collector` cho bằng chứng và `code-reviewer` kiểm độc lập. Graphify 0.9.105 dựng AST mới từ cây nền (4.280 node, 11.597 cạnh); truy vấn cây cảnh chỉ dẫn tới hàm hoa, lớp scenery và mẫu tương tự; kiểm lại mã nguồn trước khi kết luận. Sprite Forge/Pixelfx không dùng cho mesh này. Gói OhMyGame Asset Canvas đi kèm là bản tĩnh ngoại tuyến, không nhập app native.

**Giới hạn:** không chạy gameplay với mẫu mới, không WebGL2/PWA, không iPhone/Android, không DB thật. Nếu PO muốn đặt mẫu vào scene, làm bản bố trí riêng và đo bố cục/che khuất ở hai cỡ trước; không ghi đè cảnh người dùng.
