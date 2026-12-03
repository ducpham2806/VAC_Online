# P2 · Rau Muống Nước trưởng thành 3D

Mẫu ngoại hình rời cho CROP_02 theo [AR-01, AR-60](../05_ART_AUDIO.md#ar-60--chuyển-hệ-đồ-họa-low-poly-theo-từng-lớp). Không thay sprite P1, ô trồng, hitbox, thu hoạch, cảnh chỉnh sửa hay dữ liệu. Không đánh dấu Đợt 1 đã hoàn tất.

## O-W-R

| Vai trò | Bàn giao |
|---|---|
| Director | Một bụi trưởng thành để duyệt hình dáng. Không sửa core, kinh tế, phần cũ hay DB; chỉ thêm mẫu 3D rời. |
| Design/Economy | Rau Muống Nước đã có ID, nhưng chỉ có hình 2D riêng. Mô tả đất ẩm không mở quyền trồng ở ô Ao. Preview Vườn 3D còn dành cho Lúa; chưa chốt vị trí hoặc độ che. |
| Art | [Nguồn Blender](../../prototypes/vac-low-poly/art/build_water_spinach.py) và [GLB](../../prototypes/vac-low-poly/art/water_spinach.glb); giữ gốc Y=0, thân bò thanh và phiến hẹp có gân. |
| Dev | [Dựng ảnh từ GLB](../../prototypes/vac-low-poly/art/preview_water_spinach.py) ở 1280×720 và 844×390. |
| QC | [Lệnh kiểm](../../prototypes/vac-low-poly/art/check_water_spinach.py) đối chiếu hình học và nhập lạnh Godot 4.7.2. |
| Reviewer | Kiểm độc lập trên cây đã gom, không suy từ ảnh studio sang độ rõ trong game. |

Graphify 0.9.105: `bash scripts/graphify-build.sh --force`, sau đó `graphify query 'AR-60 CROP_02 CROP_04 crop catalog plant model farm P2' --budget 1200` trên nền main `3f9ca32` (4.487 nút, 12.312 cạnh). Game Studio Agents: `game-production-scrum` để khóa phạm vi, `evidence-collector` đối chiếu ảnh/mesh, `code-reviewer` kiểm độc lập. Sprite Forge/Pixelfx không dùng cho mesh. Gói OhMyGame chỉ là Canvas ngoại tuyến; chưa thử app native.

## Ranh giới tích hợp

- Pipeline P2 hiện dùng ô đất cho cây và ô Ao/Chuồng cho loài tương ứng. Mẫu này không thêm cây vào Ao hoặc yêu cầu ô phải ướt.
- Giữ giá và luật theo nguồn TS (KY-20). Chênh lệch đã biết giữa CSV và TS/SQL vẫn thuộc ADR-003; không sửa ở lượt này.
- Sau khi duyệt hình, cần đo tỷ lệ, độ che, vùng chọn trên cảnh thật, rồi kiểm WebGL2 và thiết bị. Chưa gắn hoặc thử các bước này.

## Kiểm chứng
- GLB: 165.548 byte, 2.028 tam giác, 10 vật liệu mờ. Gốc Y=0, kích thước 0,846 × 0,426 × 0,762 m, tâm biên XZ lệch dưới 3 cm so với gốc.
- Ba nhánh bò, mỗi nhánh nối ba lá mũi tên. Mẫu lệch tâm ở lượt đầu bị QC trả lại; bản này giữ gốc và đổi hướng hai lá ngoài.
- Blender tái xuất khớp từng byte. Hai góc chéo mặt trước được dựng lại khớp RGB ở cả hai cỡ. Godot nhập lạnh đạt; 5 GLB đối chứng và 1 đối chứng hình phiến lá bị loại, gồm lá rời nhưng vẫn kín.
- SHA-256: `d9036061b3fe0c7d516efce1803ac11248341e05867ed087c5921e9a434ba5df`.

Tại gốc repo, với Blender 4.3.2 và Godot 4.7.2:

```sh
art=prototypes/vac-low-poly/art
out=$(mktemp -d)
blender -b --python-exit-code 1 --python "$art/build_water_spinach.py" -- "$out/water_spinach.glb"
cmp "$art/water_spinach.glb" "$out/water_spinach.glb"
blender -b -t 6 --python-exit-code 1 --python "$art/preview_water_spinach.py" -- "$art/water_spinach.glb" "$out"
python3 "$art/check_water_spinach.py" "$art/water_spinach.glb" --godot godot
```
