# P2 · Khoai Lang Mật trưởng thành 3D

Mẫu tán dây bò và lá tim độc lập theo [AR-01, AR-60](../05_ART_AUDIO.md#ar-60--chuyển-hệ-đồ-họa-low-poly-theo-từng-lớp), không kèm đất hoặc củ. Không đổi sản lượng, giá, hitbox, ô trồng, cảnh Godot chỉnh sửa hay dữ liệu.

## O-W-R

| Vai trò | Bàn giao |
|---|---|
| Director | Một mẫu CROP_06 trưởng thành để duyệt. Không mở mùa/vùng hay thêm vào lát cắt P2. |
| Design/Economy | So catalog và lát cắt; giữ nguyên mẫu 2D cũ, không đổi kinh tế, gameplay hay dữ liệu. |
| Art | [Nguồn Blender](../../prototypes/vac-low-poly/art/build_sweet_potato.py) và [GLB](../../prototypes/vac-low-poly/art/sweet_potato.glb); gốc Y=0, hình học khép kín. |
| Dev | [Dựng ảnh từ GLB](../../prototypes/vac-low-poly/art/preview_sweet_potato.py) ở 1280×720 và 844×390. |
| QC | [Checker](../../prototypes/vac-low-poly/art/check_sweet_potato.py), kiểm hình học, xuất lặp và nhập lạnh Godot. |
| Reviewer | Rà độc lập bản đã gom; ảnh studio không thay việc thử trong game. |

Graphify AST 0.9.105: `bash scripts/graphify-build.sh --force`, `graphify query 'CROP_06 sweet potato low-poly GLB crop preview Godot farm'`; 4.487 nút, 12.312 cạnh, không lập chỉ mục GLB/PNG. Game Studio Agents: `create-game-assets` (nguồn tái tạo/phong cách), `game-qa-playtest` (đối chứng), `evidence-collector` (ảnh thật và giới hạn). Sprite Forge/Pixelfx không dùng cho mesh. OhMyGame chỉ dùng Canvas tĩnh ngoại tuyến, không chạy app native.

## Ranh giới tích hợp

[CROP_06 có trong catalog](../../data/catalog.csv#L7) nhưng [ngoài danh sách năm cây của lát cắt P1/P2](../../src/data/sliceContent.ts#L8-L11). [Mẫu Godot Khoai Lang Field 2D](../../prototypes/vac-p2-godot/Godot-Khoai-Lang-Field/Preview.gd) và [sprite củ của Phaser](../../art/source/wave1/CROP_06/3.png) vẫn giữ nguyên; thiết kế tán lá rời không thay hình củ trong các mẫu đó. Chênh lệch giá CSV so TS/SQL đã ghi nhận ở KY-20/ADR-003 không xử lý trong lượt này. Muốn gắn mẫu cần PO chốt phạm vi lát cắt và thử độ che/điểm neo trong cảnh, WebGL2 và thiết bị.

## Mốc kiểm

- GLB 236.392 byte, 2.928 tam giác, 11 vật liệu đục/mờ; 1,097 × 0,305 × 0,993 m theo X/Y/Z, gốc Y=0. Một mesh tĩnh; không texture, rig, animation hay collider.
- Bốn dây bò nối nhau tại gốc, 12 cuống đều chạm thân thật (ba cuống mỗi dây). QC loại bản quá 3.000 tam giác và bản rãnh tim chưa rõ. Bản chốt có rãnh đo trên silhouette 9,93–15,36 mm; đối chứng cuống đứt, URI ngoài, pivot lệch, vật liệu trong và màu củ lộ đều bị loại.
- Blender 4.3.2 tái xuất GLB trùng byte; Godot 4.7.2 nhập lạnh một mesh, đúng 11 mặt vật liệu và đúng số tam giác. Hai góc ảnh studio ở 1280×720 và 844×390 thấy tán dây và lá nhọn, không cắt mép.
- SHA-256 GLB: `5a004b4a304fb31166c4f8e0105e3da56f4e618e38beab4999789345bf6c8e41`.
- SHA-256 ảnh studio (rộng / gọn): `5c4d488aa8b4276e64afeab8cd3cfc8d6416972d1393f87c643a0af88c8afa43` / `5beeb6ef5372d5fb72f07cbdd36f01140c39f8996b853bb8aad5360a4b71bc10`.

Tái lập tại gốc repo, dùng Blender 4.3.2 và Godot 4.7.2:

```sh
art=prototypes/vac-low-poly/art
out=$(mktemp -d)
blender -b --python-exit-code 1 --python "$art/build_sweet_potato.py" -- "$out/sweet_potato.glb"
cmp "$art/sweet_potato.glb" "$out/sweet_potato.glb"
blender -b -t 6 --python-exit-code 1 --python "$art/preview_sweet_potato.py" -- "$art/sweet_potato.glb" "$out"
python3 "$art/check_sweet_potato.py" "$art/sweet_potato.glb" --godot godot
```
