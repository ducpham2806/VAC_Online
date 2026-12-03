# VAC P2 · Mặt nước Ao 3D

**LT-02 / AR-60, 03/12/2026.** Mẫu rời chờ duyệt, chưa gắn. Main đối chiếu `4fe51b8e5335291d2697fd5344b09a0ff77eeb79`.

## Phạm vi
- Director: một khối nước tĩnh màu xanh ngọc mờ; gộp dải ven và lõi, không kèm bờ, đá, sen, cá, sàn. Không chỉnh vùng bấm, luật nuôi/câu, giá/thưởng, HUD, P1 hoặc DB. Không mô phỏng gợn nước.
- Design: [`farm.gd`](../../prototypes/vac-low-poly/farm.gd#L276-L280) hai vùng nước 24 cạnh, ngoài 4.25 × 3.21, trong 3.70 × 2.67 m. Mốc dự kiến `(2.65,.215,2.30)`; cao cục bộ .040/.0445 → Y cảnh .255/.2595. Đáy lõi cũ chồng .0005 lên hình ngoài; mẫu rời dùng hình học liền. Bờ nâu giữ nguyên.
- Nếu được duyệt gắn, chỉ thay hai khối nước. Kiểm tiếp giáp bờ, đá và cọc, khe hở lá sen/ván; giữ độ chìm cá trang trí. Chu vi nước không phải vùng bấm: mép Z vượt khoảng .015 mỗi đầu so với hộp bấm cũ; không thay vùng bấm. Đây chỉ là đối chiếu số, chưa đo trong cảnh.
- Art: Blender 4.3.2 xuất lại trùng byte. GLB 15.280 byte, 288 tam giác, bốn màu đục mờ, X/Y/Z 4.25/.04451/3.21, đáy Y=0. SHA-256 `22aa03330ee48fae16cffb87e790b6ad8356f20402828cdf8459ad4a933dd976`.
- Dev: hai ảnh thật 1280×720/844×390 từ GLB ở góc nhìn trực giao. Nền studio không phải bờ nước thật.
- QC: Godot 4.7.2 nhập và tạo instance mẫu. Một lưới kín 146 đỉnh, 432 cạnh, 288 mặt sau gộp; 48 tia lõi và 24 tia vòng chỉ gặp sàn/mặt trên, 24 tia ngoài không chạm. Loại đối chứng lỗi cao độ lõi/vòng, lớp rời chồng, URI ngoài và vật liệu bóng.
- Tool: Game Studio Agents `game-production-scrum`, `evidence-collector`, `code-reviewer`. Graphify 0.9.105 AST mới `scripts/graphify-build.sh --force` và query `P2 pond water inset _pond 50897e 37796e AR-60 LT-02`, 3.316 nút / 9.175 cạnh; đối chiếu GDScript đúng đoạn. Không dùng Sprite Forge/Pixelfx cho mesh.

## Tái tạo
Từ `prototypes/vac-low-poly/art`:
```sh
blender -b --python-exit-code 1 --python build_pond_water_inset.py -- /tmp/pond_water_inset.glb
cmp pond_water_inset.glb /tmp/pond_water_inset.glb
blender -b -t 6 --python-exit-code 1 --python preview_pond_water_inset.py -- pond_water_inset.glb /tmp/pond-water-previews
python3 check_pond_water_inset.py pond_water_inset.glb --godot godot --logs-dir /tmp/pond-water-qa
```

Không gắn bản đồ, không kiểm WebGL2 hay máy thật; không push, merge, deploy.
