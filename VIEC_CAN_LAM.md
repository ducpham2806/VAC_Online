# VIỆC CẦN LÀM — VAC Online (Hương Đồng Gió Nội)

Danh sách việc duy nhất. Xong thì `[x]` + gạch + ghi ngày, không xóa dòng.
- Quyết định chờ PO: [docs/08_QUYET_DINH.md](docs/08_QUYET_DINH.md) (không chép lại ở đây).
- Thẻ việc phát triển: [docs/07_LO_TRINH.md](docs/07_LO_TRINH.md) LT-10.
- Bản cũ của file này (sprint S0–S5, việc đã xong): [docs/archive/VIEC_CAN_LAM-2026-11-10-truoc-rut-gon.md](docs/archive/VIEC_CAN_LAM-2026-11-10-truoc-rut-gon.md).

## A. Việc anh (PO)
### A0. Câu hỏi đang chờ anh (`docs/08_QUYET_DINH.md`)
- [x] ~~Duyệt bộ tài liệu mới + mọi đề xuất~~ ✅ 2026-11-10 (QD-18…32)
- [x] ~~QD-81: Supabase cho bản làm lại~~ ✅ 2026-11-10 — dùng project cũ, dữ liệu MVP bỏ được.
- [x] ~~QD-80: tạo 5 ảnh mẫu~~ ✅ 2026-11-10 — đã nhập vào `art/source/p0_ai/`.
- [x] ~~Kết nối Supabase của Claude tới project VAC~~ (11/11, đã thấy `znabynzbcimpesrxxxsz`)
- [x] ~~QD-82: cỡ gà + ảnh lúa không ụ bùn~~ ✅ 2026-11-10 (áp bằng script, không cần tạo lại ảnh).
- [ ] Trong lúc chờ: tạm dừng mở GĐ2 bản cũ (A1) hay vẫn làm tiếp?

### A1. Supabase / Vercel (bản MVP cũ — chỉ cần nếu vẫn mở GĐ2 cũ)
- [ ] Áp `0015_app_config_stage.sql`. Supabase sẽ hỏi xác nhận vì có `DROP POLICY IF EXISTS`.
- [ ] Mở GĐ2:
  - deploy Vercel với `VITE_GAME_STAGE=2`;
  - chạy `UPDATE public.app_config SET value = '2' WHERE key = 'game_stage';` (quay lại thì đặt `'1'`).
- [ ] Thử bản chạy thử GĐ2: https://claude.ai/artifact/Ujwb3Y19GPA24rTgxCt7vP
- [ ] Bật **Leaked password protection**: Dashboard → Authentication → Password.
- [ ] Xóa user test "Smoke Test" (`f1598bb5-…`).
- [ ] Thêm `{{ .Token }}` vào email template Reset Password.
- [ ] Quyết định giữ hay xóa hàm `rls_auto_enable()` (không phải của dự án).

## B. Đang làm — P0 Chốt nền (`docs/07_LO_TRINH.md` LT-10)
- [x] ~~P0-1 Bộ tài liệu mới `docs/00 → 08`~~ ✅ 2026-11-10
- [x] ~~P0-2 5 sprite mẫu (hình vẽ code; ảnh thật chờ QD-80)~~ ✅ 2026-11-10
- [x] ~~P0-3 ADR kiến trúc + cột `Seasons`~~ ✅ 2026-11-10
- [x] ~~P0-4 Thử nghiệm Edge Function một bản luật (máy cục bộ)~~ ✅ 2026-11-10
- [x] ~~P0-5 Wireframe HUD điều khiển lai~~ ✅ 2026-11-10
- [x] ~~P0-6 Đo độ trễ trên Supabase thật~~ (11/11, gộp P1-8)
- [ ] Trước khi mời người chơi thử: cho phép xóa dữ liệu kiểm thử của Claude trên DB thật (7 người chơi ẩn danh, 2 trạng thái, 4 dòng sổ cái, 8 sự kiện) hoặc giữ lại và bỏ qua khi báo cáo
- [x] ~~Lập thẻ P1 vertical slice~~ ✅ 2026-11-10 (`docs/07_LO_TRINH.md` LT-12)

## C. Đang làm — P1 Vertical slice (`docs/07_LO_TRINH.md` LT-12)
- [x] ~~P1-1 Atlas `slice`~~ ✅ 2026-11-10
- [x] ~~P1-2 Engine vào `src/engine/`~~ ✅ 2026-11-10
- [x] ~~P1-3 Scene điền trang đi bộ (`?p1`)~~ ✅ 2026-11-10
- [x] ~~P1-4 Chạm ô / kéo làm cả loạt~~ ✅ 2026-11-10
- [x] ~~P1-5 HUD lai~~ ✅ 2026-11-10
- [x] ~~P1-6 Mùa trên bản đồ + công tắc đổi mùa~~ ✅ 2026-11-10
- [x] ~~P1-7 Lưu cục bộ~~ ✅ 2026-11-10
- [x] ~~Duyệt số liệu P1-10 (QD-83)~~ ✅ 2026-11-10
- [x] ~~P1-10 Sửa nhà/giếng/chuồng + khai hoang~~ ✅ 2026-11-10
- [x] ~~Duyệt NPC, Chương 1, hướng dẫn (QD-84)~~ ✅ 2026-11-10
- [x] ~~P1-11 NPC có tim, Chương 1, hướng dẫn 15 phút đầu~~ ✅ 2026-11-10
- [ ] Thử `?p1` trên điện thoại thật (anh)
- [x] ~~Tạo 6 ảnh nhà / giếng / chuồng gà / NPC theo `art/prompts/p1_estate_npc.md`~~ ✅ 2026-11-11 (đã nhập vào `?p1`)
- [x] ~~Tạo 5 ảnh cây đa / bụi tre / đá / cỏ dại / rào theo `art/prompts/p1_nature.md`~~ ✅ 2026-11-11 (đã nhập vào `?p1`)
- [x] ~~NPC to thêm 15%, rào mới, cây xoan (QD-85)~~ ✅ 2026-11-11
- [x] ~~PO duyệt danh sách 8 loài cho P1-9~~ (QD-86, 11/11)
- [x] ~~PO duyệt số liệu P1-9: Bếp Củi, chỗ nuôi gà/vịt/cá, bảng đơn HTX~~ (QD-87, 11/11)
- [x] ~~PO tạo 7 ảnh theo `art/prompts/p1_species.md`~~ (đã nhập 11/11)
- [x] ~~P1-12: PO triển khai link `?p1`~~ (22/11, B đã bật nhật ký theo QD-96)
- [x] ~~P1-12: PO gửi lời mời và mẫu phản hồi LT-13~~ (23/11, PO xác nhận đã gửi lời mời).
- [ ] P1-12: thu mã, đối chiếu nhật ký, tính D1 và tổng hợp phản hồi ([phiếu P1-12](docs/GODOT-ONLINE.md#xuất-theo-mã-và-chốt-báo-cáo)).

## E. Kế hoạch đề xuất ngày 12/12/2026

- [x] ~~Đối chiếu main `3f9ca32` với bản thử và lập kế hoạch~~ (12/12). Phạm vi theo LT-01, LT-02 và AR-60. Giữ nguyên P1, URL chính và dữ liệu người chơi.

### E1. Kiểm bản Web P2 hiện tại · DONE

[Phiếu ngày 12/12](docs/qa/P2-WEB-2026-12-12.md)

**Mục tiêu** — Người chơi thu hoạch, nấu ăn và mở lại Kho trên cùng trình duyệt mà không mất hay nhận trùng vật phẩm. [Preview tháng 11](docs/qa/P2-GOI-MAP-2026-11-30.md#vercel-preview-cho-điện-thoại) là mốc đối chiếu. Ghi rõ commit của bản mới trong phiếu QA.

- [x] ~~Xuất Web cục bộ bằng Godot 4.7.2 theo [hướng dẫn](prototypes/vac-low-poly/README.md#xuất-web-cho-vercel-preview). Chạy `check-web-export.mjs` và [kiểm WebGL2](prototypes/vac-p2-godot/Godot-Thu-Trung-Hai-O/qa/check_web_browser.py). Lưu mã nguồn bản dựng, checksum và kết quả từng cỡ 1280×720, 844×390. Nếu thiếu WebGL2, ghi rõ chưa kiểm được.~~ (12/12)
- [x] ~~Ở mỗi cỡ, dùng hồ sơ thử riêng. Chạm thu sớm phải bị từ chối, thu ô chín hai lần chỉ vào Kho một lần. Tải lại cùng địa chỉ và đối chiếu Kho. Thử tiếp Ao, Chuồng và giao phiếu HTX. Đối chiếu tồn trước và sau với biên nhận.~~ (12/12)
- [x] ~~Nấu Cơm Trắng, rời Bếp rồi mở lại. Nhận và ăn một lần, tải lại rồi kiểm nguyên liệu và thành phẩm. Lưu ảnh có HUD, lỗi trình duyệt và bước tái hiện nếu sai. Đối chiếu với [ca mở lại Bếp](prototypes/vac-low-poly/integration/check_farm_kitchen_reentry.gd) và [ca Kho](prototypes/vac-low-poly/integration/check_farm_inventory_lifecycle.gd).~~ (12/12)

### E2. Hai việc song song · WAITING

- [ ] **P1-12** — Bắt đầu ngay khi có mã và phản hồi nhóm thật. Dùng [phiếu đối chiếu](docs/GODOT-ONLINE.md#xuất-theo-mã-và-chốt-báo-cáo), loại QA và xử lý mã trùng, thiếu. Ghi số bắt đầu, số ghép được, số hết ngày D1 theo giờ Việt Nam, khoảng D1 cả nhóm và bước rớt trong hướng dẫn. Nếu khoảng còn cắt ngưỡng LT-02, giữ trạng thái chờ. Nếu dưới ngưỡng, ưu tiên sửa điểm kẹt P1 và đo lại. Không đưa mã hay log vào Git.
- [x] ~~Sửa lỗi hiển thị bảng Việc, kiểm lại và đưa P2 lên Preview riêng~~ (12/12, `b20deb9`).
- [x] ~~[P2 · Thêm bảng đo trên Web](docs/qa/P2-FRAMES-2026-12-14.md).~~ (14/12)
- [x] ~~[Kéo qua luống, hàng đợi và hoạt ảnh làm việc](docs/qa/P2-QUEUE-2026-12-14.md).~~ (14/12)
- [x] ~~[Đi tới ô rồi làm và hủy giữa đường](docs/qa/P2-WALK-2026-12-14.md).~~ (14/12)
- [x] ~~[Chạm cá, gà, trứng và đi làm theo ô](docs/qa/P2-ANIMALS-2026-12-14.md).~~ (14/12)
- [x] ~~[Chạm ô, chọn giống và chăm cây](docs/qa/P2-PLOT-2026-12-14.md).~~ (14/12)
- [x] ~~[Luống Rau Muống và Hành Lá 3D](docs/qa/P2-GREENS-2026-12-14.md).~~ (14/12)
- [x] ~~[Tối ưu ô đất, kéo và kiểm hai món trên Web](docs/qa/P2-TOUCH-2026-12-14.md).~~ (14/12)
- [ ] **Thiết bị P2** — [Thử Preview trên Safari iPhone và Chrome Android](docs/qa/P2-TOUCH-2026-12-14.md). Ghi kết quả từng máy. Chặn tích hợp nếu còn lỗi mất vật phẩm hoặc không thể thao tác.

### E3. Bếp Củi và dữ liệu Đợt 1 · IN PROGRESS

- [x] ~~**AR-60** — Tích hợp [Bếp Củi 3D](docs/qa/P2-BEP-CUI-3D-2026-12-12.md) trên bản đồ và trong phòng, so ảnh trước và sau ở hai cỡ, kiểm chân cột, hũ, cửa lò, Nồi Đất, Mẹt Tre và hai món. Chạy lại E1.~~ (12/12, `9bf2a2f`, PO yêu cầu làm tiếp trước mốc thiết bị).
- [ ] **Nghiệm thu Bếp** — Duyệt bố cục và thử cả hai món trên điện thoại theo E2 trước khi chốt.
- [x] ~~**ADR-003** — Lập [bảng đối chiếu theo ID và trường](docs/qa/ADR-003-DOI-CHIEU-2026-12-12.md) giữa CSV, `GAME_CATALOG` và hai seed SQL. Tách ID thiếu, giá và XP, trần giá, chữ và năng lượng.~~ (12/12)
- [x] ~~**ADR-003** — PO duyệt. Chuyển catalog và công thức sang CSV, giữ số trong code và hai trần Homestay theo mặc định SQL. Sinh TS, SQL và [bảng tổng hợp](docs/generated/catalog.md), kiểm tự động trong CI.~~ (12/12, QD-45)
- [x] ~~[Đối chiếu 23 loài Đợt 1 và Chương 2](docs/qa/P2-DOT-1-CHUONG-2-2026-12-12.md) với engine, bảng Việc, Kho, mô hình và bài kiểm.~~ (12/12)
- [x] ~~**Kho P2** — Hiện tồn Rau Muống, Ngô, Hành và Cải sau khi thu, nấu và mở lại. Kiểm ở cả hai cỡ.~~ ([12/12](docs/qa/P2-KHO-2026-12-12.md))
- [x] ~~[Ngô, Cải và Gà Ri 3D](docs/qa/P2-LUONG-GA-RI-2026-12-13.md) theo ô, kiểm thu hoạch và mở lại.~~ (13/12)
- [x] ~~[Chương 2 trên hồ sơ thử riêng](docs/qa/P2-CHUONG-2-2026-12-13.md) · Kiểm bộ đếm, cấp, thứ tự, lựa chọn và thưởng một lần. Giữ khóa ở bản thường.~~ (13/12)
- [x] ~~[P2 · Vân vật liệu, chi tiết công trình và dáng đi](docs/qa/P2-HARVEST-2026-12-14.md).~~ (14/12)
- [x] ~~[P2 · Model, địa hình, camera, chuyển động, báo thu hoạch và mua đất](docs/qa/P2-VALLEY-2026-12-14.md).~~ (14/12)
- [x] ~~[Đưa các công trình P2 lên cùng thửa đất và thử model mới](docs/qa/P2-LAND-2026-12-14.md).~~ (14/12)
- [x] ~~[Đồng bộ luật thưởng Chương 2 với server thử và kiểm toàn vẹn bản lưu](docs/qa/P2-SERVER-CH2-2026-12-13.md).~~ (13/12)
- [ ] **Trước khi mở rộng beta** — Chốt mốc Lễ Cơm Mới giữa LT-02, LT-05 và TG-50 với PO. Chỉ mở nội dung sau khi qua cổng P1 và chốt phạm vi. Giữ các luật còn chờ ở [bàn giao](docs/SESSION-HANDOFF.md).

## F. Nhật ký
Nhật ký chính: [docs/WORKLOG.md](docs/WORKLOG.md) (≤ 3 mục). Việc đã xong: [docs/COMPLETED.md](docs/COMPLETED.md).
