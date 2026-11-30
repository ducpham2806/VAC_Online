# Tóm tắt việc đã hoàn tất

Kết quả theo module. [Thành quả đã lưu trữ](archive/COMPLETED-2026-11.md). Chi tiết từng ngày: [archive nhật ký cũ](archive/WORKLOG-2026-11-03-VIEC_CAN_LAM-muc-F.md); hiện trạng đầy đủ: `17` Phần C. "Đã code" ≠ "đã áp DB thật" ≠ "đã có người chơi".

## 30/11/2026 · Gói nghiệm thu map P2
- QD-41. Bảng Việc ở map gọi các luật hiện có trong cùng hồ sơ.
- Nối gieo, tưới, thả giống, vét/bón bùn, dọn, sửa và khai hoang.
- Nối bán, bỏ và xin phiếu HTX. Nồi Đất mở công thức Canh.
- Nối chào, tặng quà và nhận Gia Phả chương 1.
- PO nghiệm thu và duyệt merge (QD-42). [Phiếu nghiệm thu tổng hợp](qa/P2-GOI-MAP-2026-11-30.md).

## 30/11/2026 · Ăn Cơm Trắng từ Kho P2
- Nấu và nhận cơm từ Bếp, mở Kho để ăn.
- Engine giới hạn mức hồi và chỉ trừ một phần khi thành công.
- Đầy thể lực giữ nguyên phần cơm, Kho hiện phản hồi của engine.
- Đóng rồi mở Kho đọc lại số dư và mức thể lực, không phát lại biên nhận.
- [Phiếu nghiệm thu](qa/P2-AN-COM-2026-11-30.md).

## 30/11/2026 · Bếp Củi nấu Cơm Trắng trên map P2
- Mở Bếp từ dock hoặc công trình trên bản đồ.
- Dùng lúa đã thu từ Vườn, trừ nguyên liệu theo công thức hiện có.
- Quay về map rồi vào lại giữ nguyên mẻ nấu và mốc nhận.
- Nhận đúng mốc đưa Cơm Trắng vào Kho chung.
- [Phiếu nghiệm thu](qa/P2-BEP-CUI-2026-11-30.md).

## 30/11/2026 · Bảng Kho trên map P2
- Bấm Kho trên map để xem lúa, cá, trứng và vàng.
- Số dư đọc từ cùng hồ sơ với Vườn–Ao–Chuồng và HTX.
- Mở lại thấy lượng hàng đã tăng khi thu hoặc đã trừ khi giao.
- Mất kết nối hiện trạng thái lỗi và nút thử lại.
- [Phiếu nghiệm thu](qa/P2-KHO-MAP-2026-11-30.md).

## 30/11/2026 · HTX dùng chung kho trên map P2
- Mở bảng qua nút HTX hoặc bấm quầy trên map.
- Phiếu đọc lúa, cá và trứng từ kho của ba khu thu hoạch.
- Engine xử lý thiếu hàng, trừ kho, trả vàng và XP, cấp phiếu thay.
- Về map rồi vào lại đọc đúng bảng và số dư, không lặp dấu.
- [Phiếu nghiệm thu](qa/P2-HTX-MAP-2026-11-30.md).

## 30/11/2026 · Nối thu hoạch lúa vào khu Vườn P2
- Mở Vườn từ nút HUD hoặc bấm ruộng trên map vuông.
- Hai ô ruộng gọi engine qua dispatcher dùng chung với Ao và Chuồng.
- Thu sớm không có dấu. Thu đúng ô hiện lượng lúa và chuyển ô thành đất trống.
- Về map rồi vào lại giữ kho và trạng thái hai ô trong cùng phiên chạy.
- Godot đạt 25/25 mỗi cỡ 1280×720 và 844×390. [Phiếu nghiệm thu](qa/P2-THU-LUA-2026-11-30.md).

## 30/11/2026 · Nối luồng thu Cá Rô Đồng vào khu Ao P2
- Mở khu Ao qua nút hoặc bấm mặt ao trên map vuông.
- Nối đúng mã ô tới engine qua dispatcher dùng chung với Chuồng.
- Thu sớm yên lặng. Thu đúng ô hiện lượng cá vào kho và cập nhật bùn, lệch lứa theo từng ô.
- Về map rồi vào lại giữ lịch, kho và bùn trong phiên chạy.
- Godot 26/26 ở 1280×720 và 844×390. PO nghiệm thu Ao theo QD-37. [Cách mở và ảnh](../prototypes/vac-low-poly/README.md).

## 30/11/2026 · Map vuông nối Chuồng P2
- QD-35. Map vuông, tông ấm, camera trực giao hơi chéo.
- Vào chuồng qua nút hoặc bấm công trình. Nút về khôi phục bản đồ.
- Thu đúng ô, mở lại giữ kho và lịch từ dispatcher cục bộ.
- Godot kiểm 24/24 ở 1280×720 và 844×390, ảnh ở phiếu.
- PO nghiệm thu map vuông và Chuồng theo QD-36. [Cách mở và ảnh](../prototypes/vac-low-poly/README.md).

## 30/11/2026 · Vườn–Ao–Chuồng P2 tăng chi tiết
- Áp mức chi tiết được duyệt theo QD-34 sang cảnh mẫu P2.
- Tạo chi tiết bông lúa, sen, bờ ao, Gà Ri và mái ngói.
- Đếm 28.332 tam giác, gấp 2,98 lần bản đối chiếu.
- Godot kiểm vùng Vườn, Ao, Chuồng và chụp ở hai cỡ.
- Chờ nghiệm thu cảnh riêng. [Cách mở và ảnh](../prototypes/vac-low-poly/README.md).

## 30/11/2026 · Mẫu chuồng Gà Ri tăng chi tiết
- Thử tăng đa giác trên nhánh riêng theo yêu cầu PO.
- Thêm hình cánh, đuôi, vành tổ và chi tiết tán cây, mép nền.
- Đếm 14.292 tam giác, gấp 3,07 lần bản đối chiếu.
- Godot 49/49 mỗi cỡ 1280×720 và 844×390.
- Chờ PO chọn mức chi tiết. [Ảnh so sánh](../prototypes/vac-p2-godot/README.md#thu-trứng-gà-ri-trên-p2-cục-bộ).

## 30/11/2026 · Low-poly cho chuồng Gà Ri P2
- Nối cảnh 3D vào luồng thu trứng hai ô trên dispatcher cục bộ.
- Dùng bảng màu ấm và camera isometric hơi chéo theo QD-99.
- Gà và trứng trong tổ bám trạng thái từng ô. Dấu thu bám tổ theo biên nhận.
- [Cách chạy và kiểm](../prototypes/vac-p2-godot/README.md#thu-trứng-gà-ri-trên-p2-cục-bộ).
- Godot đạt 49/49 ở mỗi cỡ 1280×720 và 844×390. Chờ PO nghiệm thu.

## 30/11/2026 · Mẫu đồ họa low-poly
- Chốt hướng theo QD-98 và AR-01, ghi phạm vi chuyển đổi theo AR-60.
- Dựng concept Vườn–Ao–Chuồng và cảnh 3D chạy cục bộ với góc isometric trực giao hơi chéo.
- HUD đổi nhãn và dấu trên cảnh. Kiểm và chụp 1280×720, 844×390.
- [Cách chạy và ảnh](../prototypes/vac-low-poly/README.md).
- Chờ nghiệm thu hình ảnh. Việc chuyển asset và kết nối client vẫn ở AR-60.

## 30/11/2026 · Thu trứng hai ô P2 cục bộ
- Nút Thu trứng gọi engine dùng chung.
- Thu sớm không có dấu. Thu đúng ô cộng một trứng.
- Mở lại giữ kho và lịch từng ô. Godot đạt 39/39 mỗi cỡ.
- [Cách chạy và kiểm](../prototypes/vac-p2-godot/README.md#thu-trứng-gà-ri-trên-p2-cục-bộ). Chưa merge.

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
