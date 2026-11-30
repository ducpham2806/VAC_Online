# Nhật ký công việc

Nhật ký chính duy nhất, giữ ≤ 3 mục mới nhất. Mục cũ nguyên văn ở `docs/archive/` ([trước 10/11](archive/WORKLOG-2026-11-03-VIEC_CAN_LAM-muc-F.md)); tóm tắt bền vững ở [COMPLETED](COMPLETED.md); quy trình ở [WORKFLOW](WORKFLOW.md).

## 30/11/2026 · Làm rõ lịch Culi O-W-R · nền 6c0b780d
- Cập nhật [bàn giao hiện hành](SESSION-HANDOFF.md) theo xác nhận của PO: Culi chạy mỗi giờ 24/7 thay cho vòng hourly cũ đã dừng. Giữ nguyên tài liệu bàn giao lịch sử.
- Kiểm bằng `npm run check:docs` và rà diff; chỉ đổi tài liệu, không đổi lịch CI, gameplay, dữ liệu hay triển khai. [Mục cũ nguyên văn](archive/WORKLOG-2026-11.md).

## 30/11/2026 · Bàn giao P2 và dừng vòng hourly · nền 0677cb5b
- Gộp các cảnh rời, fixture, bài kiểm và nhật ký đã xác minh sau PR #9. Hình Cải Cúc/Su Hào là bản nháp tham chiếu; không thay nguồn đồ họa đã duyệt hay tuyến P1.
- [Chi tiết tích hợp](archive/VAC-P2-BAN-GIAO-2026-11-30.md) · [Nhật ký các lượt](archive/WORKLOG-2026-11-30-P2-BAN-GIAO.md) · [Mục cũ nguyên văn](archive/WORKLOG-2026-11-30-BAN-GIAO-LUOT-TRUOC.md). Không xác nhận triển khai, thiết bị, migration hay người chơi.

## 29/11/2026 · lượt làm ngay 17:23 ICT · Dấu đã giao phiếu HTX · 67edb074
- LT-02/LT-05/LT-14, GP-40/QD-87: dấu chỉ hiện trên phiếu vừa giao có biên nhận; giữ nguyên phiếu mới.
- 3/3 dispatcher, Godot 39/39; ba đối chứng đỏ. Cảnh thử, không đổi luật, sản lượng gốc, P1 hay bản đang chạy. [Lưu mục cũ](archive/WORKLOG-2026-1129-1600-GP14-MANH-GO-DON-GOC.md).
