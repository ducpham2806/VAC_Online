# Phiếu QA · Giếng 3D P2 trước/sau sửa

Phạm vi LT-02, GP-14, AR-01/AR-60. Đây là **mẫu 3D độc lập**, chưa nối map, không phải bản chơi thử. Main nguồn `4fe51b8`; nền làm việc MoonCat `d74c088`.

## Phạm vi và đối chiếu
- GP-14 mô tả hạng mục đổ nát và sửa chữa; AR-60 yêu cầu tài nguyên chỉnh sửa, giữ neo và trạng thái engine sau khi tích hợp. Cảnh Bụi Đá Sửa Giếng cũ minh họa biên nhận bằng PNG, không thay cho mô hình Giếng 3D.
- Core: không thay cách tưới hoặc sửa. Kinh tế: giữ KT-18. Art/UI: chỉ hai mẫu Giếng, không thay giao diện/vùng chọn. Module cũ: giữ nguyên sprite P1 và cảnh hiệu ứng cũ. DB/save: không đụng.
- Map vuông low-poly chưa có điểm gắn cho Giếng. Đó là phần trình bày còn thiếu, không phải bằng chứng mâu thuẫn luật. Khi nối phải lấy trạng thái sửa từ engine, không suy từ hiệu ứng, lòng nước hay nút khả dụng.

## Tự kiểm
Mở trực tiếp `well_ruined.glb` và `well_repaired.glb` trong Blender hoặc Godot. Các mô hình tại [thư mục asset điền trang](../../prototypes/vac-low-poly/art/estate/).

```bash
blender --background --python-exit-code 1 --python prototypes/vac-low-poly/art/build_estate_well.py -- ./well-out
blender --background --threads 6 --python-exit-code 1 --python prototypes/vac-low-poly/art/render_well.py -- ./well-out ./well-preview
```

Ảnh 1280×720 và 844×390 dùng cùng camera/ánh sáng cho hai trạng thái trong từng cỡ. Đọc miệng sứt và gạch vụn so với miệng nguyên và lòng nước. Hai cỡ này kiểm **model**, không kiểm bố cục hay thao tác trong game.

## Bằng chứng và bàn giao
| Bản | Khung X × Y × Z (m) | Tam giác | Dung lượng |
|---|---|---:|---:|
| Trước sửa | 1,58 × 1,150628 × 1,58 | 756 | 45.108 byte |
| Sau sửa | 1,58 × 1,532500 × 1,58 | 1.144 | 65.836 byte |

- Art: hai GLB và nguồn Blender 4.3.2; xuất lại trùng từng byte. Dev: bốn ảnh render từ chính hai GLB, tách khỏi map. Design/Economy: đối chiếu GP-14, AR-60, KT-18 và VFX PNG cũ, không đổi luật.
- QC: Godot 4.7.2 nhập và mở 2/2; đáy Y=0, tâm và kích cỡ X/Z trùng nhau. Không collider, hoạt ảnh, vật liệu phát sáng hay tệp ngoài. Đối chứng sai cỡ/lệch cặp và URI ngoài bị loại.
- Graphify 0.9.105 chỉ AST, 3.147 nút / 8.587 cạnh trên nền. Playbook Game Studio: `game-production-scrum` chốt việc và bằng chứng; `evidence-collector` tách ảnh và đo nhập; `code-reviewer` kiểm độc lập. Sprite Forge/Pixelfx không dùng vì không tạo mesh cho gói này.
- Reviewer độc lập kiểm ứng viên `118d947`: tái xuất đúng byte cả hai, xem đủ bốn ảnh và không phát hiện lỗi cản trở. Typecheck, test 548/548 trên nền MoonCat, build và check:docs đều đạt.
- Chưa gắn model vào map, chưa kiểm vị trí/vùng chạm và luồng sửa trên màn hình, WebGL2 hoặc iPhone/Android. Không push, merge hay deploy. Cần duyệt hình dáng và chốt neo map trước khi nối hai trạng thái.
