# LT-02 · P2 · Mẫu Liềm gặt 3D

**Cổng chờ PO duyệt dáng.** Đây là đạo cụ số cách điệu cho Vườn theo GP-02 và AR-60, không phải một vật phẩm, trang bị hay mẫu chế tạo. Không đổi vùng bấm, trạng thái, luật, giá, sản lượng, bản cũ hoặc DB.

## O-W-R

- **Director:** một mesh rời, có nguồn Blender, hai ảnh từ GLB và ca nhập. Giữ độc lập khỏi mẫu Túi Hạt, Bình Tưới và Phiên VAC tạm dừng. Cloud phục hồi một ảnh workspace cũ; nhánh này đặt trên snapshot chính xác GitHub `4fe51b8` (tree `1d4d96b`), không xếp chồng bản vá cũ.
- **Design/Economy:** GP-02 liềm hoặc tay với cây chín; game gửi HARVEST theo ID ô, không kiểm trang bị. [Bảng Việc P2](../../prototypes/vac-p2-godot/Godot-Thu-Trung-Hai-O/qa/farm-jobs.ts) liệt kê Thu cho cả ô đã gieo nhưng chưa chín; [engine](../../src/domain/farm.ts) vẫn từ chối. Đây là lệch hiển thị/điều kiện được phép, không phải lỗi nhận vật phẩm. Đề xuất sau: đồng bộ trạng thái nút với độ chín và kiểm trước/sau mốc, không sửa trong thẻ art.
- **Art:** đạo cụ `HarvestSickle` với mặt cong bo tù, thân gỗ tông ấm, một mesh tĩnh, 688 tam giác, sáu vật liệu mờ, 39.444 byte, không texture/rig/va chạm.
- **Dev:** ảnh chính GLB 1280×720 và 844×390 từ Blender 4.3.2, xem dáng và cán, không coi là màn hình trong game.
- **QC:** Godot 4.7.2 nhập/instantiate cô lập; kiểm một mesh, gốc Y=0 và vật liệu; ba đối chứng âm (sai tên, URI ngoài, đáy nổi) đều bị loại. Không chạy cảnh chơi.
- **Reviewer:** GO cho mẫu art rời: Blender tái xuất trùng từng byte; Godot nhập được bản dựng lại; xem cả hai PNG, xác nhận dáng bo tù và không cắt khung.

## Chạy lại (ở thư mục mẫu)

```bash
cd prototypes/vac-low-poly
blender -b --python-exit-code 1 --python art/build_harvest_sickle.py -- /tmp/vac-liem.glb
cmp art/tools/harvest_sickle.glb /tmp/vac-liem.glb
blender -b -t 6 --python-exit-code 1 --python art/render_harvest_sickle.py -- art/tools/harvest_sickle.glb /tmp/vac-liem-preview
python3 qa/check_harvest_sickle_glb.py art/tools/harvest_sickle.glb --godot /path/to/godot-4.7.2
```

Game Studio Agents: `game-production-scrum` cổng phạm vi, `evidence-collector` yêu cầu ảnh và kiểm nhập, `code-reviewer` yêu cầu rà ứng viên độc lập. Graphify AST+SQL cục bộ 0.9.105 trên đúng tree: `bash scripts/graphify-build.sh --force`, `graphify query "GP-02 liềm harvest ripe rice P2 Vườn visual tool AR-60"` → 2.971 node/8.274 cạnh. Không dùng Sprite Forge/Pixelfx cho mesh. Typecheck, 527/527 test (115 tệp), build và check:docs đạt trên nhánh nền main.

**Chưa kiểm/không làm:** tay nhân vật, map thật, vùng bấm, hoạt ảnh, gameplay, WebGL2, iPhone/Android, merge và deploy. Sau khi duyệt, đo điểm đặt tĩnh hoặc neo tay ở một thẻ riêng; pivot mẫu không phải điểm cầm.
