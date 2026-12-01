# LT-02 · Hồi quy chờ phiếu HTX sau khi bỏ · 01/12/2026

**Phạm vi:** GP-40, KT-14. Gọi `GET /work`, `POST /work/run` và `GET /htx/board` qua `createFarmSession` thật. Khi bỏ phiếu đang hiện, chỉ đúng ô trống và mốc chờ trong bản lưu thay đổi; không trừ hàng, không cộng vàng/XP. Không thay luật hay số liệu.

- Sau khi khôi phục bản lưu tổng hợp, xin phiếu tại mốc hết chờ trừ 1 ms không điền ô. Hai ô bỏ lệch nhau 37 ms; đồng hồ thử đưa tới từng hạn mà không tự điền ô. Mỗi lần xin chỉ điền ô đến hạn. Hồi thể lực thụ động là cơ chế khác; test dùng fixture đầy thể lực để tách thay đổi HTX. Mã Bỏ của phiếu cũ không được bỏ hộ phiếu hiện tại.
- **Cách chạy:** `npm test -- --no-cache prototypes/p2-htx-skip-cooldown-dispatch.test.ts`.
- **Khác ca cũ:** `p2-htx-clock-reopen-readout` gọi engine trực tiếp; ca này đi qua bảng Việc, mã phiếu và bản lưu của dispatcher. Không xác nhận HTTP socket, UI, lưu online, DB hay thiết bị.

**O-W-R:** `game-designer` xác định điều kiện KT-14, `game-qa-playtest` kiểm sai lệch ở biên đồng hồ, `code-reviewer` kiểm riêng. Graphify 0.9.105 dựng AST theo ref 1110 nút/3513 cạnh và truy `skipOrder refreshOrders workGroups dispatch boardOf ORDER_SKIP_COOLDOWN_MS`.

**Bằng chứng:** Dev và Reviewer độc lập đạt 1/1. QC chạy lại luồng qua dispatcher, gồm đối chứng mã bỏ đúng/sai. Bản sao sửa cho cấp phiếu sớm 1 ms làm test thất bại đúng dự kiến, mã thoát 1. Toàn bộ 557/557, typecheck, build và kiểm tài liệu đạt; build vẫn cảnh báo kích thước gói hiện hữu. Không phát hiện lệch GP-40/KT-14 ở ca HTX này.
