# AR-60 / LT-02 · Cỏ bờ ao lay theo gió · 03/12/2026

Một biến thể hoạt ảnh rời từ [mẫu tĩnh năm lá](P2-POND-REED-CLUMP-3D.md). Không sửa mẫu tĩnh, Ao tương tác, Bản đồ, cảnh Godot đã bàn giao, P1, gameplay, vùng chạm, kinh tế hay DB.

- **Art:** [GLB](../../prototypes/vac-low-poly/art/pond_reed_wind.glb) và [nguồn Blender](../../prototypes/vac-low-poly/art/build_pond_reed_wind.py), clip `ReedWind` dài 2,4 giây. Đầu lá cao nhất lay 30,08 mm về mỗi phía; 77 điểm hình học duy nhất tới Y=0,08 m đứng yên trong cả hai thế biến dạng. Hai đầu clip trở đúng thế nghỉ. Không dùng hoạt ảnh dịch cả model. Bản đầu thiếu UV nên Godot báo lỗi dựng tiếp tuyến; bản sau thêm UV hợp lệ cho lưới hoạt ảnh, không thêm texture hoặc sửa mẫu tĩnh. 480 tam giác, 121.236 byte; SHA-256 `7e7e62108e9f853d6bdc2699e5d905a89382ecc72b6c3f8845b4b98d0620e7a5`.
- **Design:** [AR-60](../05_ART_AUDIO.md#ar-60--chuyển-hệ-đồ-họa-low-poly-theo-từng-lớp) yêu cầu chế độ giảm chuyển động. Godot nhập mẫu rời không tự phát hoặc tự lặp; biên vòng đã khớp để bật lặp khi thực sự gắn cảnh; dùng mẫu tĩnh/đặt về thế nghỉ khi không muốn chuyển động. Theo bao mẫu tĩnh mở rộng 35 mm trên X/Z, tại hai neo thử trong phiếu mẫu tĩnh còn cách mép bờ theo trục thấp nhất 64 mm. Ở góc sa bàn 844×390, biên độ có thể chỉ khoảng một pixel. Đây là bao dự phòng, không thay kiểm camera, đá/cầu hay thiết bị khi tích hợp. Không sao chép tọa độ sa bàn vào Ao tương tác.
- **Dev:** [trình dựng hình](../../prototypes/vac-low-poly/art/preview_pond_reed_wind.py) đọc chuyển động từ GLB thật; bằng chứng studio, không phải ảnh trong game.
- **QC:** [kiểm GLB](../../prototypes/vac-low-poly/art/check_pond_reed_wind.py) kiểm gốc, chuyển động thật và biên vòng; nhập sạch Godot 4.7.2 theo mặc định, seek hai vòng và chặn 7/7 mẫu đối chứng sai. Typecheck, 546/546, build, check:docs đạt. Chưa kiểm WebGL2/PWA, máy thật hay chế độ giảm chuyển động ở cảnh chơi.

Graphify 0.9.105 dựng AST đúng nền `61e62fd` (4.280 nút, 11.597 cạnh): `AR-60 wind sway animation pond reed roots reduced motion lotus`. Game Studio Agents: `godot-animation` kiểm clip, `evidence-collector` đối chiếu hình/seek, `code-reviewer` kiểm độc lập. Sprite Forge/Pixelfx không dùng cho mesh và clip 3D. Asset Canvas chỉ kiểm ngoại tuyến, chưa mở OhMyGame native.

Tái lập với Blender 4.3.2 và Godot 4.7.2 từ gốc repo:

```bash
ART=prototypes/vac-low-poly/art
OUT=$(mktemp -d)
blender -b --python-exit-code 1 --python "$ART/build_pond_reed_wind.py" -- "$OUT/wind.glb"
cmp "$OUT/wind.glb" "$ART/pond_reed_wind.glb"
blender -b --python-exit-code 1 --python "$ART/preview_pond_reed_wind.py" -- "$ART/pond_reed_wind.glb" "$OUT/preview" --frames
ffmpeg -hide_banner -loglevel error -framerate 15 -i "$OUT/preview/sequence/wind-%02d.png" -frames:v 36 -an -c:v libx264 -crf 20 -pix_fmt yuv420p -movflags +faststart "$OUT/wind.mp4"
python3 "$ART/check_pond_reed_wind.py" "$ART/pond_reed_wind.glb" --static "$ART/pond_reed_clump.glb" --godot godot
```
