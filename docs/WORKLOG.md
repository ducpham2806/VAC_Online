# Nhật ký công việc

Nhật ký chính duy nhất, giữ ≤ 3 mục mới nhất. Mục cũ nguyên văn ở `docs/archive/` ([trước 10/11](archive/WORKLOG-2026-11-03-VIEC_CAN_LAM-muc-F.md)); tóm tắt bền vững ở [COMPLETED](COMPLETED.md); quy trình ở [WORKFLOW](WORKFLOW.md).

## 03/12/2026 · AR-60 · Gộp cảnh Godot và mẫu VAC · mooncat/vac-remaining-merge-20261203
- Theo yêu cầu PO, gom hai cảnh chỉnh độc lập, một cảnh xem trước cụm Bếp và mẫu bụi cỏ rời vào cùng cây kiểm. Không đổi cảnh khởi động hay gameplay.
- [Phạm vi và phiếu](qa/P2-ART-EDITOR-MERGE-2026-12-03.md). [Mục cũ nguyên văn](archive/WORKLOG-2026-12-03-P2-CONSOLIDATE.md).

## 03/12/2026 · AR-60 · Cảnh Godot chỉnh sửa VAC P2 · mooncat/vac-godot-editable-20261203
- Sau khi gộp PR #27, tạo cảnh bố trí độc lập cho Nông trại và Bếp Củi. Node đặt mẫu dùng GLB và transform lưu trong cảnh; không thay launcher, P1, gameplay hay DB.
- [Cách mở và chỉnh](../prototypes/vac-low-poly/editor/README.md). Bằng chứng kiểm là Godot native headless và mở lại bản đã lưu, không phải nghiệm thu trên thiết bị. [Mục cũ nguyên văn](archive/WORKLOG-2026-12-01-P2-PLAYTEST-EDITABLE-PREDECESSOR.md).

## 03/12/2026 · AR-60 · Gộp các mẫu VAC P2 · mooncat/vac-backlog-merge-20261203
- Theo yêu cầu PO: gộp đầu, ống quần, ống tay áo, hũ đất và khung đỡ mái Bếp Củi. Đối chiếu nhánh và giữ phiếu nghiệm thu riêng. [Phạm vi](qa/P2-ART-BACKLOG-MERGE-2026-12-03.md).
- Mẫu rời, không thay runtime hoặc DB. Tạo cảnh chỉnh riêng sau khi gộp. [Mục cũ nguyên văn](archive/WORKLOG-2026-11-30-P2-VERCEL-FINAL.md).
