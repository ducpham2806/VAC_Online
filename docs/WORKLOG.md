# Nhật ký công việc

Nhật ký chính duy nhất, giữ ≤ 3 mục mới nhất. Mục cũ nguyên văn ở `docs/archive/` ([trước 10/11](archive/WORKLOG-2026-11-03-VIEC_CAN_LAM-muc-F.md)); tóm tắt bền vững ở [COMPLETED](COMPLETED.md); quy trình ở [WORKFLOW](WORKFLOW.md).

## 30/11/2026 · Giao phiếu HTX dùng chung kho trên map P2 · codex/p2-square-farm-htx-20261130 · nền a15f41f
- QD-38: PO nghiệm thu Vườn. Nối HTX vào map, thu lúa, cá và trứng rồi giao qua engine trong cùng hồ sơ. Dấu nằm ở biên nhận, phiếu mới thay đúng ô.
- Godot HTX 45/45 ở mỗi cỡ 1280×720 và 844×390, hồi quy cả ba khu và HTX độc lập qua. Typecheck, 510 test, build và check:docs qua. [Phiếu nghiệm thu](qa/P2-HTX-MAP-2026-11-30.md). Giữ P1 và luật thưởng. Chờ nghiệm thu HTX trên map, chưa merge. [Mục trước nguyên văn](archive/WORKLOG-2026-11-30-HTX-MAP-PREVIOUS.md).

## 30/11/2026 · Nối thu hoạch lúa vào khu Vườn P2 · codex/p2-square-farm-garden-20261130 · nền 76c2d00
- QD-37: PO nghiệm thu Ao. Nối hai ô đất Vườn vào dispatcher chung. Thu lúa trả sản lượng và đất trống theo engine. Về map rồi mở Vườn đọc lại cùng hồ sơ.
- Godot đạt Vườn 25/25, Ao 26/26 và Chuồng 22/22 ở mỗi cỡ. Typecheck, 510 test, build và check:docs qua. [Phiếu nghiệm thu](qa/P2-THU-LUA-2026-11-30.md). Giữ P1 và luật thu. Chờ PO nghiệm thu khu Vườn, chưa merge. [Mục trước nguyên văn](archive/WORKLOG-2026-11-30-GARDEN-FLOW-PREVIOUS.md).

## 30/11/2026 · Nối thu Cá Rô Đồng vào khu Ao P2 · codex/p2-square-farm-pond-20261130 · nền 838aae9
- QD-36: PO nghiệm thu map vuông và Chuồng. Khu Ao có ba ô theo engine, dùng chung phiên dữ liệu thử với Chuồng. Thu trả lượng cá vào kho, lịch kế và bùn theo luật hiện có.
- Godot đạt Ao 26/26, Chuồng tích hợp 23/23 và Chuồng riêng 49/49 ở 1280×720 và 844×390. Typecheck, 510 test, build và check:docs qua. [Cách mở và kiểm](../prototypes/vac-low-poly/README.md). Giữ P1 và luật thu. Chờ PO nghiệm thu khu Ao, chưa merge. [Mục trước nguyên văn](archive/WORKLOG-2026-11-30-POND-FLOW-PREVIOUS.md).
