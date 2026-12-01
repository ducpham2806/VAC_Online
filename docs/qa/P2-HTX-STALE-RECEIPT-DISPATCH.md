# LT-02 · Hồi quy phiếu HTX cũ · 01/12/2026

**Mục tiêu:** theo GP-40 và KT-14, giao đủ hàng thì trừ đúng hàng, thưởng theo phiếu và thay phiếu ở đúng vị trí. Khi mã phiếu trên yêu cầu đã cũ, bộ điều phối P2 không được giao hộ phiếu thay thế, kể cả khi kho đủ hàng.

- Test gọi trực tiếp `createFarmSession` qua `GET /htx/board` và `POST /htx/deliver`, với dữ liệu tổng hợp. Phiếu hiện tại giao được, trả đúng biên nhận và thay mã ở cùng ô. Gửi lại mã cũ phải trả HTTP 200, `ok: false` và bảng hiện tại; không thay đổi dữ liệu xuất của phiên.
- Lưu và khôi phục qua dữ liệu tuần tự hóa trong bộ nhớ. Kiểm mã sai khi đủ hàng, rồi dùng mã đúng làm đối chứng dương. Không mô phỏng cơ sở dữ liệu.
- **Cách chạy:** `npm test -- --no-cache prototypes/p2-htx-stale-receipt-dispatch.test.ts`.
- **Phạm vi:** bộ điều phối P2 cục bộ, không phải endpoint production, click thật, trình duyệt/Godot, thiết bị hay phiên online. Không sửa gameplay, kinh tế, giao diện, P1 hay DB. Phiên VAC giữ phần GLB và kiểm hiển thị riêng.

**O-W-R:** Director chốt phạm vi; playbook `game-designer` để đọc hợp đồng GP-40 và KT-14, `game-qa-playtest` để kiểm qua entry point với đối chứng, `code-reviewer` để rà độc lập. Graphify 0.9.105: AST trên `src/domain src/engine prototypes`, 1096 nút và 3478 cạnh, `query 'htxSnapshot dispatch DELIVER_ORDER boardOf'` truy ra dispatcher, bảng và xử lý giao.

**Bằng chứng:** Dev và Reviewer đều chạy ca tập trung 1/1. Đối chứng trên bản sao bỏ so khớp mã: ca thất bại, mã thoát 1. QC chạy lại trực tiếp: phiếu 1 trừ 3 lúa, cộng 14 vàng và 4 XP, chuyển cùng ô sang phiếu 4 đã đủ hàng; mã cũ không đổi dữ liệu, mã 4 giao được. 554/554 toàn bộ, typecheck, build và kiểm tài liệu đạt. Build còn cảnh báo kích thước gói hiện hữu.

Chưa thấy mâu thuẫn GP-40/KT-14 với dispatcher trong ca này. Chờ kiểm trải nghiệm bấm/gửi lại và bàn giao cho PO; chưa nghiệm thu closed beta.
