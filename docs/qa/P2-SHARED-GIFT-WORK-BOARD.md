# LT-02 · Quà Lúa Nước dùng chung trong Bảng Việc P2

- Hợp đồng: GP-50, KT-19. Dữ liệu giả bắt đầu có đúng 1 Lúa Nước và cây chín sẵn cùng ngày Việt Nam. Bảng Việc phải đọc chung lượng tồn chứ không giữ kho độc lập cho từng NPC.
- Tặng Lúa Nước cho Bác Bảy: Kho 1→0, Bác +80. Hai dòng tặng lúa không còn trong bảng; yêu cầu đã lấy trước đó của Cô Hương bị từ chối mà hồ sơ không đổi, kể cả sau khi mở lại JSON. Việc bị từ chối không tính là lượt quà của Cô.
- Thu lúa qua Bảng Việc trong cùng ngày; lựa chọn của Cô Hương xuất hiện lại. Gửi chính yêu cầu cũ giờ hợp lệ: Cô +30 (quà thường), chỉ trừ 1 lúa. Gửi lại sau khi nhận không trừ thêm dù Kho còn lúa. Đây là giới hạn mỗi NPC mỗi ngày, không phải bảo đảm chống gửi lặp chung.
- O-W-R: Design đối chiếu GP-50/KT-19; Art/UI kiểm đường chiếu Bảng Việc từ tồn kho; Dev thêm test; QC đối chứng; Reviewer độc lập. Game Studio: `game-production-scrum`, `evidence-collector`, `code-reviewer`. Graphify 0.9.105 AST nền `ac1fe41`, 1.219 nút / 3.719 cạnh, truy vấn quà và Kho NPC.
- Chạy `npm test -- --no-cache prototypes/p2-npc-shared-gift-board.test.ts`. Phạm vi chỉ dispatcher và mở lại JSON giả, không chứng minh WebGL2, ảnh, bấm nút, browser storage hoặc thiết bị thật. Luật chơi, kinh tế, UI, module cũ và DB giữ nguyên.
- QC: bản gốc đạt; bản đối chứng cố tình hiện quà khi Kho bằng 0 bị bắt, dù engine vẫn từ chối và sáu ca cũ vẫn qua. Rà mã cũng thấy giao diện có thể hiện lại quà cho NPC đã nhận trong ngày khi Kho có thêm; engine vẫn giữ giới hạn. Không khóa hoặc sửa hành vi hiển thị đó trong ca mới.
- Tổng kiểm: 528/528 test, typecheck, build ứng dụng và check:docs đạt. Bản vá cục bộ nối sau sửa ví dụ GP-20, chưa push/merge/deploy.
