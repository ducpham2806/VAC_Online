# P2 · Đầu Điền chủ 3D · AR-60

- Phạm vi: đầu rời cho cảnh riêng Vườn–Ao–Chuồng theo AR-01/AR-60 và LT-02; không thay nhân vật trong game. Nền GitHub `8b52149`. Không đổi core, kinh tế, HUD, P1/Phaser hoặc DB/save.
- **Art:** `farmer_head.glb`: 0,44 × 0,42 × 0,43 m, Y=0, mũi +Z, 920 tam giác, 75.756 byte, 10 vật liệu mờ; một mesh với năm vỏ kín, mắt và tai cắm vào khối đầu. SHA-256 `69c7a2f0f7b01c605cdb0a1da09836a47033473e22ed14e2e8710c12b2491b86`. Blender 4.3.2 xuất lại trùng byte, không nén Draco.
- **Design/Economy:** `farm.gd` duy trì đầu khối cũ. Gốc ứng viên nếu ráp sau là `(-.25,.85,1.22)` thay vì tâm cũ Y=1.06. Thân nâu #22 có lòng cổ lõm đáy khoảng Y=.858 khi theo gốc đề xuất, cao hơn điểm dưới đầu mới khoảng 8 mm. Nón #19 có lỗ rỗng nhưng vành nghiêng đi vào khoảng chiều cao đầu. Hai điểm này là rủi ro cần rà hình và tiết diện khi ráp, không phải kết luận va chạm hay quyết định đổi gốc.
- **Dev:** Ảnh studio 1280×720 góc 3/4 và 844×390 chính diện, không cắt đầu hoặc chân cổ. Đây là ảnh render Blender, không phải ảnh trong game.
- **QC:** Godot 4.7.2 nhập lạnh và dựng một mesh; kiểm biên, đáy cổ, hướng mũi, vỏ kín và việc mắt/tai cắm vào hình đầu. Không URI ngoài, texture, rig, hoạt ảnh hay collider.
- **Kiểm chung:** `npm run typecheck`, `npm test` (544/544), `npm run build` (cảnh báo kích thước chunk hiện có), `npm run check:docs`.
- **Reviewer:** Phạm vi duyệt là mẫu đứng riêng; ảnh và Godot native không thay cho ráp nón/áo, kiểm WebGL2/PWA hay chạy trên máy thật.

## Tái tạo

Từ `prototypes/vac-low-poly/art`, chạy `blender -b --python-exit-code 1 --python build_farmer_head.py -- /tmp/farmer_head.glb` rồi so SHA-256 với GLB đã commit.

Graphify 0.9.105: chạy `bash scripts/graphify-build.sh --force`, truy vấn `P2 farmer head standalone 3D AR-60 geometry asset import` trên đúng cây Git (3.877 nút, 10.500 cạnh). Đồ thị AST không đủ để suy gốc GDScript; đối chiếu trực tiếp `_farmer`. Playbook Game Studio Agents: `game-production-scrum` (thẻ/phạm vi), `evidence-collector` (ảnh và kết quả từng nhóm), `code-reviewer` (kiểm độc lập). Không cần Sprite Forge/Pixelfx cho mesh tĩnh.

Bảng OhMyGame dùng cấu trúc gói Asset Canvas ngoại tuyến (mốc upstream `ae465347`), ảnh và GLB đúng mẫu; không kiểm app/MCP. Bước sau nếu được duyệt: chụp thử áo + đầu + nón ở cả hai cỡ với gốc riêng, kiểm cổ, tóc và vành nón trước khi thay dựng hình hiện có.
