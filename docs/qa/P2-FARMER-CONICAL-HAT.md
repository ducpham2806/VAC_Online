# P2 · Nón lá 3D · 03/12/2026

**Phạm vi:** AR-60, LT-02. Tài sản rời dùng để duyệt hình nón của mẫu Điền chủ. Không đổi core, kinh tế, UI, module đang chạy hay DB; không tạo vật phẩm trang bị. Nhánh `mooncat/vac-farmer-conical-hat-20261203-1105`.

| Vai trò | Bằng chứng |
|---|---|
| Director | Chốt vành ở gốc Y=0, lòng nón thật, dáng low-poly mờ; không gắn nhân vật. Game Studio Agents: game-production-scrum (phạm vi), evidence-collector (import và render), code-reviewer (rà độc lập). |
| Design | Đối chiếu cone mẫu trong `farm.gd` `_farmer`. Cone .72 × .34 × .72 m có gốc giữa và xoay Euler (−.12, 0, .10). Nếu ghép sau, phải đổi sang gốc vành bằng `C − R(0,.17,0)`, xấp xỉ (−.2330, 1.1421, 1.2402) trong cảnh mẫu; kiểm giao với phần trên của đầu. Không giữ một nón thứ hai. |
| Art | Blender → GLB .72 × .34 × .72 m, 624 tam giác, 42.068 byte, lòng rỗng, ba đường vòng, không texture ngoài, rig hay hoạt ảnh. SHA-256 `7832f7b741144a8a6a19398df48636f73265dcc1796b143d45e902bf2f8bcd5f`. |
| Dev | Studio riêng 1280×720 và 844×390, thêm góc nhìn lòng nón 640×480. Không phải ảnh trong game. |
| QC | Godot 4.7.2 nhập lạnh đạt; 9 tia từ dưới trúng mặt trong ở 0,295–0,315 m. Mẫu nón bịt đáy và sáu mẫu lỗi khác bị loại; Blender xuất lại trùng từng byte. |

## Tái tạo

Graphify 0.9.105 chạy AST ở gốc bản nền sạch bằng `bash scripts/graphify-build.sh --force` và `graphify query 'farm scenery courtyard decorative boundary path bridge AR-60 props'`: 3.877 nút, 10.500 cạnh. Đọc GDScript gốc để kiểm lại. Không dùng Pixelfx/Sprite Forge vì đây là mesh.

Từ gốc checkout. Dùng Blender 4.3.2, Godot 4.7.2; đặt `GODOT_BIN` nếu Godot chưa nằm trong PATH.

```sh
cd prototypes/vac-low-poly/art
blender -b -t 4 --python-exit-code 1 -P build_farmer_conical_hat.py -- /tmp/farmer-hat-replay.glb
cmp farmer_conical_hat.glb /tmp/farmer-hat-replay.glb
python3 check_farmer_conical_hat.py farmer_conical_hat.glb --godot "${GODOT_BIN:-godot}"
blender -b -t 6 --python-exit-code 1 -P preview_farmer_conical_hat.py -- farmer_conical_hat.glb /tmp/farmer-hat-preview --underside
```

Typecheck, Vitest 544/544, build và check:docs đạt (build có cảnh báo kích thước chunk đã biết).

**Chờ:** nếu được duyệt ghép, tính lại điểm neo theo gốc vành, kiểm vành cắt đầu/mặt trong cảnh thực. Chưa kiểm vận động, WebGL2, thiết bị hay deploy.
