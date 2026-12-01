# Nhật ký công việc

Nhật ký chính duy nhất, giữ ≤ 3 mục mới nhất. Mục cũ nguyên văn ở `docs/archive/` ([trước 10/11](archive/WORKLOG-2026-11-03-VIEC_CAN_LAM-muc-F.md)); tóm tắt bền vững ở [COMPLETED](COMPLETED.md); quy trình ở [WORKFLOW](WORKFLOW.md).

## 01/12/2026 · Gom bản chơi thử P2 · codex/vac-p2-playtest-20261201 · nền cbe967e
- Phục hồi từ bản vá đã bàn giao. Nối năm GLB vào Bếp, Vườn và Ao. Gom hồi quy Bếp/Kho, Điền trang, mùa vụ, Ao, Chuồng, HTX, NPC, bán hàng và Gia Phả. Phục dựng lệnh kiểm 11 tệp Web.
- Typecheck, 527 test, build ứng dụng và kiểm tài liệu đạt. Godot import 115/115, Bếp 63/63, Kho 21/21, Ao 24/24, xác nhận 29/29. Web xuất được và cầu nối Bếp/Kho qua Node VM. Chờ render, WebGL2 và máy thật. [Mục trước nguyên văn](archive/WORKLOG-2026-11-30-P2-EAT-TRANSFER.md).

## 30/11/2026 · Vercel Preview P2 · codex/p2-vercel-preview-20261130 · nền 2af7f20
- Theo QD-43, đã xuất Godot Web từ gói P2, dùng hồ sơ điền trang và kho lưu riêng trong trình duyệt. Vercel Preview READY. Tuyến P1 và URL chính giữ nguyên.
- Chromium WebGL2 qua thao tác Vườn và mở Kho sau tải lại ở 1280×720 và 844×390. Godot native 134/134 mỗi cỡ. Typecheck, 510 test, build và check:docs qua. [Link và phiếu](qa/P2-GOI-MAP-2026-11-30.md#vercel-preview-cho-điện-thoại). Chờ kết quả iPhone và Android thật. PO đã duyệt merge phần đóng gói theo QD-44. [Mục trước nguyên văn](archive/WORKLOG-2026-11-30-P2-WEB-PREVIOUS.md).

## 30/11/2026 · Gói nghiệm thu map P2 · codex/p2-square-farm-bundle-20261130 · nền ff87596
- QD-41: PO nghiệm thu ăn Cơm Trắng và yêu cầu gom lượt. Bảng Việc nối trồng, tưới, bùn, điền trang, HTX, Nồi Đất, NPC và Gia Phả vào cùng phiên thử.
- Godot đạt 137/137 ở mỗi cỡ 1280×720 và 844×390, hồi quy bảy luồng qua. Typecheck, 510 test, build và check:docs qua. [Phiếu nghiệm thu](qa/P2-GOI-MAP-2026-11-30.md) ghi phạm vi còn chờ chốt. Giữ P1 và luật. PO nghiệm thu gói ở `9e99de1` và duyệt đưa vào main theo QD-42. [PR #12](https://github.com/ducpham2806/VAC_Online/pull/12). [Mục trước nguyên văn](archive/WORKLOG-2026-11-30-P2-BUNDLE-PREVIOUS.md).
