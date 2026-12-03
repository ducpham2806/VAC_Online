# P2 · Đậu Tương trưởng thành 3D

Mẫu Đậu Tương (Đậu Nành) rời theo [AR-01, AR-60](../05_ART_AUDIO.md#ar-60--chuyển-hệ-đồ-họa-low-poly-theo-từng-lớp). Dáng lá chét ba và vỏ quả vàng rơm không thể hiện số lượng thu hoạch. Không kèm đất, hạt rời, collider hay hành vi.

## O-W-R

| Vai trò | Bàn giao |
|---|---|
| Director | Một mẫu CROP_07 trưởng thành để duyệt; giữ nguyên luật, kinh tế, cảnh có sẵn và DB. |
| Design/Economy | So catalog, bản 2D và lát cắt. Không thêm giống vào Bảng Việc hay thay sản lượng. |
| Art | [Nguồn Blender](../../prototypes/vac-low-poly/art/build_soybean.py), [GLB](../../prototypes/vac-low-poly/art/soybean.glb) tĩnh và gốc đặt ở Y=0. |
| Dev | [Dựng ảnh từ GLB](../../prototypes/vac-low-poly/art/preview_soybean.py) ở 1280×720 và 844×390. |
| QC | [Checker](../../prototypes/vac-low-poly/art/check_soybean.py): kiểm kết nối và nhập lạnh Godot. |
| Reviewer | Rà bản đã gom; ảnh studio không thay việc thử trong game. |

Graphify AST 0.9.105: `bash scripts/graphify-build.sh --force`, `graphify query 'CROP_07 soybean low-poly GLB crop preview Godot farm' --budget 1600`: 4.487 nút, 12.312 cạnh, không lập chỉ mục GLB/PNG. Game Studio Agents: `create-game-assets` (dáng/nguồn), `game-qa-playtest` (đối chứng), `evidence-collector` (ảnh và giới hạn). Không dùng Sprite Forge/Pixelfx cho mesh. OhMyGame chỉ dùng Canvas tĩnh ngoại tuyến, không chạy app native.

## Ranh giới tích hợp

[CROP_07](../../data/catalog.csv#L8) ngoài [lát cắt năm cây P1/P2](../../src/data/sliceContent.ts#L8-L11). [Prompt Wave 1 cũ](../../art/prompts/wave1_species.md#L46) mô tả quả chín vàng nâu; [sprite cũ](../../art/source/wave1/CROP_07/3.png) vẫn giữ nguyên. Vườn 3D hiện chỉ hiện Lúa. Chưa có vị trí gắn Đậu Tương được duyệt; không lấy số quả trong hình làm sản lượng. Lệch giá CSV với TS/SQL đã biết (KY-20/ADR-003), không sửa trong lượt này. Sau khi duyệt mới thử điểm neo, chọn ô, độ che, WebGL2 và thiết bị.

## Mốc kiểm

- GLB 179.128 byte, 2.304 tam giác, 11 vật liệu đục/mờ, 0,691 × 0,763 × 0,324 m theo X/Y/Z. Một mesh tĩnh, Y=0; không texture, rig, animation hay collider.
- 25 khối kín: một thân, bốn cuống lá, 12 lá chét, hai cuống quả và sáu vỏ quả kín. Kiểm hình học 24 chỗ tiếp giáp: bốn cụm mỗi cụm ba lá chét và hai chùm mỗi chùm ba quả. Màu vàng rơm không phát sáng và không mang nghĩa Hoàng Kim.
- Blender 4.3.2 tái xuất trùng byte; Godot 4.7.2 nhập lạnh đúng mesh, vật liệu và số tam giác. Bảy đối chứng bị loại, gồm vỏ quả hoặc lá chét tách nhưng vẫn kín, tệp ngoài, pivot lệch, vật liệu trong, vỏ sai màu và hạt rời.
- SHA-256 GLB: `caee24bbe01fb975b9fc682b057bc407a8fe67efa2f11da0d04f2de69e977059`.

- Ảnh 1280×720 nâng góc để thấy cả bốn cụm lá; ảnh 844×390 giữ góc thấp để tách chùm quả, một phần lá nhìn nghiêng khó đọc. Đây là hai góc studio bổ trợ, không chứng minh độ rõ trong game.
- SHA-256 ảnh studio (rộng / gọn): `30c603e6c97a5adf28085c9a9f06454a1b555b53dc3cf76ad33ac1f39820663b` / `db647a7ec7996567b5bd087424838ca2ae35df4ca7dbb8dd57490510bdbe422d`.

Tái lập tại gốc repo, dùng Blender 4.3.2 và Godot 4.7.2:

```sh
art=prototypes/vac-low-poly/art
out=$(mktemp -d)
blender -b --python-exit-code 1 --python "$art/build_soybean.py" -- "$out/soybean.glb"
cmp "$art/soybean.glb" "$out/soybean.glb"
blender -b -t 6 --python-exit-code 1 --python "$art/preview_soybean.py" -- "$art/soybean.glb" "$out"
python3 "$art/check_soybean.py" "$art/soybean.glb" --godot godot
```
