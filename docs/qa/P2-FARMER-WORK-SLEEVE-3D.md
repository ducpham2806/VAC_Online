# AR-60 / LT-02 · Ống tay áo Điền chủ 3D · 03/12/2026

**Trạng thái:** mẫu rời P2 trên nhánh riêng. Không gắn cảnh, không đổi hitbox, tay cầm, rig, hoạt ảnh hay phím điều khiển. Không thay P1, gameplay, kinh tế, dữ liệu, DB hoặc tuyến phát hành.

- **Director:** một mẫu dùng chung hai bên, theo [AR-01/AR-60](../05_ART_AUDIO.md); màu đất nung và vật liệu mờ. Tách nghiệm thu mẫu khỏi quyết định gắn cảnh.
- **Art:** [GLB](../../prototypes/vac-low-poly/art/farmer_work_sleeve.glb) và [nguồn Blender](../../prototypes/vac-low-poly/art/build_farmer_work_sleeve.py), 600 tam giác/50.648 byte. Mẫu rộng × cao × sâu 0,18 × 0,30 × 0,18 m, đáy Y=0, mặt trước +Z. Cổ tay áo cuộn có lòng lõm đo theo năm tia 0,053–0,055 m, không thêm bàn tay. SHA-256 `428ae01494277bbbf04039678363fe401c309de328757a0981d40b34af2d3d72`.
- **Design:** [mẫu cũ](../../prototypes/vac-low-poly/farm.gd#L330) có tâm hai tay ở cao độ Y=0,64; neo đáy mẫu mới dự kiến là `(-.526,.49,1.24)` và `(.026,.49,1.24)`. Đọc hai GLB ở neo dự kiến: cả hai bên có giao biên với thân áo ở 299 lát ngang cách 1 mm (Y=0,491–0,789 m); ở Z=1,24 m, độ chồng hai bên khoảng 5 mm gần gấu, 30 mm giữa tay và tới 60 mm gần vai. Không suy ra nếp vải đẹp: phần chồng có thể che gấu hoặc nếp vai. Kiểm lại trên cả cụm nhân vật trước khi gắn.
- **Dev:** [lệnh dựng ảnh](../../prototypes/vac-low-poly/art/preview_farmer_work_sleeve.py) chụp ảnh studio 1280×720 từ trên và 844×390 từ dưới để thấy lòng cổ tay áo; không phải ảnh trong game.
- **QC:** [lệnh kiểm](../../prototypes/vac-low-poly/art/check_farmer_work_sleeve.py) kiểm hình học, lưới kín 302 đỉnh/900 cạnh sau hàn, tám vật liệu mờ và nhập lạnh Godot 4.7.2; chặn 9/9 mẫu sai. Typecheck, 544/544 test và build đạt; giữ nguyên cảnh. Chưa kiểm WebGL2/PWA và thiết bị thật.

Chạy tại gốc repo:

```bash
ART=prototypes/vac-low-poly/art
blender -b --python-exit-code 1 --python "$ART/build_farmer_work_sleeve.py" -- /tmp/farmer_work_sleeve.glb
cmp /tmp/farmer_work_sleeve.glb "$ART/farmer_work_sleeve.glb"
blender -b --python-exit-code 1 --python "$ART/preview_farmer_work_sleeve.py" -- "$ART/farmer_work_sleeve.glb" /tmp/vac-sleeve-preview
python3 "$ART/check_farmer_work_sleeve.py" "$ART/farmer_work_sleeve.glb" --godot godot
npm run typecheck && npm test && npm run build && npm run check:docs
```

Đồ thị AST Graphify xây từ đúng nền `55daae8` (4.138 nút, 11.166 cạnh), truy vấn `AR-60 farmer work shirt sleeve farm.gd _farmer separate low-poly GLB P2`; kiểm lại đường dẫn bằng Git/mã nguồn. Playbook Game Studio Agents: `game-production-scrum` chốt phạm vi, `evidence-collector` đối chiếu hình và máy nhập, `code-reviewer` kiểm lại ứng viên. Sprite Forge/Pixelfx không dùng cho mẫu mesh tĩnh. Asset Canvas tĩnh chỉ dùng để duyệt ngoại tuyến, không xác nhận chạy ứng dụng OhMyGame.
