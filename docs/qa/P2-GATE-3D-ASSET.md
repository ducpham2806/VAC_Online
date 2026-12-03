# Phiếu QA · Cổng 3D P2 trước/sau sửa

LT-02, GP-14, AR-01/AR-60. **Mẫu 3D độc lập; không gắn bản đồ.** Main nguồn `4fe51b8`; nền riêng MoonCat `5cc534f`.

## Phạm vi và điểm cần quyết
- GP-14 liệt kê Cổng trong thiết kế điền trang. KT-18 và `StructureId`/`REPAIRS` hiện không có GATE trong phạm vi bản thử. Đây là khoảng trống giữa thiết kế rộng và engine hiện tại; không tự đặt giá, vật liệu, trạng thái khóa, tiến trình hay phần thưởng.
- Bản hư và bản sửa cùng đặt tại giữa chân cổng; khoảng giữa hai trụ được giữ thông về mặt hình học. Không hàm ý nhân vật đi được, được mở khóa hay có tương tác. Cần duyệt hình dáng, tọa độ, vùng chạm và hợp đồng trạng thái trước khi nối map.
- Core, kinh tế, phiên bản cũ và DB không đổi. Chỉ bổ sung tài nguyên 3D và công cụ render rời; không thêm UI, VFX, gameplay, collider hay dữ liệu lưu.

## Tự kiểm
Mở `gate_ruined.glb` và `gate_repaired.glb` trong Blender hoặc Godot. Nguồn trong [thư mục art](../../prototypes/vac-low-poly/art/).

```bash
blender --background --python-exit-code 1 --python prototypes/vac-low-poly/art/build_estate_gate.py -- ./gate-out
blender --background --threads 6 --python-exit-code 1 --python prototypes/vac-low-poly/art/render_estate_pair.py -- --asset gate ./gate-out ./gate-preview
```

Ảnh so sánh dùng camera trực giao và cùng ánh sáng trong mỗi cặp, ở 1280×720 và 844×390. Chỉ kiểm model, không phải ảnh màn hình game.

## Số đo và kết quả theo bộ phận
| Bản | Khung X × Y × Z (m) | Tam giác | Dung lượng |
|---|---|---:|---:|
| Trước sửa | 3,168 × 2,791682 × 1,390 | 1.604 | 94.080 byte |
| Sau sửa | 3,168 × 2,791682 × 1,390 | 1.912 | 109.624 byte |

- Design/Economy: GP-14 rộng hơn KT-18/bản thử; không thêm GATE. Art: hai model và nguồn Blender 4.3.2. Dev: bốn ảnh render từ chính các GLB ở hai cỡ; công cụ mới chạy được với cả bộ Giếng mà không sửa công cụ cũ; cả bốn ảnh Giếng khớp từng pixel so với công cụ trước.
- QC: Godot 4.7.2 nhập/mở 2/2; đáy Y=0, tâm và kích thước X/Z khớp, một mesh mỗi mẫu, không URI ngoài, va chạm, hoạt ảnh hay phát sáng. 9/9 tia thử xuyên khoảng giữa trên mỗi mẫu; không suy ra khoảng đi thật. Đối chứng hình quá cỡ/chặn giữa và URI ngoài bị loại.
- Reviewer độc lập duyệt ứng viên `32f13b0`: xuất lại đúng byte cả hai, xem đủ bốn ảnh và không phát hiện điểm cản trở cho mẫu độc lập.
- Typecheck, build, kiểm docs và 548/548 test trên nhánh MoonCat đạt. Chưa gắn map, chưa kiểm vùng chạm/luồng sửa, WebGL2 hoặc iPhone/Android. Chưa push/merge/deploy.
- Graphify 0.9.105 AST trên nền 3.174 nút / 8.632 cạnh. Game Studio: `game-production-scrum` để chốt phạm vi, `evidence-collector` để phân biệt ảnh/đo nhập, `code-reviewer` để rà độc lập. Không dùng Sprite Forge/Pixelfx cho mesh.
