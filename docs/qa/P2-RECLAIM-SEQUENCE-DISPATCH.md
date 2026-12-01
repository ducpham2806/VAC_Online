# LT-02 · Khai hoang lần lượt và kiểm đủ vàng qua bảng Việc · 01/12/2026

**Phạm vi:** GP-14 và KT-15; không thay luật hay giá. Gọi `GET /work` và `POST /work/run` qua `createFarmSession` thật. Chỉ vùng kế tiếp được đưa ra. Yêu cầu nhảy vùng hoặc dùng mã cũ không được trừ vàng/thể lực hay mở thêm ô. Sau vùng 1, thiếu đúng 1 vàng không được mở vùng 2; đủ đúng giá mở được, trừ đúng vàng/thể lực và giữ nguyên các ô đã có.

- **Cách chạy:** `npm test -- --no-cache prototypes/p2-reclaim-sequence-dispatch.test.ts`.
- **Khác ca cũ:** ca xác nhận trước đó kiểm không mất chi phí khi chưa xác nhận lần đầu. Ca này gửi xác nhận hợp lệ để kiểm thứ tự, giá biên và replay qua bản lưu bộ nhớ; không xác nhận bố cục/nút bấm, HTTP socket, DB online hoặc thiết bị.
- **O-W-R:** Design đối chiếu GP-14/KT-15, Dev viết ca, QC kiểm độc lập và Reviewer rà cuối. Game Studio: `game-designer`, `game-qa-playtest`, `code-reviewer`. Graphify 0.9.105 dựng AST cùng ref 1120 nút/3530 cạnh, truy `reclaimRegion reclaimCost RECLAIM_REGIONS workGroups dispatch`.

**Quan sát dữ liệu:** `reconcileSliceSave` có thể nhóm lại ô đất trước ô ao sau khi mở bản lưu hoặc khi dispatcher chạy chuẩn hóa. Đối chiếu từng ô theo ID qua bước chuẩn hóa. Với bản lưu đã chuẩn hóa, ca thiếu vàng so toàn bộ dữ liệu trước/sau; thứ tự mảng không phải thay đổi đất hoặc mất dữ liệu.

**Bằng chứng:** Dev 3/3 (gồm kiểm xác nhận cũ), Reviewer độc lập 1/1. QC chạy dispatcher với giá đúng 500/625, hai vùng thêm 8/14 ô, mỗi lần tốn 5 thể lực; sửa riêng bản đối chứng để cho trả thiếu 1 vàng thì phép kiểm bắt được. Toàn bộ 558/558, typecheck, build và kiểm tài liệu đạt. Không thấy lệch GP-14/KT-15. Chưa kiểm phần bản đồ làm mờ vùng kế tiếp.
