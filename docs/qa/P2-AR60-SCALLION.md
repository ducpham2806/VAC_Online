# P2 · Hành Lá trưởng thành 3D

Một phương án ngoại hình Hành Lá cho CROP_04 theo [AR-01, AR-60](../05_ART_AUDIO.md#ar-60--chuyển-hệ-đồ-họa-low-poly-theo-từng-lớp). Không đại diện Rau Mùi, không đổi mục Hành Lá & Rau Mùi, số lượng, hitbox, ô trồng, sprite P1, cảnh chỉnh sửa hay dữ liệu.

## O-W-R

| Vai trò | Bàn giao |
|---|---|
| Director | Một bụi trưởng thành để duyệt: chỉ thêm art; giữ core, kinh tế, module hiện có và DB. |
| Design/Economy | CROP_04 giữ nguyên. Phân biệt bẹ nhạt và lá ống với Rau Mùi lá xẻ; chưa duyệt vị trí hay độ che trong vườn. |
| Art | [Nguồn Blender](../../prototypes/vac-low-poly/art/build_scallion.py) và [GLB](../../prototypes/vac-low-poly/art/scallion.glb), đặt sát gốc Y=0, không có nền đất kèm theo. |
| Dev | [Dựng ảnh từ GLB](../../prototypes/vac-low-poly/art/preview_scallion.py) ở 1280×720 và 844×390. |
| QC | [Checker](../../prototypes/vac-low-poly/art/check_scallion.py): kiểm thật hình học và nhập Godot 4.7.2. |
| Reviewer | Rà độc lập bản đã gom, phân biệt ảnh studio với độ rõ trong game. |

Graphify dùng AST mới từ `bash scripts/graphify-build.sh --force` và `graphify query 'AR-60 CROP_04 Hành Lá Rau Mùi crop catalog Godot P2' --budget 1000`. Game Studio Agents: `game-production-scrum`, `evidence-collector`, `code-reviewer`. Sprite Forge/Pixelfx không phù hợp mesh. OhMyGame chỉ dùng Canvas tĩnh ngoại tuyến, không chạy app native.

## Ranh giới tích hợp

Đã có ảnh 2D CROP_04 chín trong mẫu Godot cũ. Bảng Việc P2 có thể gieo và thu CROP_04 trên ô đất, nhưng cảnh Vườn 3D hiện chỉ vẽ Lúa. Số bẹ trong GLB không biểu thị sản lượng. Sau khi duyệt mẫu, cần xác định điểm neo/độ che vùng chọn trong cảnh và kiểm WebGL2/thiết bị; không suy từ ảnh studio. Chênh lệch giá CSV với TS/SQL đã biết vẫn nằm ngoài lượt này (KY-20/ADR-003).

## Mốc kiểm
- GLB: 141.120 byte, 1.890 tam giác và 6 vật liệu mờ. Kích thước 0,553 × 0,732 × 0,590 m, gốc Y=0. Năm bẹ trắng ngà chuyển xanh, mỗi bẹ mang ba lá ống.
- Checker đo tiếp xúc thật của 15 lá, đúng ba lá nối mỗi bẹ. Godot 4.7.2 nhập lạnh đạt; Blender 4.3.2 tái xuất trùng byte. Sáu GLB đối chứng và một đối chứng che màu bị loại, gồm lá ống kín nhưng tách khỏi bẹ.
- Hai ảnh dựng lại khớp RGB. Góc 844×390 chéo trái giúp tách các cổ bẹ; kiểm hình học nhìn đủ năm bẹ ở góc lấy mẫu, không thay việc kiểm che khuất trong cảnh chơi.
- SHA-256: `b61d81841e134ea606f42c0d0c2192bc05ec41af42290c80522fe254583b3289`.

Tái lập tại gốc repo, dùng Blender 4.3.2 và Godot 4.7.2:

```sh
art=prototypes/vac-low-poly/art
out=$(mktemp -d)
blender -b --python-exit-code 1 --python "$art/build_scallion.py" -- "$out/scallion.glb"
cmp "$art/scallion.glb" "$out/scallion.glb"
blender -b -t 6 --python-exit-code 1 --python "$art/preview_scallion.py" -- "$art/scallion.glb" "$out"
python3 "$art/check_scallion.py" "$art/scallion.glb" --godot godot
```
