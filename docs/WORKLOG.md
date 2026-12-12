# Nhật ký công việc

Nhật ký chính duy nhất, giữ ≤ 3 mục mới nhất. Mục cũ nguyên văn ở `docs/archive/` ([trước 10/11](archive/WORKLOG-2026-11-03-VIEC_CAN_LAM-muc-F.md)); tóm tắt bền vững ở [COMPLETED](COMPLETED.md); quy trình ở [WORKFLOW](WORKFLOW.md).

## 12/12/2026 · Lập kế hoạch từ main · codex/vac-plan-20261212
- Đối chiếu `3f9ca32` với gói Preview, script xuất Web, kiểm trình duyệt, phiếu QA và cổng P1-12. Bài kiểm quà bị ghét trên nhánh local trùng nội dung trên main.
- [Kế hoạch E1–E3](../VIEC_CAN_LAM.md#e1-kiểm-bản-web-p2-hiện-tại--ready) ưu tiên kiểm thao tác Web và Kho sau khi tải lại. Đối chiếu D1 riêng khi có mã thật. Bản Windows dùng CRLF làm lệch kiểm tra bản ghim, kiểm lại trên bản LF từ Git.
- Chỉ lập kế hoạch. Chưa chạy game, thu số liệu, đổi luật, áp DB hay triển khai. Điểm tiếp tục là E1. [Mục cũ nguyên văn](archive/WORKLOG-2026-12.md).

## 03/12/2026 · AR-60 · Gộp sáu mẫu 3D đã duyệt · mooncat/vac-reviewed-batch-20261203-2126
- Theo yêu cầu PO, gộp #31 Cỏ bờ ao lay gió, #32 Khóm tre, #33 Bụi hoa, #34 Cải Xanh, #36 Ngô Nếp và Mẹt Tre từ `84e8662`. Giữ nguyên GLB, nguồn Blender và phiếu QA.
- Chỉ thêm asset rời và bằng chứng. Không sửa cảnh Godot, luật chơi hay cơ sở dữ liệu. [Nhật ký sáu nguồn](archive/WORKLOG-2026-12-03-P2-SIX-ASSET-BATCH.md).

## 03/12/2026 · AR-60 · Gộp mẫu mái và sàn Bếp · codex/vac-kitchen-assets-batch-dec03
- Theo yêu cầu PO, gom [Mái ngói](qa/P2-KITCHEN-CLAY-ROOF.md) từ `2eb997a` và [Sàn đất nện](qa/P2-KITCHEN-EARTHEN-FLOOR.md) từ `b4da62d`. Giữ nguyên GLB, nguồn Blender, ảnh và hai checker đã duyệt.
- Godot nhập hai GLB cùng dự án thử và đối chiếu vị trí tham chiếu. Hai mẫu còn rời, chờ duyệt tiếp giáp và độ che trong cảnh. [Mục cũ nguyên văn](archive/WORKLOG-2026-12-03-P2-ASSET-MERGE.md).
