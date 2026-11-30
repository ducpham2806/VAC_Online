# Nhật ký công việc

Nhật ký chính duy nhất, giữ ≤ 3 mục mới nhất. Mục cũ nguyên văn ở `docs/archive/` ([trước 10/11](archive/WORKLOG-2026-11-03-VIEC_CAN_LAM-muc-F.md)); tóm tắt bền vững ở [COMPLETED](COMPLETED.md); quy trình ở [WORKFLOW](WORKFLOW.md).

## 30/11/2026 · Đề xuất thu trứng hai ô P2 · codex/p2-egg-flow-proposal-20261130 · nền 28ba278
- Đối chiếu bàn giao P2, chọn phép thử thu Gà Ri hai ô theo GP-13. Chạy lại 3/3 test biên nhận đúng ô.
- Đề xuất nối nút thu vào dispatcher cục bộ và kiểm ô, kho, dấu khi mở lại ở hai cỡ. Chờ PO duyệt trước khi làm. [Mục cũ nguyên văn](archive/WORKLOG-2026-11-30-EGG-PROPOSAL-PREVIOUS.md).

## 30/11/2026 · Giao phiếu HTX P2 cục bộ · codex/p2-htx-local-flow-20261130 · nền 6c0b780
- PO duyệt. Nút giao phiếu nối dispatcher TypeScript cục bộ; dấu theo biên nhận, từ chối giữ bảng/kho/vàng, đóng mở vẫn đúng phiếu thay.
- Godot render 31/31 ở 1280×720 và 844×390. Hồi quy cảnh rời 39/39 và 55/55 mỗi cỡ. Typecheck, 510 test, build và check:docs qua. Chỉ sửa cảnh P2, giữ luật thưởng, P1 và DB. [Cách chạy](../prototypes/vac-p2-godot/README.md#giao-phiếu-htx-trên-p2-cục-bộ). PO nghiệm thu đạt và duyệt merge vào main. [Mục cũ nguyên văn](archive/WORKLOG-2026-11-30-HTX-LOCAL-PREVIOUS.md).

## 30/11/2026 · Bàn giao P2 và dừng vòng hourly · nền 0677cb5b
- Gộp các cảnh rời, fixture, bài kiểm và nhật ký đã xác minh sau PR #9. Hình Cải Cúc/Su Hào là bản nháp tham chiếu; không thay nguồn đồ họa đã duyệt hay tuyến P1.
- [Chi tiết tích hợp](archive/VAC-P2-BAN-GIAO-2026-11-30.md) · [Nhật ký các lượt](archive/WORKLOG-2026-11-30-P2-BAN-GIAO.md) · [Mục cũ nguyên văn](archive/WORKLOG-2026-11-30-BAN-GIAO-LUOT-TRUOC.md). Không xác nhận triển khai, thiết bị, migration hay người chơi.
