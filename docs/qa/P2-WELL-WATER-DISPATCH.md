# LT-02 · Sửa Giếng và tưới loạt qua bảng Việc · 01/12/2026

**Phạm vi:** GP-11, GP-14, KT-18. Kiểm trực tiếp `createFarmSession`, `GET /work` và `POST /work/run` với bản lưu giả. Trước khi sửa Giếng, mã tưới loạt không được cấp và yêu cầu mã chưa khả dụng không đổi trạng thái. Sau sửa có xác nhận, tưới loạt chỉ tưới các ô đang lớn đủ điều kiện; không trừ vàng/thể lực cho tưới và không áp lại khi không còn ô hợp lệ.

- **Cách chạy:** `npm test -- --no-cache prototypes/p2-well-water-dispatch.test.ts`.
- **Khác ca cũ:** ca engine kiểm sửa Giếng giữa batch; lượt này kiểm danh sách việc và gọi thật qua dispatcher. Không xác nhận thao tác kéo/ngón tay, HTTP socket, lưu online, DB hoặc thiết bị.
- **O-W-R:** Design/Dev/QC song song, Reviewer phản biện độc lập. Game Studio: `game-designer`, `game-qa-playtest`, `code-reviewer`. Graphify 0.9.105 AST cùng ref (1129 nút/3553 cạnh), truy `workGroups performWork dispatch water WELL_LOCKED_WATER_PER_BATCH repair`.

**Bằng chứng:** đúng hai ô còn hạn chín được rút 15% thời gian còn lại và cộng hai lần tưới. Ô đã tưới, chín hoặc không đủ điều kiện giữ nguyên. Mã tưới loạt bị từ chối trước sửa và sau khi đã tưới hết các ô phù hợp, cả sau dựng lại phiên. Bản sao cố tình bỏ điều kiện Giếng thất bại đúng kỳ vọng. 559/559 toàn repo, typecheck, build và kiểm tài liệu đạt. Không kiểm giới hạn 12 ô/lượt kéo hoặc giới hạn nút P2, không thay tài liệu KT-16.
