# Nhật ký công việc

Nhật ký chính duy nhất, giữ ≤ 3 mục mới nhất. Mục cũ nguyên văn ở `docs/archive/` ([trước 10/11](archive/WORKLOG-2026-11-03-VIEC_CAN_LAM-muc-F.md)); tóm tắt bền vững ở [COMPLETED](COMPLETED.md); quy trình ở [WORKFLOW](WORKFLOW.md).

## 30/11/2026 · Gói nghiệm thu map P2 · codex/p2-square-farm-bundle-20261130 · nền ff87596
- QD-41: PO nghiệm thu ăn Cơm Trắng và yêu cầu gom lượt. Bảng Việc nối trồng, tưới, bùn, điền trang, HTX, Nồi Đất, NPC và Gia Phả vào cùng phiên thử.
- Godot đạt 137/137 ở mỗi cỡ 1280×720 và 844×390, hồi quy bảy luồng qua. Typecheck, 510 test, build và check:docs qua. [Phiếu nghiệm thu](qa/P2-GOI-MAP-2026-11-30.md) ghi phạm vi còn chờ chốt. Giữ P1 và luật. PO nghiệm thu gói ở `9e99de1` và duyệt đưa vào main theo QD-42. [PR #12](https://github.com/ducpham2806/VAC_Online/pull/12). [Mục trước nguyên văn](archive/WORKLOG-2026-11-30-P2-BUNDLE-PREVIOUS.md).

## 30/11/2026 · Ăn Cơm Trắng từ Kho P2 · codex/p2-square-farm-eat-20261130 · nền fb3dd02
- QD-40: PO nghiệm thu Bếp. Kho hiển thị thể lực theo dispatcher và gọi EAT, dùng món nấu ở Bếp trong cùng phiên thử.
- Godot 32/32 cho từng ca thiếu và đầy ở cả 1280×720, 844×390. Kho, Bếp, HTX qua hồi quy. Typecheck, 510 test, build và check:docs qua. [Phiếu nghiệm thu](qa/P2-AN-COM-2026-11-30.md). Giữ P1 và luật hồi thể lực. Chờ nghiệm thu, chưa merge. [Mục trước nguyên văn](archive/WORKLOG-2026-11-30-EAT-RICE-PREVIOUS.md).

## 30/11/2026 · Bếp Củi nấu Cơm Trắng trên map P2 · codex/p2-square-farm-kitchen-20261130 · nền 27dc526
- QD-39: PO nghiệm thu Kho và HTX. Nối Bếp vào map. Sửa sẵn Bếp qua engine trên hồ sơ thử. Nấu dùng lúa ở Kho, nhận cơm vào cùng Kho.
- Godot đạt Bếp 42/42 ở 1280×720 và 844×390, hồi quy toàn map qua. Typecheck, 510 test, build và check:docs qua. [Phiếu nghiệm thu](qa/P2-BEP-CUI-2026-11-30.md). Giữ P1 và luật nấu. Chờ nghiệm thu Bếp, chưa merge. [Mục trước nguyên văn](archive/WORKLOG-2026-11-30-KITCHEN-MAP-PREVIOUS.md).
