# VAC P2 · Bờ đất Ao 3D

**LT-02 / AR-60, 03/12/2026.** Mẫu rời, chưa gắn. Main đối chiếu `4fe51b8e5335291d2697fd5344b09a0ff77eeb79`.

## Phạm vi
- Director: bờ đất vàng nâu mờ, một khối kín phủ dưới mặt nước. Không kèm GLB nước/đá/sen/cá/ván và không đổi gameplay, vùng bấm, HUD, P1, DB hay kinh tế.
- Design: [`farm.gd`](../../prototypes/vac-low-poly/farm.gd#L276-L280) bờ 24 cạnh, phủ 4.52 × 3.42 m, dày .17 m, đáy 97% so với cap. Gốc đáy giả định ở `(2.65,.065,2.30)`; mặt bờ .235. Đặt mẫu nước cũ cao +.150 so với gốc bờ để giữ đáy nước .215, lồng .020 vào bờ. Mặt nước không bị đổi; dải bờ theo trục chừa .135/.105 m mỗi bên. Cỏ .140 che một phần bờ; phải thử lối Tây, sàn và đá viền trong cảnh nếu tích hợp.
- Art: Blender 4.3.2 xuất lại trùng từng byte. Một GLB bờ kín với 240 tam giác, 12.564 byte, bốn vật liệu mờ, đáy Y=0. SHA-256 `81dc91c7a110243f6873309477a1cb9e02b68cdfe507b2ac9fdd44fa0cc92b48`.
- Dev: ảnh ghép thử GLB bờ mới và GLB mặt nước đã bàn giao, trên nền studio ở hai độ phân giải; không phải map hay phép kiểm vùng bấm.
- QC: một lưới kín; kiểm 24 cạnh, đáy 97%, 48 tia trong đĩa; Godot 4.7.2 nhập và tạo instance. Ở ghép mẫu, bề rộng bờ tối thiểu theo mép đa giác .104386 m và nước lồng .020 m. Đây là phép đo ghép hai mẫu, không thử trên farm.
- Tool: Game Studio Agents `game-production-scrum`, `evidence-collector`, `code-reviewer`; Graphify 0.9.105 AST mới, `scripts/graphify-build.sh --force`, query `P2 pond earth bank _pond edge bc9a66 AR-60 LT-02`, 3.349 nút / 9.266 cạnh; xác minh đúng đoạn GDScript. Không dùng Sprite Forge/Pixelfx cho mesh.

## Tái tạo độc lập
Từ `prototypes/vac-low-poly/art` với Blender 4.3.2:
```sh
blender -b --python-exit-code 1 --python build_pond_earth_bank.py -- /tmp/pond_earth_bank.glb
cmp pond_earth_bank.glb /tmp/pond_earth_bank.glb
python3 check_pond_earth_bank.py pond_earth_bank.glb --godot godot --logs-dir /tmp/pond-bank-qa
```
Để dựng lại hai ảnh ghép, dùng GLB mặt nước từ gói 02:05 (SHA-256 `22aa03330ee48fae16cffb87e790b6ad8356f20402828cdf8459ad4a933dd976`), không có bản trùng của file đó trong gói bờ:
```sh
blender -b -t 6 --python-exit-code 1 --python preview_pond_earth_bank.py -- pond_earth_bank.glb /path/to/pond_water_inset.glb /tmp/pond-bank-preview
python3 check_pond_earth_bank.py pond_earth_bank.glb --water /path/to/pond_water_inset.glb --godot godot
```

Không gắn bản đồ, không kiểm WebGL2 hay thiết bị thật; không push, merge, deploy.
