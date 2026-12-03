# LT-02 P2 · Thu cá khi Ao đầy bùn rồi tích lại sau vét

MoonCat 01:05 ICT ngày 02/12/2026; main đã đối chiếu `4fe51b8`; nền nhánh `6c2497c`. GP-12/13 và KT-12/13. Không đổi core, kinh tế, art/UI, P1 hoặc DB; không đụng Bếp của Phiên VAC.

- Dùng hồ sơ giả bắt đầu ở trần bùn, hai ô Cá Rô dùng lịch chín thật của bản thử. Thu đúng một ô vẫn trả cá, giữ nguyên trần bùn. Yêu cầu thu lại ngay không được chuyển sang ô bên cạnh đang chín.
- Vét qua Bảng Việc: bùn Ao về 0, Kho thêm xô bùn, ghi nhận đúng công của một lệnh vét (không kiểm gửi lặp lệnh vét). Mở lại bản lưu rồi thu ô cá còn chín: bùn Ao bắt đầu từ 0 lên 1, không trừ thêm thể lực hay đổi số xô.
- Không khẳng định phải đợi ao đầy mới vét, không thử Vịt Cỏ, cho ăn hoặc Kỷ Vật. Chỉ kiểm dữ liệu Bảng Việc/Ao/bản lưu JSON; không đổi hình, chưa render Web hoặc thử điện thoại.
- Chạy `npx vitest run prototypes/p2-pond-full-harvest-refill-dispatch.test.ts`. Game Studio: game-production-scrum đóng phạm vi và tiêu chí; evidence-collector tách dispatcher khỏi hình ảnh; code-reviewer rà độc lập. Graphify 0.9.105 `update .` và `query 'farm-session farm-jobs pond multi harvest fish stock and mud'` trên nguồn tracked (2.662 nút/7.475 cạnh), chỉ AST cục bộ; không bao quát GDScript/SQL.
- Design đối chiếu GP-12/13, Art/UI rà chỉ số Ao và xô trong Bảng Việc, Dev thêm ca, QC thử đối chứng cô lập, Reviewer rà độc lập đạt 2/2. QC bắt đối chứng chặn thu khi Ao đầy và đối chứng không tích bùn lại sau vét. Toàn bộ 540/540; typecheck, build, check:docs đạt. Chưa merge.
