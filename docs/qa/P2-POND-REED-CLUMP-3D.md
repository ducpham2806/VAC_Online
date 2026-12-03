# AR-60 / LT-02 · Bụi cỏ bờ ao 3D · 03/12/2026

Một mẫu trang trí P2 rời, năm phiến lá thuôn. Không phải sen, bụi lá bản rộng, cây trồng, vật phẩm hay vùng tương tác. Không gắn vào cảnh chơi hoặc cảnh Godot chỉnh riêng, không đổi P1, gameplay, kinh tế, hitbox, dữ liệu hoặc DB.

- **Director:** giữ phong cách 3D low-poly Việt Nam ấm theo [AR-01/60](../05_ART_AUDIO.md), tách duyệt mẫu khỏi duyệt lắp cảnh.
- **Art:** [GLB](../../prototypes/vac-low-poly/art/pond_reed_clump.glb) và [nguồn Blender](../../prototypes/vac-low-poly/art/build_pond_reed_clump.py). Khung bao 0,396 × 0,542 × 0,313 m, chân Y=0. 480 tam giác, 42.324 byte; SHA-256 `bdac9bb4335ccd42cf544fbaf2b212b3fe709851ba9da3cc4af0279dca78b05f`. Vật liệu mờ, bốn lá ngoài giao lá trung tâm ở gốc trong kiểm tra tam giác. Không texture, rig hay chuyển động.
- **Design:** [Ao tương tác](../../prototypes/vac-p2-godot/Godot-Thu-Trung-Hai-O/PondArt.gd#L41) đã có ba cụm cỏ hình khối. Không cộng thêm lên những cụm đó. Ở [sa bàn](../../prototypes/vac-low-poly/farm.gd#L276), hai điểm so thử ngoài mép đá/nước là `(5.21,.14,2.68)` và `(3.34,.14,4.26)`. Khung bao dưới 0,40 m ở cả X và Z; hai điểm tránh mép đất, nước, đá, cầu, đường, ruộng và vùng bấm theo hình học nguồn. Đây là đề xuất kiểm bố cục, chưa gắn hoặc kiểm vật che từ camera.
- **Dev:** [dựng góc studio](../../prototypes/vac-low-poly/art/preview_pond_reed_clump.py) 1280×720 và 844×390. Ảnh studio không phải ảnh trong game.
- **QC:** [kiểm GLB và Godot](../../prototypes/vac-low-poly/art/check_pond_reed_clump.py). 5 lá kín và có chóp thuôn, gốc đều ở Y=0; Godot 4.7.2 nhập lạnh, chặn 7/7 mẫu sai; xác minh các giao điểm với lá trung tâm bên trên mặt đất. Typecheck, 546/546 test, build và check:docs đạt. Không suy từ nhập headless thành nghiệm thu WebGL2 hoặc thiết bị thật.

Graphify 0.9.105: dựng từ cây main `42e23157`, 4.239 nút, 11.470 cạnh; truy vấn `AR-60 pond bank decoration reeds farm.gd lotus dock styles`, đối chiếu lại mã. Game Studio Agents: `game-production-scrum` chốt phạm vi, `evidence-collector` xác minh ảnh và nhập model, `code-reviewer` kiểm ứng viên. Không dùng Sprite Forge/Pixelfx cho mesh tĩnh. Asset Canvas chỉ kiểm ngoại tuyến, chưa mở trong app OhMyGame.

Tái lập từ gốc repo với Blender 4.3.2 và Godot 4.7.2:

```bash
ART=prototypes/vac-low-poly/art
OUT=$(mktemp -d)
blender -b --python-exit-code 1 --python "$ART/build_pond_reed_clump.py" -- "$OUT/reed.glb"
cmp "$OUT/reed.glb" "$ART/pond_reed_clump.glb"
blender -b --python-exit-code 1 --python "$ART/preview_pond_reed_clump.py" -- "$ART/pond_reed_clump.glb" "$OUT/preview"
python3 "$ART/check_pond_reed_clump.py" "$ART/pond_reed_clump.glb" --godot godot
```
