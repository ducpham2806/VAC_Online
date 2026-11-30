# Nhật ký công việc

Nhật ký chính duy nhất, giữ ≤ 3 mục mới nhất. Mục cũ nguyên văn ở `docs/archive/` ([trước 10/11](archive/WORKLOG-2026-11-03-VIEC_CAN_LAM-muc-F.md)); tóm tắt bền vững ở [COMPLETED](COMPLETED.md); quy trình ở [WORKFLOW](WORKFLOW.md).

## 30/11/2026 · Map vuông nối Chuồng P2 · codex/p2-square-farm-coop-20261130 · nền e89c33b
- QD-35. Nền vuông nhìn isometric, mở Chuồng qua nút hoặc bấm công trình, quay về và vào lại trong cùng phiên dispatcher. P1 và luật thu giữ nguyên.
- Godot kiểm tích hợp 24/24 và cảnh map riêng đều qua ở 1280×720, 844×390. Typecheck, 510 test, build và check:docs qua. [Cách mở và ảnh](../prototypes/vac-low-poly/README.md). Chờ PO nghiệm thu, chưa merge. [Mục trước nguyên văn](archive/WORKLOG-2026-11-30-SQUARE-FARM-PREVIOUS.md).

## 30/11/2026 · Tăng chi tiết Vườn–Ao–Chuồng P2 · codex/p2-vac-mesh-detail-20261130 · nền 0d28296
- PO duyệt mức chi tiết Gà Ri theo QD-34. Tăng hình học ở ruộng, ao, chuồng và địa hình, đo 9.500 → 28.332 tam giác. Giữ tông ấm, camera trực giao hơi chéo và P1.
- Godot dựng ảnh 1280×720 và 844×390, bấm cả ba vùng và kiểm nhãn, dấu chọn, khung hiển thị. Typecheck, 510 test, build và check:docs qua. [Cách mở và ảnh](../prototypes/vac-low-poly/README.md). Chờ PO nghiệm thu, chưa merge. [Mục trước nguyên văn](archive/WORKLOG-2026-11-30-VAC-MESH-PREVIOUS.md).

## 30/11/2026 · Thử tăng đa giác chuồng Gà Ri · codex/p2-egg-mesh-detail-20261130 · nền b6fb64c
- PO muốn thử gấp ba. Tăng chi tiết gà, tán cây, tổ và đường bao nền. Đếm toàn bộ mesh cảnh, gồm trứng ở cả hai tổ, từ 4.652 lên 14.292 tam giác.
- Godot qua 49/49 ở mỗi cỡ 1280×720 và 844×390. Typecheck, 510 test, build và check:docs qua. Giữ camera, HUD, P1 và luật thu. [Ảnh so sánh](../prototypes/vac-p2-godot/README.md#thu-trứng-gà-ri-trên-p2-cục-bộ). Chờ PO xem bản thử, chưa merge. [Mục trước nguyên văn](archive/WORKLOG-2026-11-30-EGG-MESH-PREVIOUS.md).
