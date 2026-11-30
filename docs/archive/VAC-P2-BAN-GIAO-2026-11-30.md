# VAC Online · Bàn giao P2 và đối chiếu nhánh · 30/11/2026

- Nền bàn giao: `0677cb5b7d5e4f89868773532be8ba7dd143ff2c` (PR #9). Phần mới là các bản thử đã kiểm sau mốc đó, vẫn tách khỏi game chính.
- [Nhật ký 25 mục](WORKLOG-2026-11-30-P2-BAN-GIAO.md) · [danh sách bản thử](../../prototypes/vac-p2-godot/README.md). Gồm HTX, ruộng/ao/chuồng, NPC, bếp và lưu/mở lại. Bốn thay đổi trong cảnh rời: giảm chuyển động hơi bếp, đọc số phiếu HTX sau thay thế, không phát tim quà cũ, giảm chuyển động dấu nước thu Cá Rô.
- Bản nháp Cải Cúc/Su Hào được lưu cùng importer và đối chiếu cảnh ruộng. Giữ atlas và ảnh đang dùng; kết quả headless không xác nhận hiển thị hình ảnh, thiết bị hay người chơi.
- Theo quyết định PO ngày 30/11, VAC dừng chạy phát triển hourly. Đây không phải quyết định đổi lịch CI riêng, phát hành P2, chạy lại P1-12 hay mở GĐ2 cũ. Không sửa luồng sản phẩm, điều kiện kinh tế, cấu hình deploy, DB hoặc migration.

## Nhánh lịch sử

- `codex/handoff-guide-d1-guards-20261126` đã có bản squash tương đương trên main qua PR #8; không áp hai lần.
- `ccr-3b433aa6-j0jyww`: giữ triển khai kitchen và test mới hơn đã có trên main qua PR #2. Bản 0009 trên nhánh cũ dùng tên cột/hàm và điều kiện khác, xung đột với 0009 trên main; không trộn migration và không thay bản đang dùng.
- `ccr-c07abd44-nwsne9`: giữ riêng lịch sử MVP/GĐ2. Phần chênh sửa kinh tế và thêm một migration số 0016, trong khi main đã có `0016_p1_state_ledger.sql`. Không thay luật, mã chạy, schema hoặc tài liệu chuẩn hiện hành bằng nhánh lịch sử; cần quyết định riêng nếu phục hồi.
- `codex/godot-pwa-cutover-preflight`: PR #4 và nền phát hành đã có. Sáu commit docs phía sau ghi hoạt động P1-12 lịch sử (bàn giao, QA, xuất báo cáo và thu phản hồi), lưu trên nhánh gốc; không chép đè nhật ký và bàn giao hiện hành hoặc diễn giải như kết quả D1. Không có thay đổi runtime cần đưa sang.
- Không xóa nhánh nào. Các thử nghiệm D1 cũ không được bật hoặc đổi nghĩa sau quyết định PO miễn lượt chơi thử.

## Tái kiểm cục bộ
- `npm run check:docs`, `npm run typecheck`, `npm test`. Với từng cảnh, chạy lệnh Godot headless trên bản sao như trong danh sách bản thử, có hồ sơ giả.
- Nhập lại Cải Cúc/Su Hào: `bash prototypes/vac-p2-godot/qa/crop-n01-import/replay.sh`.
- Đối chiếu vị trí ở ruộng và hai đối chứng: `bash prototypes/vac-p2-godot/qa/crop-n01-estate/replay.sh .`.
