# Nhật ký công việc

Nhật ký chính duy nhất, giữ ≤ 3 mục mới nhất. Mục cũ nguyên văn ở `docs/archive/` ([trước 10/11](archive/WORKLOG-2026-11-03-VIEC_CAN_LAM-muc-F.md)); tóm tắt bền vững ở [COMPLETED](COMPLETED.md); quy trình ở [WORKFLOW](WORKFLOW.md).

## 03/12/2026 · LT-02/AR-60 · Cảnh xem trước Asset Bếp · codex/p2-kitchen-asset-scene-dec03 · nền 56ed10b
- Ghép Khung gỗ, Lò đất, Bàn soạn và Hũ đất trong cảnh Editor riêng theo bốn điểm đặt của Bếp. [Cách mở cảnh](qa/P2-KITCHEN-ASSET-REVIEW.md).
- Chạy Godot headless đúng scene; kiểm bốn neo và khung camera hai cỡ, bắt bản dịch Hũ. Blender render studio hai cỡ. Typecheck, 546 test, build và check:docs đạt.
- Chờ duyệt góc nhìn và độ che trước khi đặt vào luồng chơi.

## 03/12/2026 · AR-60 · Gộp các mẫu VAC P2 · mooncat/vac-backlog-merge-20261203
- Theo yêu cầu PO: gộp đầu, ống quần, ống tay áo, hũ đất và khung đỡ mái Bếp Củi. Đối chiếu nhánh và giữ phiếu nghiệm thu riêng. [Phạm vi](qa/P2-ART-BACKLOG-MERGE-2026-12-03.md).
- Mẫu rời, không thay runtime hoặc DB. Tạo cảnh chỉnh riêng sau khi gộp. [Mục cũ nguyên văn](archive/WORKLOG-2026-11-30-P2-VERCEL-FINAL.md).

## 03/12/2026 · LT-02 · Gom bàn giao VAC P2 · codex/vac-p2-consolidate-dec03 · nền 8b52149
- PO yêu cầu đưa phần đã làm xong lên main. Gom 10 đầu ra đã kiểm gồm bảy PR nguồn, icon Canh, Lò đất và Bàn soạn. Chốt một cây chung để kiểm CI.
- Bàn soạn nhập Godot, kiểm cao độ đặt bát, chân và khoảng trống. Giữ gameplay, P1 và dữ liệu. [Phiếu tổng hợp](qa/P2-REVIEWED-ADDENDUM-2026-12-03.md).
