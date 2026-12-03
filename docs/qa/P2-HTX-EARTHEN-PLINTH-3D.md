# P2 · Bệ đất HTX rời · 03/12/2026

Bàn giao O-W-R theo [AR-60](../05_ART_AUDIO.md#ar-60--chuyển-hệ-đồ-họa-low-poly-theo-từng-lớp) trên nền GitHub `8b52149`. Mẫu độc lập, chưa gắn vào cảnh, không đổi gameplay, vùng bấm, quầy, biển hoặc tuyến phát hành.

- `art/htx_earthen_plinth.glb` trong prototype VAC low-poly: **1,36 × 0,12 × 1,14 m** (X/Y/Z), chân Y0 và tâm X/Z = 0. 170 tam giác, sáu vật liệu đất lì, một vỏ kín; không texture ngoài, collider, xương, chuyển động hay chữ.
- SHA-256: `52046c05f19075a534af80ca6c60b5a4a61d6db59c44c4d8db9b8dbdb171ad26`.
- Design giữ mặt trên 0,12 m so với chân bệ. QC kiểm được cả diện tích bốn vùng 0,09 × 0,09 m dưới cột đồng phẳng; chân cột theo tọa độ mẫu cũ lồng 0,06 m vào bệ. Không suy ra nâng đỡ thực tế, va chạm hoặc chứng nhận tích hợp.
- Art dựng Blender 4.3.2 và tái xuất trùng từng byte. QC nhập/khởi tạo được GLB trong Godot 4.7.2. Kiểm hình trong cảnh thử cách ly; chưa chạy WebGL2, thiết bị thật hoặc cảnh game chính.
- Game Studio Agents: game-production-scrum, evidence-collector và code-reviewer. Graphify 0.9.105 dựng AST cục bộ và tra bệ HTX, đối chiếu GDScript trực tiếp. Không dùng Sprite Forge/Pixelfx cho mesh tĩnh.

Ảnh so sánh 1280 × 720 và 844 × 390 đặt mẫu khối nguyên thủy bên trái, năm loại GLB bên phải: bệ, cột, quầy tre, mái và diềm gỗ. Dùng hướng nhìn từ camera nông trại nhưng đóng khung lại cho ảnh so sánh, ánh sáng studio và chữ xấp xỉ; không phải ảnh chụp trong map. Ba GLB quầy/mái/diềm lấy từ main, cột lấy từ [PR #16](https://github.com/ducpham2806/VAC_Online/pull/16) làm đầu vào riêng (chưa merge), không chép cột sang PR này. Công cụ render nhận đường dẫn cột từ tham số.

Ở ảnh ghép, hai đốm gỗ nhỏ xuất hiện tại chỗ cột trước giao với mái và diềm giao mép ngói thành đường gợn. Đây là điểm cần duyệt lại trước khi gắn cả cụm. Không sửa mái, cột hay diềm trong lượt bệ; không dùng ảnh studio để chốt cách đặt hoặc khả năng đọc chữ trong game.
