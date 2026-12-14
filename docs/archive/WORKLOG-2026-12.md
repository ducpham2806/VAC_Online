# Nhật ký tháng 12/2026

## 03/12/2026 · AR-60 · Gộp cảnh Godot và mẫu VAC · mooncat/vac-remaining-merge-20261203
- Theo yêu cầu PO, gom hai cảnh chỉnh độc lập, một cảnh xem trước cụm Bếp và mẫu bụi cỏ rời vào cùng cây kiểm. Không đổi cảnh khởi động hay gameplay.
- [Phạm vi và phiếu](qa/P2-ART-EDITOR-MERGE-2026-12-03.md). [Mục cũ nguyên văn](archive/WORKLOG-2026-12-03-P2-CONSOLIDATE.md).

## 03/12/2026 · AR-60 · Gộp mẫu mái và sàn Bếp · codex/vac-kitchen-assets-batch-dec03
- Theo yêu cầu PO, gom [Mái ngói](qa/P2-KITCHEN-CLAY-ROOF.md) từ `2eb997a` và [Sàn đất nện](qa/P2-KITCHEN-EARTHEN-FLOOR.md) từ `b4da62d`. Giữ nguyên GLB, nguồn Blender, ảnh và hai checker đã duyệt.
- Godot nhập hai GLB cùng dự án thử và đối chiếu vị trí tham chiếu. Hai mẫu còn rời, chờ duyệt tiếp giáp và độ che trong cảnh. [Mục cũ nguyên văn](archive/WORKLOG-2026-12-03-P2-ASSET-MERGE.md).

## 03/12/2026 · AR-60 · Gộp sáu mẫu 3D đã duyệt · mooncat/vac-reviewed-batch-20261203-2126
- Theo yêu cầu PO, gộp #31 Cỏ bờ ao lay gió, #32 Khóm tre, #33 Bụi hoa, #34 Cải Xanh, #36 Ngô Nếp và Mẹt Tre từ `84e8662`. Giữ nguyên GLB, nguồn Blender và phiếu QA.
- Chỉ thêm asset rời và bằng chứng. Không sửa cảnh Godot, luật chơi hay cơ sở dữ liệu. [Nhật ký sáu nguồn](archive/WORKLOG-2026-12-03-P2-SIX-ASSET-BATCH.md).

## 12/12/2026 · Lập kế hoạch từ main · codex/vac-plan-20261212
- Đối chiếu `3f9ca32` với gói Preview, script xuất Web, kiểm trình duyệt, phiếu QA và cổng P1-12. Bài kiểm quà bị ghét trên nhánh local trùng nội dung trên main.
- [Kế hoạch E1–E3](../VIEC_CAN_LAM.md#e1-kiểm-bản-web-p2-hiện-tại--done) ưu tiên kiểm thao tác Web và Kho sau khi tải lại. Đối chiếu D1 riêng khi có mã thật. Bản Windows dùng CRLF làm lệch kiểm tra bản ghim, kiểm lại trên bản LF từ Git.
- Chỉ lập kế hoạch. Chưa chạy game, thu số liệu, đổi luật, áp DB hay triển khai. Điểm tiếp tục là E1. [Mục cũ nguyên văn](archive/WORKLOG-2026-12.md).

## 12/12/2026 · E1 · Kiểm Web P2 · codex/vac-plan-20261212
- Từ main `3f9ca32`, xuất P2 cục bộ, kiểm tệp và WebGL2. Chạy chuột 1280×720 và chạm mô phỏng 844×390 trên Chrome. Thu, giao, nấu, ăn và mở lại Kho khớp. [Phạm vi và SHA-256](qa/P2-WEB-2026-12-12.md).
- 546 test, typecheck, build, kiểm GLB và 26 lượt Godot có đồ họa đạt. Chỉ kiểm phần nâng cao trên Web qua cầu nối, có ca riêng trong Godot.
- Còn lỗi biểu tượng chi phí và búa khi sửa Bếp trên Web. Tiếp E2 trên thiết bị thật. Chưa deploy hay sửa P1, gameplay và DB. [Mục cũ nguyên văn](archive/WORKLOG-2026-12.md).

## 12/12/2026 · E2 · Sửa hiển thị và triển khai Preview · codex/vac-plan-20261212
- `b20deb9` chuyển biểu tượng chi phí và phản hồi sang chữ trong bảng Việc. [Bằng chứng và phiếu thử](qa/P2-WEB-E2-2026-12-12.md).
- Typecheck, build, 546 test, 26 lượt Godot và 6 lượt Chrome đạt sau khi chạy lại hai ca 1280×720. Vercel Preview READY, khớp 11 tệp nguồn, Production P1 không đổi.
- Chờ máy thật. Chưa merge main, không đổi DB hay luật. [Mục cũ nguyên văn](archive/WORKLOG-2026-12.md).

## 12/12/2026 · E3 · Bếp Củi 3D · codex/vac-plan-20261212
- PO yêu cầu tích hợp trước mốc máy thật. `9bf2a2f` dùng chung cảnh Bếp trên bản đồ và trong phòng, thêm nắp, hơi, giảm chuyển động và đúng bát khi chín.
- [Phiếu, ảnh và Preview](qa/P2-BEP-CUI-3D-2026-12-12.md). 546 test, typecheck, build, 261 kiểm GLB, 26 lượt Godot, WebGL2 và 6 lượt Chrome đạt. Đã sửa lỗi đọc biên nhận trong bài kiểm mới.
- Chờ duyệt bố cục và hai máy thật. Chưa merge, không sửa luật, DB hay Production P1. [Mục cũ nguyên văn](archive/WORKLOG-2026-12.md).

## 12/12/2026 · ADR-003 · Đối chiếu dữ liệu · codex/vac-plan-20261212
- Từ `d549742`, dữ liệu trùng main `3f9ca32`. Thêm lệnh `npm run audit:catalog` và [bảng duyệt](qa/ADR-003-DOI-CHIEU-2026-12-12.md). Đã tách ID thiếu, giá và XP, giá trần, nội dung và hiệu ứng.
- Đạt 7 bài kiểm đối chiếu, 546 Vitest, typecheck, build và kiểm tài liệu. Hai seed khớp code trên đĩa. Không kết nối DB thật, đổi luật, ghi seed hay triển khai.
- Chờ PO duyệt trước khi cập nhật CSV và chuyển nguồn. [Mục cũ nguyên văn](archive/WORKLOG-2026-12.md).

## 12/12/2026 · ADR-003 · Chuyển nguồn · codex/vac-plan-20261212
- PO duyệt QD-45 sau `15fe4e0`. [Quy trình CSV](adr/ADR-003-mot-nguon-du-lieu.md) sinh TypeScript, SQL và tài liệu. Đã thêm bước kiểm tệp cũ trong CI.
- Đối chiếu trước và sau khớp 166 thực thể, 48 cây có mùa, 16 công thức, 38 dòng nguyên liệu. Hai seed giữ nguyên từng byte. Sinh từ thư mục trống đạt. Đổi thử lượng nguyên liệu bị phát hiện và không ghi đè.
- Typecheck, build, 550 Vitest, 8 bài kiểm Python, kiểm tài liệu, 11 tệp Web và cầu nối Bếp–Kho đạt cục bộ. Chưa merge, deploy hoặc ghi DB thật. Tiếp theo rà Đợt 1 và Chương 2. [Mục cũ nguyên văn](archive/WORKLOG-2026-12.md).

## 12/12/2026 · Rà Đợt 1 và Chương 2 · codex/vac-plan-20261212
- Từ `40851a4`, [rà 23 ID và mục tiêu Gia Phả](qa/P2-DOT-1-CHUONG-2-2026-12-12.md). Thêm 32 ca cho engine, Việc và mở lại. Bảy loài có đường gieo hoặc thả qua Việc, ba loài có dòng Kho.
- Đạt 582 Vitest, typecheck, build, kiểm dữ liệu và tài liệu. Đọc mã giao diện, chưa chơi trên máy thật. Không thay luật, mở khóa, triển khai hay ghi DB.
- Tiếp theo bổ sung Kho. Chờ chốt lễ hội và cổng P1. [Mục cũ nguyên văn](archive/WORKLOG-2026-12.md).

## 12/12/2026 · Kho P2 · codex/vac-plan-20261212
- `1e609fd` bổ sung Rau Muống, Ngô, Hành và Cải. [Phiếu và ảnh](qa/P2-KHO-2026-12-12.md). Kho và HTX lấy số từ cùng bản lưu.
- Đạt 583 Vitest, typecheck, build, kiểm dữ liệu, 26 lượt Godot và 6 lượt Chrome. Bổ sung kiểm tra bảng Việc đã tải trước khi đọc số ô sau một lượt quá hạn.
- Tiếp theo nối mô hình cây và Gà Ri. Chờ thử máy thật. Chưa merge, deploy hay ghi DB. [Mục cũ nguyên văn](archive/WORKLOG-2026-12.md).

## 13/12/2026 · Ngô, Cải và Gà Ri 3D · codex/vac-plan-20261212
- `3424141` dùng ba GLB sẵn có trong Vườn và Chuồng. [Phiếu và ảnh](qa/P2-LUONG-GA-RI-2026-12-13.md). Thu từng luống qua Việc, giữ số ô và hai ô lúa.
- Đạt 583 Vitest, typecheck, build, kiểm dữ liệu, 310 kiểm mô hình, 26 lượt Godot và 8 lượt Chrome. Chưa thử điện thoại thật hay ghi DB.
- PO duyệt gộp toàn bộ 13 commit từ nhánh P2 đến `a91a4dc` vào `main`, gồm Web, Bếp, ADR-003, Kho, Vườn và Chuồng. CI nhánh đã đạt cả verify và SQL.
- Tiếp theo rà Chương 2 trên hồ sơ riêng. [Mục cũ nguyên văn](archive/WORKLOG-2026-12.md).

## 13/12/2026 · Gia Phả Chương 2 · codex/p2-chapter2-fixture
- Từ main `eafae0a`, thêm [hồ sơ thử riêng](qa/P2-CHUONG-2-2026-12-13.md) ở `6e2632a`. Đếm vét và bón bùn, kiểm cấp 3, Chương 1, lựa chọn riêng và nhận một lần.
- Đạt 588 Vitest, typecheck, build, kiểm dữ liệu, 28 lượt Godot và hai ca Chương 2 trên Chrome. Bản thường vẫn khóa. Chưa merge, triển khai hoặc ghi DB.
- Tiếp theo kiểm tương thích lưu và luật phía server trước khi đề xuất mở thật. [Mục cũ nguyên văn](archive/WORKLOG-2026-12.md).

## 13/12/2026 · Server thử Chương 2 · codex/p2-chapter2-fixture
- `58a8b0f` dùng chung luật chọn hướng, nhận thưởng và sổ giao dịch. [Phiếu kiểm](qa/P2-SERVER-CH2-2026-12-13.md). PO yêu cầu commit và push sau mỗi lượt làm việc.
- Đạt 593 Vitest, typecheck, build, 28 lượt Godot, 10 lượt Chrome, CI, kiểm 20 bản lưu cũ và ba lần khởi động lại. Hai yêu cầu đồng thời chỉ nhận một lần trên cùng server thử.
- Còn kiểm tài khoản và giao dịch trên staging. Chưa merge, deploy hay ghi DB thật. [Mục cũ nguyên văn](archive/WORKLOG-2026-12.md).

## 14/12/2026 · Một thửa đất P2 · codex/p2-chapter2-fixture
- PO muốn thấy các công trình trên cùng đất và đổi kiểu model. `c037910` dựng mái ngói, giếng, vườn, cây và bảng thao tác liền cảnh. [Ảnh và kiểm thử](qa/P2-LAND-2026-12-14.md).
- Đã kiểm 28 lượt Godot, chuyển công trình trên Chrome ở hai kích thước, lưu và mở lại bản mẫu. Mẫu cục bộ tách cổng khỏi lượt mới.
- Chưa thử máy di động thật, đồng bộ staging hoặc phát hành. Chờ đánh giá bố cục và độ dễ đọc khi mở hết đất.

## 14/12/2026 · Mua đất và thao tác trên bản đồ · codex/p2-chapter2-fixture
- PO ưu tiên model, địa hình, kéo và thu phóng, báo thu hoạch, cử động và mở rộng bằng mua đất. `cb1565f` dùng lệnh khai hoang cùng mức phí hiện hành. [Ảnh và phiếu kiểm](qa/P2-VALLEY-2026-12-14.md).
- 593 Vitest, kiểm kiểu, build và 28 lượt Godot đạt. Chrome đã mua cả hai lô, gieo và tải lại ở hai cỡ. Lỗi nối nút mở đất phát hiện trong lượt đầu đã sửa.
- Chờ thử cảm ứng và tốc độ trên thiết bị thật. Chưa merge, đưa lên staging, production hay đổi DB.

## 14/12/2026 · Vật liệu và nhân vật P2 · codex/p2-chapter2-fixture
- PO yêu cầu tăng chi tiết công trình, texture và dáng đi. `d514ce5` thêm vật liệu theo bề mặt, mái ngói so le, biển, cửa và người làm vườn có khớp. [Ảnh và kiểm thử](qa/P2-HARVEST-2026-12-14.md).
- Đã sửa lỗi biên dịch shader cỏ khi xuất Web. Kiểm bước chân và giảm chuyển động trong bài Chuồng. Đạt 593 Vitest, 28 lượt Godot và 16 lượt Chrome. Chưa đo trên điện thoại thật, chưa merge hoặc triển khai.

## 14/12/2026 · Đo nhịp khung hình P2 · codex/p2-mobile-frames
- Từ main `fe4fed9`, thêm nút đo trên bản Web phục vụ [thử thiết bị](qa/P2-FRAMES-2026-12-14.md). Giữ nguyên giao diện khi không bật.
- Preview `116a6ad` đạt kiểm kiểu, 595 Vitest, build, kiểm gói và hai cỡ Chrome. Đã sửa lỗi Node khi thiếu DOM. Còn thử Safari iPhone và Chrome Android trên máy thật. Chưa merge hoặc đổi production.

## 14/12/2026 · Kéo bản đồ và Bếp · codex/p2-mobile-frames
- `9bbc55f` cập nhật theo ô, gom tính camera và tiếp tục kéo sau khi nhấc một ngón. [Preview và kiểm Bếp](qa/P2-TOUCH-2026-12-14.md).
- Đạt 595 Vitest, build, 10 lượt Godot và 6 lượt Chrome sau khi sửa mô phỏng nhả chuột. Chờ đo máy thật. Chưa merge hoặc đổi production.

## 14/12/2026 · Luống màu · codex/p2-garden-greens
- Từ main `7e3c7d4`, [Vườn](qa/P2-GREENS-2026-12-14.md) ở `aeafd9c` nhận Rau Muống và Hành Lá. Dùng cùng lệnh thu và bản lưu.
- 595 Vitest đạt. Đã sửa kiểu dữ liệu dựng lá. Ca Godot mở Vườn lỗi lúc chạy song song, chạy lại riêng đạt 220/220 ở cả hai cỡ. Chưa kiểm máy thật, merge hay triển khai.

## 14/12/2026 · Chạm ô ruộng · codex/p2-garden-greens
- Từ `a7de6c0`, [bảng theo ô](qa/P2-PLOT-2026-12-14.md) hiển thị giá giống, vàng còn lại và thao tác chăm hoặc thu theo tình trạng cây.
- Đã sửa vùng bấm giữa hai hàng, cạnh lô mua và đường từ Chuồng sang Vườn. Kiểm kiểu, build, 596 Vitest đạt. Còn thử cảm ứng trên máy thật. Chưa merge hoặc đổi production.

## 14/12/2026 · Ao, Chuồng và di chuyển · codex/p2-garden-greens
- Từ `b35a339`, [thao tác trực tiếp](qa/P2-ANIMALS-2026-12-14.md) ở `12c7503` dùng lại lệnh của bảng Việc. Nhân vật đi đến ô sau khi lệnh thành công.
- Kiểm kiểu, build, 597 Vitest và Chrome hai kích thước đạt. Đã dời nhãn khỏi cá và cửa chuồng. Còn thử điện thoại thật. Chưa merge hoặc triển khai.
