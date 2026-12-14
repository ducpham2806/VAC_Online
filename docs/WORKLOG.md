# Nhật ký công việc

Nhật ký chính duy nhất, giữ ≤ 3 mục mới nhất. Mục cũ nguyên văn ở `docs/archive/` ([trước 10/11](archive/WORKLOG-2026-11-03-VIEC_CAN_LAM-muc-F.md)); tóm tắt bền vững ở [COMPLETED](COMPLETED.md); quy trình ở [WORKFLOW](WORKFLOW.md).

## 14/12/2026 · Web P2 · main `6c49767`
- Đã merge `codex/p2-garden-greens` và push main. [Vercel Preview](https://vac-online-preview-6f3a52bdz-nam-a-uniform.vercel.app/) yêu cầu tài khoản có quyền. Giữ nguyên production.
- CI main, kiểm gói và thử kéo, hủy, gieo lại, tưới trên bản xuất cục bộ ở 844×390 đạt. Hai tệp JS, PCK và Wasm tải từ Preview khớp SHA-256. Chờ thử điện thoại thật.

## 14/12/2026 · Kéo qua luống · codex/p2-garden-greens
- [Bản `922224f`](qa/P2-QUEUE-2026-12-14.md) chọn và xử lý lần lượt các ô Vườn theo GP-02. Có hoạt ảnh cho gieo, tưới, thu cây, cá và trứng.
- Kiểm kiểu, build, 598 Vitest và 28/28 lượt Godot đạt. Chrome hai kích thước đã kiểm kéo, hủy sau ô đầu, gieo lại, tưới, thu và tải lại. Chờ máy thật, chưa merge hay triển khai.

## 14/12/2026 · Đi tới ô rồi làm · codex/p2-garden-greens
- [Bản `b7ee1fc`](qa/P2-WALK-2026-12-14.md) giữ lệnh theo ô tại giao diện đến khi nhân vật tới nơi. Hủy hoặc tải lại lúc đi sẽ bỏ lệnh.
- Đạt kiểm kiểu, build, 597 Vitest, 28/28 lượt Godot. Đã kiểm hủy, tải lại và thả cá trên Chrome hai kích thước. Chờ thử máy thật. Chưa merge, chưa triển khai.
