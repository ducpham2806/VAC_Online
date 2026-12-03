# P2 · Dưa Leo trưởng thành trên giàn tre 3D

Một mẫu rời Dưa Chuột (Dưa Leo) theo [AR-01, AR-60](../05_ART_AUDIO.md#ar-60--chuyển-hệ-đồ-họa-low-poly-theo-từng-lớp). Quả xanh sọc và giàn tre thấp là tạo hình, không đại diện sản lượng, vật liệu cần mua hay quy tắc trồng. Không kèm nền đất, collider hoặc hành vi.

## O-W-R

| Vai trò | Bàn giao |
|---|---|
| Director | Một mẫu CROP_08 để duyệt; giữ luật, kinh tế, cảnh và DB. |
| Design/Economy | So catalog, mẫu 2D và lát cắt; phân biệt giàn tre tạo hình với yêu cầu gameplay. |
| Art | [Nguồn Blender](../../prototypes/vac-low-poly/art/build_cucumber.py) và [GLB tĩnh](../../prototypes/vac-low-poly/art/cucumber.glb). |
| Dev | [Dựng ảnh từ GLB](../../prototypes/vac-low-poly/art/preview_cucumber.py) ở 1280×720 và 844×390. |
| QC | [Checker](../../prototypes/vac-low-poly/art/check_cucumber.py) kiểm dữ liệu hình học, đối chứng và nhập Godot. |
| Reviewer | Rà bản chốt độc lập; không coi ảnh studio là ảnh trong game. |

Graphify AST 0.9.105: `bash scripts/graphify-build.sh --force`, `graphify query 'CROP_08 cucumber trellis low-poly GLB Godot farm' --budget 1600`: 4.487 nút, 12.312 cạnh, không lập chỉ mục GLB/PNG. Game Studio Agents: `create-game-assets` (nguồn/dáng), `game-qa-playtest` (đối chứng), `evidence-collector` (ảnh và giới hạn). Sprite Forge/Pixelfx không dùng cho mesh; OhMyGame chỉ dùng Canvas tĩnh ngoại tuyến.

## Ranh giới tích hợp

[CROP_08](../../data/catalog.csv#L9) ngoài [lát cắt năm cây P1/P2](../../src/data/sliceContent.ts#L8-L11). [Prompt Wave 1](../../art/prompts/wave1_species.md#L47) có tạo hình giàn tre nhỏ và quả xanh sọc; [sprite chín 2D](../../art/source/wave1/CROP_08/3.png) không thay. Vườn 3D của bản thử chỉ hiển thị Lúa; chưa có vị trí gắn Dưa Leo được duyệt. Không chỉnh kinh tế; lệch CSV/TS/SQL đã biết nằm ngoài lượt này. Sau khi duyệt mới đối chiếu vị trí, độ che, vùng chọn, WebGL2 và máy thật.

## Mốc kiểm

- GLB 198.304 byte, 2.658 tam giác, 12 vật liệu mờ; 0,937 × 1,084 × 0,389 m theo X/Y/Z, gốc Y=0. Một mesh, không texture, animation, rig hay collider.
- Giàn có ba cọc, ba thanh ngang; checker đo 9 chỗ chạm cọc–thanh. Hai dây, bảy lá và hai quả kín; mỗi quả nối với một cuống riêng. Sọc chạy dọc thân quả, không phải texture. Số quả là chi tiết hình ảnh, không phải sản lượng.
- SHA-256 GLB: `9fc079f631cd505d205bf1f2c2d66902fb6075dcbc9dc578003721369985096a`.

- Blender 4.3.2 tái xuất trùng byte; Godot 4.7.2 nhập lạnh và dựng đúng một mesh với 12 vật liệu. Checker loại quả đứt cuống nhưng vẫn kín, vật liệu sọc thiếu tương phản, vòng sọc ngang, URI ngoài, pivot lệch, vật liệu trong và vật liệu đất ngoài phạm vi.
- Hai góc 1280×720 và 844×390 cho thấy hai quả tách nhau, sọc dọc, dây leo và cọc chạm nền, không cắt mép. Đây là ảnh studio; chưa xác nhận độ rõ trong cảnh.
- SHA-256 ảnh studio (rộng / gọn): `41f41d2f6438ec96ba2cce5aa73ea14b2f6c38977234b0fd744d16716e9c0b5f` / `d4e90b3460277b96b7655d8f974bfddbd0acfd1f84dce0de9a993a7e32c8ae5f`.

Tái lập tại gốc repo, dùng Blender 4.3.2 và Godot 4.7.2:

```sh
art=prototypes/vac-low-poly/art
out=$(mktemp -d)
blender -b --python-exit-code 1 --python "$art/build_cucumber.py" -- "$out/cucumber.glb"
cmp "$art/cucumber.glb" "$out/cucumber.glb"
blender -b -t 6 --python-exit-code 1 --python "$art/preview_cucumber.py" -- "$art/cucumber.glb" "$out"
python3 "$art/check_cucumber.py" "$art/cucumber.glb" --godot godot
```
