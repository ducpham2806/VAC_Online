# P2 · Cột gỗ HTX rời · 03/12/2026

Phiếu bàn giao O-W-R cho [mẫu low-poly](../05_ART_AUDIO.md#ar-60--chuyển-hệ-đồ-họa-low-poly-theo-từng-lớp). Bản nền GitHub `8b52149`. Mẫu cột độc lập, không gắn vào bản đồ, không đổi chạm, luật, dữ liệu, giao diện hay bố cục mái/quầy/biển.

## Mẫu

- Tệp `art/htx_timber_post.glb` trong prototype VAC low-poly: kích thước X/Y/Z **0,09 × 1,18 × 0,09 m**, tâm X/Z = 0, đáy Y = 0. Gỗ sẫm có vát cạnh, sáu vật liệu lì, một thân kín, 160 tam giác, 13.612 byte. Không có texture ngoài, xương, chuyển động hoặc va chạm.
- SHA-256: `0b1cca81ed96ff963d87ea9fb92cec6ae30ef6095a30fa8a134c766acb4d3131`.
- Mã nguồn `art/build_htx_timber_post.py` và công cụ chụp `art/render_htx_timber_post.py`; xem hướng dẫn lệnh ở đầu mỗi tệp.

## Kiểm tra và bàn giao

- Design đối chiếu bốn mốc chân cột của prototype. Nếu sau này thay mẫu, kiểm riêng khe sẵn có dưới mái sau (xấp xỉ 3,2 cm tại tâm cột). Lượt này không nối khe hay thay cơ chế nào.
- Art dựng Blender 4.3.2 và tái xuất trùng từng byte. Dev chụp chính model ở 1280 × 720 và 844 × 390 trong cảnh studio.
- QC kiểm kích thước, pivot, vỏ kín, vật liệu, và nhập/khởi tạo GLB trên Godot 4.7.2. Bằng chứng studio không thay cho chạy game, WebGL2 hoặc thử điện thoại.
- Điều phối: Game Studio Agents dùng game-production-scrum, evidence-collector và code-reviewer; Graphify 0.9.105 dựng AST cục bộ và tra HTX, đối chiếu GDScript trực tiếp. Không dùng Sprite Forge/Pixelfx vì đây là mesh tĩnh.
