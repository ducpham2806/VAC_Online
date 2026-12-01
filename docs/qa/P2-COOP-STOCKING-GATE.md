# LT-02 · Cửa mở Chuồng gà và thả Gà Ri P2

- Hợp đồng: GP-13/14, KT-18/21. P2 Bảng Việc dùng `/work` và `/work/run`; không lấy quy tắc cho ăn hay thu lứa làm tiêu chí ở đây.
- Hồ sơ giả ở cấp mở Gà Ri: trước khi sửa, không có việc thả gà; gửi trước mã việc chưa được cấp bị từ chối và không đổi hồ sơ. Xác nhận sửa trừ 400 vàng và 6 Gỗ, mở 4 ô gà. Mở lại JSON, thả đúng ô bằng chính mã đó trừ 40 vàng một lần. Mã ấy không còn hợp lệ khi ô đã có gà.
- Director khoanh phạm vi LT-02, Design đối chiếu hợp đồng, Art/UI đọc đường gọi và ranh giới panel, Dev viết hồi quy, QC thử đối chứng, Reviewer so phạm vi và bằng chứng. Game Studio: `game-production-scrum`, `evidence-collector`, `code-reviewer`.
- Graphify 0.9.105: AST cục bộ của `bcfd6b5`, `graphify update .`, truy vấn luồng thả và sửa chuồng; 1.161 nút / 3.622 cạnh. Không dùng đồ thị làm bằng chứng Godot chạy.
- Chạy `npm test -- --no-cache prototypes/p2-coop-stocking-gate-reopen.test.ts`. Đây là kiểm dispatcher và JSON giả, không kiểm render, thao tác thật, lưu trữ trình duyệt hoặc thiết bị. Không sửa core, kinh tế, art/UI, module cũ hay DB.
- Rà mã Art/UI: Bảng Việc có bốn ô theo KT-21; phòng Chuồng riêng chỉ biểu diễn hai ô trong mẫu. Cổng mở phòng trên map và cổng thả giống là hai việc khác nhau. Phần hiển thị nhà đổ nát/đã sửa theo GP-14 chưa được đối chiếu bằng ảnh; nếu cần, kiểm hai cỡ màn hình trước khi sửa. Chưa mở lại quyết định cho ăn hoặc phân hữu cơ.
- Kết quả: 563/563 test, typecheck, build, check:docs đạt. Reviewer độc lập chạy 1/1 và kiểm phạm vi; bản thay đổi thử cố tình ẩn việc thả gà trên Bảng Việc sau sửa bị test bắt. Đây không phải bảo đảm chống lặp chung: mã thả hết hiệu lực vì ô đã có gà.
