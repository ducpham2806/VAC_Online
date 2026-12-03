# P2 · Phiếu QA mẫu Gà Ri 3D · 02/12/2026

**Phạm vi LT-02, AR-01/AR-60:** mẫu Gà Ri mái tĩnh, chưa gắn vào map hay phòng Chuồng. Không bổ sung tổ, trứng, hoạt ảnh, hitbox hoặc state. [Cổng](P2-GATE-3D-ASSET.md), [Giếng](P2-WELL-3D-ASSET.md) và [mẫu rời Nhà Chính và Chuồng Gà](P2-HOUSE-COOP-STATIC-ART.md) là các bản bàn giao riêng. Chưa merge.

## O · Phạm vi và hợp đồng
- Điểm neo chân Y=0, mỏ hướng +Z trong Godot theo mục tiêu mẫu; ngang tâm X/Z. Mẫu không phải transform cho map và không định nghĩa kích thước ô. Hình primitive hiện hành hướng +X; lần gắn sau cần kiểm góc quay và tỉ lệ tại cả map lẫn phòng.
- Không tác động core/kinh tế/module cũ/DB. Thiết kế giữ nguồn engine cho đã sửa, đúng ô đã thả và trạng thái thu trứng theo GP-13/GP-14, KT-21. Engine có bốn chỗ; prototype chỉ chiếu hai chỗ khác nhau. Không mượn yêu cầu tổ, sprite hay animation từ prompt pixel cũ. Nền repo chưa có master prompt 3D riêng; chuẩn là AR-01/AR-60.

## W · Bốn nhánh song song
- **Design/Economy:** đối chiếu ANI_01, trạng thái, hướng hiện hành và nguồn thiết kế; đưa ranh giới tích hợp vào bàn giao.
- **Art:** `prototypes/vac-low-poly/art/animals/ga_ri_hen.glb` và nguồn `build_ga_ri_hen.py`; một mesh 1.680 tam giác, 12 bề mặt/vật liệu mờ, 108.720 byte; không ảnh texture/skin/animation. Kích thước Godot X/Y/Z 0,510633 × 0,864 × 0,864919 m. Blender 4.3.2 tái xuất trùng byte.
- **Dev:** `render_ga_ri_hen.py` cho ảnh trực giao 3/4 1280×720 và 844×390. Director render từ GLB ứng viên, kiểm hình và so pixel lặp lại. Đây là ảnh art rời, không phải ảnh giao diện hoặc gameplay.
- **QC:** trình chạy `qa/check_hen_glb.py` và `qa/check_hen_glb.gd` (dưới `prototypes/vac-low-poly/`). Godot 4.7.2 xác nhận một mesh tại gốc, chân Y=0, mỏ ở cực +Z, không rig/collider; mẫu hợp lệ và hai đối chứng lỗi hướng mỏ/URI được phát hiện.

## Tái kiểm
Từ thư mục gốc repo, đặt `ART=prototypes/vac-low-poly/art`, `OUTPUT` là thư mục ngoài vùng tệp gameplay (ví dụ thư mục tạm), `GODOT_BIN` là đường dẫn tới Godot 4.7.2:

```sh
blender -b --python-exit-code 1 --python "$ART/build_ga_ri_hen.py" -- "$OUTPUT/rebuilt"
cmp "$ART/animals/ga_ri_hen.glb" "$OUTPUT/rebuilt/ga_ri_hen.glb"
blender -b -t 6 --python-exit-code 1 --python "$ART/render_ga_ri_hen.py" -- "$ART/animals/ga_ri_hen.glb" "$OUTPUT/previews"
python3 prototypes/vac-low-poly/qa/check_hen_glb.py "$ART/animals/ga_ri_hen.glb" --godot "$GODOT_BIN"
```

Graphify AST 0.9.105 + SQL: chạy `bash scripts/graphify-build.sh --force`, rồi `graphify query "Gà Ri P2 hen chicken coop production asset authoritative slots"` trên bản sạch của mốc bắt đầu; 3.198 nút/8.675 cạnh, dẫn tới Coop và các điểm xuất slot. Sau đó đọc nguồn Godot/TS để xác minh; không dùng semantic. Không dùng Sprite Forge/Pixelfx cho mesh.

## R · Rà độc lập và bàn giao
- Reviewer độc lập trên `2db7d0d` so với `1dc9d16`: xác nhận chỉ năm tệp art/công cụ, Blender tái xuất trùng byte, Godot nhập lại đạt, hai ảnh thấy rõ chân/mào/mỏ/đuôi, không có luật hay tích hợp runtime.
- Typecheck, 548/548 unit tests trên 129 tệp, build, tài liệu: đạt. Bản vá binary độc lập đã áp thử vào cây exact-main `1d4d96b`; cả năm tệp trùng byte, Godot nhập lại đạt.
- **Chờ PO duyệt dáng.** Chưa gắn lên map/room, chưa đo vùng nhìn với gà cạnh ô thật, chưa thử gameplay/WebGL2/PWA/điện thoại, chưa merge hay deploy. Lượt tích hợp riêng mới kiểm được góc +X/+Z, neo/tỉ lệ, các ô và trạng thái.
