# P2 · Mẫu Bình Tưới 3D · 02/12/2026

**LT-02 / AR-01, AR-60.** Đạo cụ tĩnh để duyệt hình, không phải vật phẩm trang bị. Không gắn vào Vườn/tay Điền chủ, kho hay HUD. Không thêm nước, hao phí, vùng ảnh hưởng, animation, VFX, kinh tế hoặc dữ liệu.

## O · Hợp đồng
- GP-02 mô tả công cụ tự đổi khi chạm mục tiêu; KT-16 giữ cơ chế xử lý ô. P2 hiện dùng hành động/biên nhận theo đúng ô; không suy sức chứa, quyền sở hữu hay giới hạn mới từ hình.
- Hình đọc được quai rỗng/phía sau, miệng châm rỗng, vòi dài cùng đầu sen ở +Z. Một mesh mờ, không texture/rig/collider, mặt sàn Y=0, gốc giữa X/Z. Mục tiêu ≤0,65 × 0,70 × 1,05 m (X/Y/Z), ≤1.600 tam giác. Đây là gốc **đặt mẫu**, không phải neo cầm tay hoặc vị trí vòi phun.
- Cảnh mẫu render không phải UI; không chỉnh hành vi click, vùng chọn hoặc hiệu ứng tưới hiện có.

## W · Bốn nhóm song song
- **Design/Economy:** đối chiếu GP-02, KT-16, AR-01/AR-60, xác nhận phạm vi hình không thay engine.
- **Art:** `prototypes/vac-low-poly/art/tools/watering_can.glb` và `build_watering_can.py`. Một mesh 4 bề mặt mờ, 1.438 tam giác, 72.188 byte; X/Y/Z 0,374 × 0,426118 × 0,999571 m. Blender 4.3.2 tái xuất trùng byte.
- **Dev:** `render_watering_can.py` cho 1280×720 và 844×390; render tĩnh trực tiếp từ GLB.
- **QC:** `prototypes/vac-low-poly/qa/check_watering_can_glb.py` và GDScript kiểm nhập trong dự án Godot cô lập. Godot 4.7.2 nhập đạt; đáy Y=0, đầu sen toàn bộ +Z, quai toàn bộ −Z. Mẫu đối chứng dương đạt; mẫu đảo hướng cùng khung và URI ngoài bị từ chối.

## Tái kiểm
Đặt `ART=prototypes/vac-low-poly/art` ở gốc repo; `OUTPUT` là thư mục đầu ra riêng; `GODOT_BIN` trỏ Godot 4.7.2.

```sh
blender -b --python-exit-code 1 --python "$ART/build_watering_can.py" -- "$OUTPUT/rebuilt"
cmp "$ART/tools/watering_can.glb" "$OUTPUT/rebuilt/watering_can.glb"
blender -b -t 6 --python-exit-code 1 --python "$ART/render_watering_can.py" -- "$ART/tools/watering_can.glb" "$OUTPUT/previews"
python3 prototypes/vac-low-poly/qa/check_watering_can_glb.py "$ART/tools/watering_can.glb" --godot "$GODOT_BIN"
```

Graphify AST cục bộ 0.9.105 + SQL: `bash scripts/graphify-build.sh --force`; `graphify query "Bình Tưới WATER watering can P2 Garden WaterDrop applyWater GP-12"` cho 3.258 nút/8.828 cạnh, dẫn tới water và bài kiểm biên nhận tưới. Kiểm thêm GP-02 / KT-16 tại nguồn; không semantic/Sprite Forge/Pixelfx.

## R · Rà độc lập và bàn giao
- Reviewer độc lập `0861756` so với `4f03e59`: chỉ 5 tệp art/công cụ; Blender tái xuất trùng byte, Godot nhập lại đạt, ảnh thấy quai hở, miệng châm lõm và đầu sen không cắt hình. Không phải kiểm dòng chảy.
- Typecheck, 548/548 unit tests trên 129 tệp, build, tài liệu đạt. Bản vá riêng áp thành công trên exact-main tree `1d4d96b`, năm tệp trùng byte và Godot nhập đạt.
- **Chờ duyệt dáng.** Nếu lắp ở lượt riêng, chọn một ngữ cảnh (đặt Vườn hoặc cầm tay); kiểm tỉ lệ, điểm neo, clip, vòi hướng đúng ô và giữ các điều kiện từ engine. Chưa tích hợp Vườn, WebGL2/PWA hay điện thoại; chưa merge/deploy.
