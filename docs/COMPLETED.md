# Tóm tắt việc đã hoàn tất

Kết quả theo module. [Thành quả đã lưu trữ](archive/COMPLETED-2026-11.md). Chi tiết từng ngày: [archive nhật ký cũ](archive/WORKLOG-2026-11-03-VIEC_CAN_LAM-muc-F.md); hiện trạng đầy đủ: `17` Phần C. "Đã code" ≠ "đã áp DB thật" ≠ "đã có người chơi".

## 30/11/2026 · Giao phiếu HTX P2 cục bộ
- Nút giao gọi engine dùng chung trên hồ sơ thử.
- Phiếu thành công có một dấu, từ chối không có dấu.
- Đóng mở bảng giữ phiếu thay và số dư.
- Godot có render đạt 31/31 mỗi cỡ. PO đã nghiệm thu.
- [Cách chạy và kiểm](../prototypes/vac-p2-godot/README.md#giao-phiếu-htx-trên-p2-cục-bộ).

## 30/11/2026 · Bàn giao P2 tách rời
- Bổ sung cảnh thử và ca hồi quy cho HTX, Ao, Chuồng, Bếp và hàng xóm; bốn chỉnh sửa chỉ trong cảnh rời.
- Lưu bản nháp Cải Cúc/Su Hào và bài đối chiếu vị trí tại ruộng; chưa nghiệm thu ảnh trên thiết bị.
- [Danh sách và cách chạy lại](archive/VAC-P2-BAN-GIAO-2026-11-30.md).

## 29/11/2026 · Bản thử P2 Đợt 1
- Rà riêng vòng lõi: cảnh ruộng, ao, chuồng, NPC, HTX, bếp và lưu cục bộ. Mẫu Godot/VFX chỉ là cảnh rời; không đổi gameplay P1, máy chủ hay dữ liệu phát hành.
- [Tổng hợp đầy đủ từng lượt](archive/COMPLETED-2026-11-29-P2-LOOP.md) · [Danh sách cảnh thử](../prototypes/vac-p2-godot/README.md).

## P1-12 · Bảng phản hồi và báo cáo theo mã · 22/11/2026
- Mẫu bảng riêng cho PO, truy vấn xuất theo mã và mẫu báo cáo LT-13.
- Dữ liệu giả kiểm mã lặp, trùng, thiếu và loại mã ngoài nhóm.
- PostgreSQL xuất 3/3 nhật ký của nhóm giả. Báo cáo tính D1 cho 2 người đủ thời gian.
- QA chính thức xuất được 1/1 nhật ký, khớp hai phiên cùng mã. Đã báo PO, chưa mời. [Mẫu và truy vấn](GODOT-ONLINE.md#xuất-theo-mã-và-chốt-báo-cáo).

## LT-14 bước 4 · Nghiệm thu bản B trên điện thoại · 22/11/2026
- Bản Production `524ef73` theo QD-95, nhánh `codex/godot-pwa-cutover-preflight`.
- PO xác nhận iPhone và Android thật mở được từ icon.
- Đóng mở lại giữ phiên và tiến trình. Tắt Wi-Fi và dữ liệu di động vẫn mở và xem được bản lưu.
- Mỗi máy đạt 3/3 tiêu chí của lượt thử. [Phiếu thiết bị Production](qa/GODOT-PWA-STAGING-2026-11-19.md#nghiệm-thu-bản-b-trên-điện-thoại).
- Chưa merge `main`. P1-12 chờ mở.

## Gói staging Web/PWA · 19/11/2026 · codex/godot-pwa-staging-qa
- Hai client cùng commit, một origin, có mã bản dựng và checksum.
- Staging: `3fb5ea0 → e26571b`, `ca63b20 → 5687b0e`, `5687b0e → d325444`.
- Chrome/WebKit giữ phiên qua Godot và quay lui Phaser trên Vercel Preview.
- Mở lại offline, đồng bộ hàng chờ qua Phaser, 317 test và build qua.
- PO thử `d325444` trên iPhone/Android thật, đạt 5/5 mỗi máy. Safari và icon tách phiên.
- URL chính P1 đã sang Godot. [Phiếu nghiệm thu](qa/GODOT-PWA-STAGING-2026-11-19.md).

## Hoạt ảnh nông trại Godot · 19/11/2026 · codex/godot-living-farm-animation
- Theo prompt nguồn và AR-30. Gà/vịt nghỉ và bước. Cá xoay theo cung nhảy.
- Điền chủ đi bốn hướng theo mẫu Walk của PO. NPC nhấc chân, cây/lúa có gió.
- F6 `godot/animation_preview.tscn` xem riêng.
- Motion 35/35, Chương 1 50/50, P1-9 41/41, Chrome hai cỡ qua.
- Typecheck, 305 test, build, test art qua. Đã merge, chưa phát hành.
- [Scene nông trại đã merge](archive/COMPLETED-2026-11.md). Tiếp LT-14.

## Vật nuôi, Bếp, đơn HTX trong Godot · 15/11/2026 · ccr-b91fc534-n2yctl
- Chỗ nuôi gà, vịt, cá; chọn giống; Kho; Bếp Củi và Nồi Đất; bảng đơn HTX theo LT-14 bước 3.
- Kiểm bằng `tools/qa/godot-p1-9-flow.sh` (41 bước) và Chrome hai cỡ. Ảnh `docs/screenshots/godot-p1-9-*`.
- Bản ghim Game Studio lên `fa7b1db`, 125 skill. Cách cập nhật ở docs/studio/INSTALLATION.md.
- PO duyệt, đã merge `main` tại `225f9b5`. Chưa thử Supabase thật và điện thoại.

## Kế hoạch chuyển P1 sang Godot · 11/11/2026 · codex/ke-hoach-chuyen-godot
- Quyết định chọn engine ở QD-90, lộ trình và nghiệm thu ở LT-14.
- Mốc đầu thử Web/PWA trên Chrome Android và Safari iPhone trước khi chuyển toàn P1.
- Đã đối chiếu hợp đồng lưu hiện có và chạy check:docs.
- Chờ PO duyệt kế hoạch và bước kiểm chứng đầu tiên.

## Đối chiếu engine cho web/PWA · 11/11/2026 · codex/doi-chieu-engine-web-pwa
- Rà đường phát hành web/PWA và khả năng đóng gói Android/iOS.
- Đề xuất giữ Phaser 3. Kết quả và căn cứ ở WORKLOG.
- Ghi nhận cần kiểm điểm vào PWA khi phát hành P1 theo LT-13.
- Chờ PO chọn bước triển khai. Đây là tư vấn kỹ thuật cho lộ trình hiện tại.

## Hoạt ảnh nông trại P1 · 11/11/2026 · codex/p1-hoat-anh-nong-trai
- Gieo, tưới, gặt có tư thế công cụ và hiệu ứng theo AR-30, AR-31.
- Dùng lại sprite P1. Gà, vịt, cá lệch nhịp và mặt ao có gợn.
- Kiểm build, 303 test, Chrome 2 cỡ, P1-9 và hướng dẫn tới Chương 1.
- Chờ PO duyệt nhánh. P1-12 tiếp tục theo LT-13.

## Mẫu VFX tưới P1 · 11/11/2026 · codex/p1-vfx-tuoi
- Giọt nước theo AR-31 chạy từ sự kiện đã tưới thành công trên `?p1`.
- Đã kiểm đúng ô, kết thúc tự dọn, không phát lại khi chạm ô đã tưới.
- Typecheck, 303 test, build, check:docs và Chrome 2 cỡ PASS.
- Chờ PO xem mẫu trên nhánh riêng. Bước tiếp của playtest vẫn ở LT-13.

## Rà soát dự án và bộ công cụ agent · 11/11/2026 · c58623e
- Rà thiết kế, hai luồng MVP và P1, dữ liệu, migration, pipeline ảnh, kiểm thử và cấu hình agent.
- Đọc các định nghĩa VAC; lập bản đồ 10 nhóm skill và 3 tầng vai trò của Game Studio theo chỉ mục ghim.
- Đối chiếu kiến trúc bằng Graphify và mã nguồn. Build và check:docs qua tại checkout cục bộ.
- Kiểm thử đầy đủ còn vướng thành phần môi trường, chi tiết trong WORKLOG. P1-12 tiếp tục theo LT-13.

## P1-8 · Lưu online bản thử · 11/11/2026 — DONE (đã áp DB thật, đã triển khai; chưa có người chơi thử)
- DB VAC: `farm_states` + `ledger` + `_commit_farm_state` (ADR-002) và `playtest_events` (migration `0016`, chỉ thêm).
- Edge Function `apply-actions` chạy đúng luật `src/engine` (ADR-001); giờ, số ngẫu nhiên, kết quả do server quyết.
- Người chơi đăng nhập ẩn danh; thao tác hiện ngay, gửi lô, server thắng khi lệch; mất mạng giữ hàng chờ.
- Đo: xử lý trên server p95 11 ms (function chạy cùng vùng DB `ap-southeast-1`).
- Kiểm: test SQL, chạy cục bộ Postgres + Deno, kịch bản online thật `tools/qa/p1-8-online-smoke.cjs`.

## P1-9 · Bộ 8 loài, chỗ nuôi, Bếp Củi, đơn HTX · 11/11/2026 — DONE (chưa có người chơi thử)
- 8 loài Đợt 1 hai mùa Xuân + Thu (QD-86): 5 cây, gà, vịt, cá rô; cấp mở riêng bản thử (KT-21).
- 9 chỗ nuôi trên bản đồ: 4 gà (mở khi sửa Chuồng), 2 vịt mép ao, 3 cá; thả/thu bằng chạm, chưa có cho ăn.
- Bếp Củi là hạng mục thứ 4: nấu Cơm Trắng, tìm Canh Cải Cá Rô ở Nồi Đất, ăn món hồi ⚡ (QD-87).
- Bảng đơn HTX 3 đơn, thưởng vàng + XP ×1,2–1,5, bỏ đơn chờ 10 phút (KT-14).
- Ảnh thật của PO cho 4 cây, vịt, Bếp, 2 món. Kiểm: `tools/qa/p1-9-smoke.cjs` 2 cỡ. Ảnh: `docs/screenshots/p1-9-*`.

## P1-11 · NPC có tim, Chương 1, hướng dẫn · 10/11/2026 — DONE (chưa có người chơi thử)
- Cảnh mở đầu (TG-40): Bác Bảy trao tráp, Bá Kiến ép bán đất, người chơi chọn tình nghĩa / thực dụng.
- 2 NPC có tim (Bác Bảy, Cô Giáo Hương): nói chuyện, tặng quà mỗi ngày, mốc 2 tim có cảnh ngắn (KT-19).
- Sổ Gia Phả Chương 1: tưới + gặt lúa + sửa Nhà → nhận 600🪙 + 15💎 + 100 XP + thưởng nhánh.
- Hướng dẫn 8 bước của Bác Bảy có mũi tên trên bản đồ; kiểm tự động: người mới đi hết không kẹt ở 2 cỡ màn.
- Chưa: art NPC thật (Cô Hương mượn hình nông dân nữ), cảnh tim 4–10, server. Ảnh: `docs/screenshots/p1-11-*`.

## P1-10 · Điền trang: dọn, sửa, khai hoang · 10/11/2026 — DONE (chưa có người chơi thử)
- Dọn đá / gốc cây (tốn ⚡) lấy Gỗ, Đá; sửa Giếng, Chuồng gà, Nhà (vàng + vật liệu, hỏi lại trước khi trừ) theo QD-83, KT-18.
- Giếng chưa sửa thì mỗi lượt kéo chỉ tưới 1 ô; sửa xong tưới cả loạt. Khai hoang theo vùng `500 × 1,25^k` (KT-15), vùng 1 +8 ô, vùng 2 +14 ô.
- Bản đồ đổi hình theo trạng thái; hình đổ nát vẫn là hình tạm. Ảnh: `docs/screenshots/p1-10-*`.
- Chưa: SQL/server (P1-8), mốc thưởng Phong Thủy, art thật.

## P1-6…7 · Mùa trên bản đồ, lưu cục bộ · 10/11/2026 — DONE (chưa có người chơi thử)
- 4 mùa trên bản đồ (cỏ, ao, tán cây) theo AR-11, công tắc đổi mùa trong ⚙️ cho người chơi thử.
- Tiến trình bản thử lưu trên máy, có phiên bản và kiểm bản hỏng; tải lại trang không mất.
- Ảnh: `docs/screenshots/p1-6-*`.

## P1-4…5 · Chạm ô, làm cả loạt, HUD lai · 10/11/2026 — DONE (chưa có người chơi thử)
- Vòng gieo → tưới → gặt → bán HTX chạy được trong `?p1`, mọi thay đổi qua engine dùng chung.
- Chạm ô xa: nhân vật đi tới rồi làm; kéo trên ruộng: làm cả loạt ≤ 12 ô (KT-16); nút hành động dùng công cụ tự chọn (GP-02).
- HUD theo wireframe P0-5, mọi nút ≥ 44 px ở 1280×720 và 844×390. Ảnh: `docs/screenshots/p1-4-*`, `p1-5-*`.
- Chưa: lưu, server, chuồng/ao/khai hoang (thẻ sau).

## P1-1…3 · Nền bản thử đi bộ · 10/11/2026 — DONE (chưa có người chơi thử)
- Atlas `slice` từ ảnh PO tạo (QD-80, QD-82), audit đạt.
- Engine luật dùng chung ở `src/engine/applyActions.ts` (ADR-001).
- `?p1`: scene điền trang Bắc Bộ, nhân vật đi 4 hướng bằng joystick nổi hoặc chạm-đi-tới (A*), kéo xem bản đồ (UI-20). Ảnh `docs/screenshots/p1-3-*.png`.
- Chưa: thao tác ô, HUD, lưu, server (P1-4…8).
