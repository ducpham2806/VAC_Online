# P2 · Icon Cơm Trắng cho Kho

Mẫu icon riêng theo [LT-02](../07_LO_TRINH.md) và [AR-60](../05_ART_AUDIO.md#ar-60--chuyển-hệ-đồ-họa-low-poly-theo-từng-lớp). [Catalog](../../data/catalog.csv) gọi `PROD_01` là **Cơm Trắng Nóng Hổi**. [Kho P2](../../prototypes/vac-low-poly/integration/Inventory.gd) hiển thị tên **Cơm Trắng** cho `cookedRice`.

## Phạm vi mẫu

- Ba PNG RGBA 32, 48 và 96 px lấy từ [bát cơm của Bếp](../../prototypes/vac-p2-godot/Godot-Thu-Trung-Hai-O/asset/bat-com.glb). Scene Blender giữ dáng bát và cơm. Ánh sáng, camera và dấu hạt dành cho bộ icon.
- Ở 32 px, nhận ra ụ cơm và thân bát. Ở 48 và 96 px, xem vành, chân bát và đỉnh cơm. Duyệt ở đúng cỡ pixel, kiểm có lề trong suốt trên nền sáng và tối.
- Bản duyệt tách khỏi Kho và Bếp. Nguồn PNG của bản phát hành, recipe, giá, số lượng, hành động ăn và lưu tiến trình giữ nguyên.

## Kết quả kiểm

- Blender Cycles CPU render ở 384 px, thu ba cỡ bằng alpha nhân sẵn. Bản 32 px ban đầu có sáu pixel rất mờ sát rìa, alpha tối đa 4/255. Bộ xuất kiểm ngưỡng trước khi xóa phần dư đó. Bản cuối có lề hoàn toàn trong suốt, tái xuất từ bộ nguồn trong ZIP khớp từng byte ở cả ba cỡ.
- Godot 4.7.2 headless nhập cả ba texture trong dự án tạm. Checker PNG đạt ba cỡ và bắt đúng đối chứng có một pixel đục chạm rìa 32 px.
- Hai bảng 1280×720 và 844×390 chứa 12 lượt ghép icon ở tỉ lệ 1:1 trên nền sáng/tối, khớp từng pixel. Dáng bát và ụ cơm đọc được ở 32 px. Chi tiết hạt mờ ở cỡ này. Bảng là ảnh duyệt tĩnh. Kho chạy thực tế, click, WebGL2 và thiết bị thật chưa được kiểm.
- Typecheck, 527/527 test, build và check:docs đạt. Graphify 0.9.105 AST cục bộ trên `45f4cab` có 3.174 nút, 8.794 cạnh. GDScript được đọc trực tiếp. Áp dụng playbook create-game-assets, technical-artist và game-qa-playtest.

## Tái lập

Chạy từ gốc repo. Cần Blender 4.3.2 với Pillow trên Python của Blender. Hai công cụ QA Python dùng Pillow. Bảng duyệt dùng font DejaVu Sans.

```sh
art=prototypes/vac-low-poly/art
qa=prototypes/vac-low-poly/qa
source=prototypes/vac-p2-godot/Godot-Thu-Trung-Hai-O/asset/bat-com.glb
out=$(mktemp -d)
blender -b -t 6 --python-exit-code 1 -P "$art/build_rice_bowl_icon.py" -- \
  "$out/icons" --source "$source" --blend "$out/rice_bowl_icon.blend"
python3 "$qa/check_rice_bowl_icon.py" "$out/icons"
python3 "$qa/preview_rice_bowl_icon.py" "$out/icons" "$out/previews"
```

[Tệp PNG 32 px](../../prototypes/vac-low-poly/art/rice_bowl_icon/rice-bowl-32.png) · [48 px](../../prototypes/vac-low-poly/art/rice_bowl_icon/rice-bowl-48.png) · [96 px](../../prototypes/vac-low-poly/art/rice_bowl_icon/rice-bowl-96.png)
