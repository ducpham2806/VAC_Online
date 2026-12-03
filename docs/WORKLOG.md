# Nhật ký công việc

Nhật ký chính duy nhất, giữ ≤ 3 mục mới nhất. Mục cũ nguyên văn ở `docs/archive/` ([trước 10/11](archive/WORKLOG-2026-11-03-VIEC_CAN_LAM-muc-F.md)); tóm tắt bền vững ở [COMPLETED](COMPLETED.md); quy trình ở [WORKFLOW](WORKFLOW.md).

## 03/12/2026 · LT-02 · Gom bàn giao VAC P2 · codex/vac-p2-consolidate-dec03 · nền 8b52149
- PO yêu cầu đưa phần đã làm xong lên main. Gom 10 đầu ra đã kiểm gồm bảy PR nguồn, icon Canh, Lò đất và Bàn soạn. Chốt một cây chung để kiểm CI.
- Bàn soạn nhập Godot, kiểm cao độ đặt bát, chân và khoảng trống. Giữ gameplay, P1 và dữ liệu. [Phiếu tổng hợp](qa/P2-REVIEWED-ADDENDUM-2026-12-03.md).

## 01/12/2026 · Gom bản chơi thử P2 · codex/vac-p2-playtest-20261201 · nền cbe967e
- Phục hồi từ bản vá đã bàn giao. Nối năm GLB vào Bếp, Vườn và Ao. Gom hồi quy Bếp/Kho, Điền trang, mùa vụ, Ao, Chuồng, HTX, NPC, bán hàng và Gia Phả. Phục dựng lệnh kiểm 11 tệp Web.
- Typecheck, 527 test, build ứng dụng và kiểm tài liệu đạt. Godot import 115/115, Bếp 63/63, Kho 21/21, Ao 24/24, xác nhận 29/29. Web xuất được và cầu nối Bếp/Kho qua Node VM. Chờ render, WebGL2 và máy thật. [Mục trước nguyên văn](archive/WORKLOG-2026-11-30-P2-EAT-TRANSFER.md).

## 30/11/2026 · Vercel Preview P2 · codex/p2-vercel-preview-20261130 · nền 2af7f20
- Theo QD-43, đã xuất Godot Web từ gói P2, dùng hồ sơ điền trang và kho lưu riêng trong trình duyệt. Vercel Preview READY. Tuyến P1 và URL chính giữ nguyên.
- Chromium WebGL2 qua thao tác Vườn và mở Kho sau tải lại ở 1280×720 và 844×390. Godot native 134/134 mỗi cỡ. Typecheck, 510 test, build và check:docs qua. [Link và phiếu](qa/P2-GOI-MAP-2026-11-30.md#vercel-preview-cho-điện-thoại). Chờ kết quả iPhone và Android thật. PO đã duyệt merge phần đóng gói theo QD-44. [Mục trước nguyên văn](archive/WORKLOG-2026-11-30-P2-WEB-PREVIOUS.md).
