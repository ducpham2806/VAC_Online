# Nhật ký — tháng 11/2026 (mục cũ chuyển nguyên văn từ docs/WORKLOG.md)

## 03/11/2026 · Chuẩn bị mở GĐ2 WAITING PO · ccr-0f19bfc4-fkqi1b (đã merge PR #2)
- Sprite tạm Lán Thợ + Chú Tư + Cô Năm (atlas `world` 62 khung, 0 pixel đen); `0015_app_config_stage` + `stage_switch.test.sql`; bản chạy thử GĐ2 (Artifact riêng tư), Playwright chạy Bếp → Cơm → thuê thợ, 0 lỗi.
- Áp `0014` lên DB thật (27 RPC, `anon` bị chặn). `0015` chưa áp (Supabase hỏi xác nhận, hết 60 giây).
- Kiểm: typecheck, 178 test, build, test:sql (7 file), test:art PASS.
- **Dừng ở:** chờ PO xác nhận áp `0015`, rồi merge + deploy + bật GĐ2.

## 10/11/2026 · TOOLING-01 DONE (chờ PO duyệt kế hoạch) · claude/gifted-faraday-2q851c
- Cài Game_Studio_Agent `c5dac46` đầy đủ ở `.agents/game-studio/` (297 file, 116 skill, 21 vai trò), manifest băm từng file, `/vac-studio` + `docs/studio/INDEX.md` (đường đọc ngắn cho VAC, đánh dấu skill Phaser 4 cần đối chiếu Phaser 3).
- Graphify `0.9.105`+SQL: skill `/graphify`, hook `graphify-guard.sh`, `scripts/graphify-build.sh` chạy ở SessionStart; đồ thị 1.347 nút / 3.117 cạnh, `graphify-out/` không commit.
- Rút `AGENTS.md` 19.740 → 5.900 ký tự, thêm `CLAUDE.md`; nhật ký chuyển từ `VIEC_CAN_LAM.md` F sang WORKLOG/COMPLETED/HANDOFF; `npm run check:docs` + bước CI.
- Viết `docs/REVIEW-2026-11-10.md` + kế hoạch đề xuất (sau gộp vào `docs/07_LO_TRINH.md`). Không đổi code game/DB/kinh tế.
- Kiểm tra: typecheck, 178 test, build, check:docs PASS. Chưa chạy test:sql/test:art (không đụng `supabase/`, `tools/art/`).

## 10/11/2026 · DOCS-01 DONE (chờ PO duyệt nội dung) · claude/gifted-faraday-2q851c
- PO chọn 4 phương án: điều khiển lai đi + chạm, thời gian lai (giờ thật + 4 mùa theo tuần + ⚡ việc nặng), lưu trữ bộ cũ, bản thử 1 miền (QD-13…16).
- 4 agent trích nội dung bộ cũ; viết mới `docs/00 → 08` với mã mục và sổ quyết định; bộ cũ vào `docs_archive_merged/v1-2026-11-10/`, CSV → `data/catalog.csv`.
- `check:docs` thêm kiểm mã mục (thử: dẫn `GP-99` thì báo lỗi). Sửa agent/skill/rule, AGENTS, README, `VIEC_CAN_LAM.md` (rút gọn), chú thích code.
- Kiểm: typecheck, 178 test, build, check:docs PASS.
- **Dừng ở:** chờ PO duyệt tài liệu + trả lời các câu chờ (nay là QD-19…33).

## 10/11/2026 · P0 chốt nền DONE (trừ P0-6) · claude/gifted-faraday-2q851c
- PO duyệt mọi đề xuất (QD-18…32). PO không cấp API key ảnh (QD-33); em đã tạo môi trường cloud riêng `VAC_Online` (chỉ mở `api.openai.com`), không lưu khóa nào.
- P0-3: 3 ADR (`docs/adr/`); cột `Seasons` trong `data/catalog.csv` + `src/data/seasons.ts`; `src/domain/season.ts` (lịch 4 mùa, KT-17); test: mỗi miền Đợt 1 có ≥ 6 cây/mùa.
- P0-4: `prototypes/p0-4-edge/` — luật TS đóng gói chạy trên Deno, `farm_states` + `ledger` + khóa lạc quan. Kết quả: p95 3,1 ms ở máy cục bộ; song song có thử lại; sổ cái khớp. Chưa đo trên Supabase thật (QD-81).
- P0-5: wireframe HUD lai + ảnh 2 cỡ. Phát hiện: thanh công cụ phải thu gọn (UI-20).
- P0-2: 28 khung mẫu vẽ bằng code (`tools/art/codeart_p0_samples.py`, 0 pixel lạc bảng); prompt cho PO: `art/prompts/p0_samples.md`.
- Kiểm: typecheck, 190 test, build, check:docs, test:art, `run-local.sh` PASS.
- **Dừng ở:** chờ PO trả lời QD-80 (ảnh thật) và QD-81 (project Supabase mới) → P0-6, rồi lập thẻ P1.

## 10/11/2026 · P0-2 ảnh thật (QD-80) + QD-81 · claude/gifted-faraday-2q851c (PR #3 đã merge; nhánh làm lại từ main)
- PO đẩy 5 tấm ảnh AI vào `art/source/inbox/` (commit `b2448fc` trên main). Viết `tools/art/import_sheet.py`: cắt nhiều khung/tấm, chung tỉ lệ thu, thu bằng màu đa số; lật gương hàng "trái" (ảnh AI vẽ cả 2 hàng quay phải); cắt mép ô nền để lát liền.
- Kết quả `art/source/p0_ai/`: 28 khung, 0 pixel lạc bảng / gần đen; `preview_x4.png`, cảnh ghép `scene_x3.png`. Thêm 3 test vào `test_pipeline.py`.
- QD-81: PO cho dùng project Supabase cũ, dữ liệu MVP bỏ được, viết lại schema một lần (thay QD-20; KY-31, AGENTS D1.4).
- P0-6 **BLOCKED**: kết nối Supabase của phiên chỉ thấy project "Nam_A_CRM", không thấy project VAC `znabynzbcimpesrxxxsz`. Không đụng project CRM.
- Kiểm: test:art (6 test), check:docs, typecheck, test, build — xem commit.
- **Dừng ở:** PO nối Supabase tới project VAC → P0-6; PO trả lời QD-82 (cỡ gà, lúa không ụ bùn); lập thẻ P1.

## 10/11/2026 · P1-1…3 DONE + QD-82 · claude/gifted-faraday-2q851c
- QD-82 (PO đồng ý): `import_sheet.py` thêm `fit` (gà ~40×40 trong khung 48) và `strip_soil` (lúa bỏ ụ bùn); không cần PO tạo lại ảnh. +1 test asset.
- Thẻ P1 viết ở `07` LT-12 (12 thẻ; P1-8 BLOCKED chờ quyền Supabase project VAC).
- P1-1: atlas `public/assets/atlas/slice.*` (28 khung), audit: 0 pixel đen, 100% bảng 64 màu, đúng cỡ.
- P1-2: engine chuyển `prototypes/p0-4-edge/engine.ts` → `src/engine/applyActions.ts`; prototype chỉ re-export; `build-engine.sh` vẫn đóng gói được.
- P1-3: `src/game/slice/` — bản đồ 30×18 ô, A* tìm đường (chạm vật cản → ô sát nó), joystick nổi góc dưới trái, kéo xem bản đồ; mở bằng `?p1`, game MVP không đổi. 11 test mới. Chạy thật Playwright 1280×720 + 844×390: chạm đi tới ô (11,9), joystick đi phải 4 ô, 0 lỗi JS; ảnh `docs/screenshots/p1-3-*.png`.
- Kiểm: typecheck, 201 test, build, test:art, check:docs PASS.
- **Dừng ở:** P1-4 (chạm ô → công cụ tự chọn, kéo làm cả loạt, gọi engine) và P1-5 (HUD). P0-6/P1-8 chờ quyền Supabase.

## 10/11/2026 · P1-4 + P1-5 DONE · claude/gifted-faraday-2q851c
- P1-4: `src/domain/tools.ts` (GP-02 công cụ tự chọn, tầm 1 ô, kéo cả loạt ≤ 12 ô chốt công cụ theo ô đầu, giai đoạn hình cây); `useSliceStore` gọi `applyActions`; scene: chạm ô xa → đi tới rồi làm, kéo trên ruộng = làm cả loạt, kéo chỗ khác = xem bản đồ. Bản đồ: 6 ô ruộng + đất hoang.
- P1-5: `src/ui/hud/SliceHud.tsx` theo UI-20/30: cấp + XP, mùa + còn N ngày, 🪙💎⚡, nút hành động, thanh công cụ thu gọn 8 ô, túi hạt lọc mùa, dock (Kho bán HTX; Đơn/Gia Phả/Bạn báo thẻ sau), thông báo. Thêm `.touch-btn-44`.
- GP-02 và UI-20 ghi thêm luật tầm làm việc, chốt công cụ khi kéo, nút hành động.
- Kiểm: typecheck, 216 test (+15), build, test:art, check:docs PASS. `tools/qa/p1-slice-smoke.cjs` ở 1280×720 + 844×390: gieo 1 + kéo gieo 5, kéo tưới 6, nút gặt 1 + kéo gặt 5, bán 12 lúa +48 🪙; 0 nút < 44 px; 0 lỗi JS.
- Lưu ý: ảnh chụp toàn màn ở 844×390 có ô trắng sau khung mùa khi đang có thông báo; chụp 1 pixel thì đúng màu — nghi lỗi chụp của Chromium headless trên canvas WebGL, chưa kiểm trên máy thật.
- **Dừng ở:** P1-6 (mùa trên bản đồ, công tắc đổi mùa), P1-7 (lưu cục bộ). P1-8 chờ quyền Supabase.

## 10/11/2026 · P1-6 + P1-7 DONE · claude/gifted-faraday-2q851c
- P1-6: cỏ Hạ/Thu sinh từ cỏ Xuân bằng đổi màu khóa bảng (AR-11), atlas `slice` 30 khung; scene đổi cỏ, tông ao và tán cây theo mùa; đất hoang tô sẫm để luôn thấy ranh giới. Công tắc mùa trong ⚙️ (Lịch thật / 4 mùa); engine nhận `ctx.season` tùy chọn (chỉ client bản thử). Túi hạt lọc theo mùa đang áp dụng; mùa không có giống thì báo rõ.
- P1-7: `useSliceStore` lưu `vac_slice_save_v1` (version 1, chỉ lưu save + giống + công tắc mùa); bản hỏng/khác phiên bản → chơi lại; `reconcileSliceSave` khớp ô ruộng với bản đồ. Nút "Chơi lại từ đầu" có xác nhận.
- Kiểm: typecheck, 225 test (+9), build, test:art, check:docs PASS. `tools/qa/p1-slice-smoke.cjs` 2 cỡ: 4 mùa đổi đúng (bản đồ + HUD), Đông túi hạt trống, tải lại trang giữ ô đã gieo và vàng; 0 nút < 44 px; 0 lỗi JS.
- **Dừng ở:** P1-8 chờ quyền Supabase project VAC; P1-9 chờ PO duyệt 8 loài; P1-10 (sửa nhà/giếng/chuồng, khai hoang) làm được ngay.

## 10/11/2026 · P1-10 Bước 1: đề xuất số liệu, chờ PO (QD-83) · claude/gifted-faraday-2q851c
- Impact report: (1) core VAC: thêm vòng dọn chướng ngại → vật liệu → sửa hạng mục, không đổi gieo/tưới/gặt; (2) kinh tế: CÓ — 2 vật liệu mới `MAT_GO`/`MAT_DA`, giá sửa, ⚡ dọn đá/gốc cây (KT-20 "chốt ở P1"), khai hoang thêm 22 ô ruộng; (3) art/UI: hạng mục đổ nát/đã sửa vẽ tạm từ atlas `world` (tô tối + đống gạch), cần PO tạo ảnh thật sau; (4) module cũ: MVP không đổi, engine thêm 3 action `CLEAR`/`REPAIR`/`RECLAIM`, bản lưu bản thử lên version 2 có `migrate`; (5) DB: chưa (P1-8 BLOCKED), engine dùng chung nên không viết luật SQL riêng.
- Tổng chi để sửa đủ 3 hạng mục: 1.200🪙 + 12 Gỗ + 6 Đá; bản đồ có 3 cụm gốc cây (15 Gỗ) và 3 tảng đá (9 Đá), dư một chút. Người mới có 2.500🪙. Vật liệu hữu hạn trong bản thử (không mọc lại).
- Khai hoang: vùng 1 (8 ô) 500🪙, vùng 2 (14 ô) 625🪙, mỗi vùng 5⚡ +45 XP +25 Phong Thủy. Sửa hạng mục +20/30/40 Phong Thủy (giếng/chuồng/nhà); mốc thưởng Phong Thủy để sau.
- **Dừng ở:** chờ PO duyệt QD-83 (hoặc sửa số), rồi mới code P1-10.

## 10/11/2026 · P1-11 Bước 1: đề xuất, chờ PO (QD-84) · claude/gifted-faraday-2q851c
- Impact report: (1) core VAC: CÓ — thêm NPC có tim (GP-50), Chương 1 (TG-30, TG-40) và hướng dẫn (GP-62) vào bản thử; không đổi vòng gieo/tưới/gặt; (2) kinh tế: CÓ — thưởng Chương 1 (dùng số đang có: 600🪙 + 15💎 + 100 XP + nhánh tình nghĩa +30 Phong Thủy +3 Nghĩa Xóm / thực dụng +350🪙), quà tặng tiêu hàng trong Kho; (3) art/UI: Bác Bảy dùng hình `bacbay_idle` có sẵn, Cô Hương tạm dùng hình nông dân nữ của atlas `world`; hộp thoại + nút Nói chuyện / Tặng quà, thanh hướng dẫn thu gọn được; (4) module cũ: MVP và `src/domain/tutorial.ts` không đổi, bản thử có danh sách bước riêng; engine thêm `TALK`, `GIFT`, `CHOOSE_PATH`, `CLAIM_CHAPTER`; bản lưu bản thử lên version 3 (đọc được v1, v2); (5) DB: chưa (P1-8).
- Kiểm "không kẹt": người mới 2.500🪙; đi hết 8 bước tốn ~800🪙 (giếng 300 + nhà 500 + hạt lúa), ⚡ 12/50 (2 đá + 2 gốc cây). Lúa chín ~2 phút.
- **Dừng ở:** chờ PO duyệt QD-84 (hoặc sửa), rồi mới code P1-11.

## 10/11/2026 · P1-10 DONE (QD-83 PO duyệt) · claude/gifted-faraday-2q851c
- PO duyệt QD-83 theo đề xuất (giếng khóa tưới cả loạt, vật liệu hữu hạn, khai hoang theo vùng). Ghi vào `03` KT-15 (viết lại theo vùng), KT-18 (mới), KT-20; `01` GP-02, GP-14; tiền tố `MAT_` vào TQ-06 + AGENTS D1.4.
- Code: `src/domain/estate.ts` (dọn / sửa / khai hoang, hàm thuần), bố cục chuyển sang `src/data/estateLayout.ts`; engine thêm `CLEAR`/`REPAIR`/`RECLAIM` + khóa tưới 1 ô/lô khi giếng chưa sửa; `estateTarget.ts` (chạm đối tượng ra việc gì); store hỏi lại trước khi tiêu vàng (`pending`); scene: đá/cây biến mất khi dọn, hạng mục đổ nát xỉn tối + biển "cần sửa", chuồng chưa sửa không có gà, vùng kế tiếp có khung mờ; Kho hiện vật liệu + Phong Thủy. Bản lưu lên version 2 (đọc được v1).
- Kiểm: typecheck, 250 test (+25), build, check:docs PASS. Smoke 2 cỡ: tưới khi giếng hỏng 1/6 ô; dọn 2 đá + 3 gốc cây, sửa đủ 3 hạng mục (Phong Thủy 90), khai hoang vùng 1 (+8 ô); sau khi sửa giếng kéo tưới cả loạt; tải lại giữ tiến trình; 0 nút < 44 px.
- Chưa: không có SQL vì 3 thao tác mới chỉ chạy trong engine dùng chung (Edge Function, P1-8). Hình đổ nát/đã sửa vẫn là hình tạm.
- **Dừng ở:** P1-9 chờ PO duyệt 8 loài; P1-8 chờ quyền Supabase; P1-11 làm được (cần P1-10 ✓).

## 10/11/2026 · P1-11 DONE (QD-84 PO duyệt) · claude/gifted-faraday-2q851c
- PO duyệt QD-84 theo đề xuất. Ghi `03` KT-19 (mới), `01` GP-50, GP-62, `02` TG-40, `04` KY-90.
- Code: `src/domain/npc.ts` (tim, nói chuyện, tặng quà theo ngày giờ VN), `src/domain/story.ts` (chọn hướng, Chương 1, thưởng từ `src/data/quests.ts`), `src/data/npcs.ts`; engine thêm `TALK`/`GIFT`/`CHOOSE_PATH`/`CLAIM_CHAPTER`; `sliceTutorial.ts` 8 bước, mũi tên chỉ chỗ lấy vật liệu khi thiếu; HUD `SliceStoryHud.tsx` (cảnh mở đầu, thanh hướng dẫn chạm xuyên, hộp thoại NPC, Sổ Gia Phả); NPC trên bản đồ có 💬. Bản lưu version 3 (đọc được v1, v2).
- Kiểm: typecheck, 270 test (+20), build, test:art, check:docs PASS. `tools/qa/p1-tutorial-smoke.cjs` (mới) 2 cỡ: người mới theo đúng thanh hướng dẫn đi hết 8 bước rồi nhận Chương 1, không kẹt, 0 lỗi JS (cho lúa chín ngay). `p1-slice-smoke.cjs` 2 cỡ: thêm cảnh mở đầu, Gia Phả, tặng quà, nhận Chương 1; 0 nút < 44 px.
- Sửa trong lúc kiểm: thanh hướng dẫn che ruộng ở 844×390 → cho chạm xuyên. Lưu ý: chạy kiểm khói thì đừng sửa file khi Vite đang chạy (Vite tải lại trang).
- **Dừng ở:** P1-9 chờ PO duyệt 8 loài; P1-8 chờ quyền Supabase; sau đó P1-12 chơi thử.

## 11/11/2026 · Nhập 6 ảnh P1 của PO (nhà, giếng, chuồng gà, NPC, chân dung) · claude/gifted-faraday-2q851c
- PO đẩy 6 ảnh lên `main` (`9450a80`); gộp `main` vào nhánh. `import_sheet.py --p1` → `art/source/p1_ai/` 17 khung (0 lạc bảng, 0 pixel đen, alpha 0/255, đúng cỡ AR-20) → atlas `public/assets/atlas/estate.*`; chân dung → `public/assets/portraits/`.
- `?p1`: nhà/giếng/chuồng gà đổi khung đổ nát → đã sửa (bỏ tô tối), chuồng gà tre đặt ở góc sân; Bác Bảy, Cô Hương dùng ảnh mới (2 khung đứng, 2 khung nói khi mở hộp thoại); chân dung trong hộp thoại NPC và cảnh mở đầu (Bá Kiến).
- Kiểm: typecheck, 270 test, build, test:art, check:docs PASS; smoke 2 cỡ + người mới theo hướng dẫn (844×390) PASS, 0 lỗi JS, 0 nút < 44 px. Ảnh: `docs/screenshots/p1-art-estate-{broken,repaired}-1280x720.png`.
- 11/11 (tiếp): nhập thêm 5 ảnh thiên nhiên (`580bca3`): cây đa, 2 bụi tre, 3 đá, 3 cỏ dại, 2 đoạn rào → atlas `estate` 28 khung (0 lạc bảng, 0 pixel đen). Rào AI vẽ xéo → `import_sheet.py` thêm `shear` nắn rail thành ngang; scene ghép rào chồng mép 6 px, dàn đều khớp mép. `?p1` bỏ hẳn atlas `world`. Smoke 2 cỡ + người mới PASS, 0 lỗi JS, 0 nút < 44 px.
- 11/11 (tiếp 2): PO yêu cầu NPC +15% → QD-85, NPC nhập lại ở khung 56×74 (không phóng trong game, giữ nét pixel). PO tạo lại rào (vẽ thẳng, bỏ `shear`) và gửi cây xoan (`48edc92`, `7b73099`): gốc cây chặt lấy Gỗ đổi sang xoan già; cây đa thành 1 cây cổ thụ đầu làng `D` (góc trên phải, chắn lối, chạm thì nhắc không chặt). Atlas `estate` 29 khung, 0 lạc bảng, 0 pixel đen. 271 test; smoke 2 cỡ + người mới PASS. Ảnh: `docs/screenshots/p1-art-trees-1280x720.png`.
- **Dừng ở:** P1-9 (chờ duyệt 8 loài), P1-8 (chờ quyền Supabase).

## 11/11/2026 · P1-9 bắt đầu (QD-86 PO duyệt 8 loài) · claude/gifted-faraday-2q851c
- PO duyệt bộ 8 loài Xuân + Thu → QD-86. Code: `src/data/sliceContent.ts` (8 loài, 2 món, 2 mùa); `sowableSeeds` chỉ còn 5 cây bản thử (Hạ: Lúa, Rau Muống; Đông: Ngô, Hành, Cải).
- Prompt 7 ảnh mới: `art/prompts/p1_species.md` (4 cây, vịt, Bếp Củi đổ nát/đã sửa, 2 món).
- Kiểm: typecheck, 273 test (+2) PASS.
- Phát hiện: dữ liệu chưa có luật cho vật nuôi ăn cám (Cối Xay Cám hoãn); Bếp Củi khóa ở Giai đoạn 2 (`CRAFT_MIN_STAGE`); cấp mở của Cải/Bếp (Lv4), Vịt (Lv6) xa so với XP bản thử.
- **Dừng ở:** chờ PO duyệt đề xuất số liệu Bếp Củi, chỗ nuôi, bảng đơn HTX (đã gửi trong chat); chờ 7 ảnh.

## 11/11/2026 · P1-9 code xong (QD-87 PO duyệt) · claude/gifted-faraday-2q851c
- PO duyệt QD-87. Ghi `03` KT-14 (đơn HTX), KT-18 (Bếp Củi), KT-21 (mới: cấp mở riêng bản thử, chỗ nuôi, chưa cho ăn); `01` GP-13, GP-30, GP-40; `04` KY-90.
- Code: `src/domain/orders.ts` (bảng 3 đơn, hệ số 1,2/1,35/1,5, bỏ đơn chờ 10 phút); `estate.ts` thêm hạng mục `KITCHEN` (`K` cạnh nhà) + 9 chỗ nuôi (`COOP`/`POND`, chỗ gà mở khi sửa Chuồng); `cooking.ts` thêm `KitchenRules` tùy chọn; `plant` thêm cấp mở thay thế tùy chọn; engine `ctx.slice` + 7 thao tác (`COOK`, `COLLECT_DISH`, `EAT`, `DISCOVER`, `REFRESH_ORDERS`, `DELIVER_ORDER`, `SKIP_ORDER`); HUD `SliceKitchenHud.tsx` (bảng nấu + Nồi Đất, bảng đơn), Kho có nút Ăn; scene vẽ chỗ nuôi (khung mờ khi trống, biểu tượng khi tới lứa), bỏ gà/cá trang trí. Bản lưu v4.
- Kiểm: typecheck, 289 test (+16), build, check:docs PASS. Smoke cũ 2 cỡ + người mới (844×390) PASS. `tools/qa/p1-9-smoke.cjs` (mới) 2 cỡ: sửa chuồng → thả gà/vịt/cá → thu; sửa Bếp → nấu Cơm → lấy → Nồi Đất tìm Canh → ăn hồi ⚡; bảng 3 đơn → giao đúng thưởng → bỏ đơn; tải lại giữ; 0 nút < 44 px; 0 lỗi JS. Ảnh `docs/screenshots/p1-9-*`.
- `/vac-balance-check`: Lúa lãi/phút và XP/phút cao nhất (3,33🪙, 0,56 XP mỗi ô) — cây cấp cao kém cây cấp 1 (cần chạm nhiều hơn, chưa đo); Cơm bán lỗ 1🪙 so với bán Lúa, Canh lời 1🪙 (món dùng để hồi ⚡ và giao đơn); Sources/Sinks NOT ASSESSED — chưa có người chơi.
- **Dừng ở:** chờ 7 ảnh PO (`art/prompts/p1_species.md`); đang dùng hình tạm (atlas `wave1`, Bếp vẽ bằng code). Sau đó P1-8 (Supabase), P1-12.

## 11/11/2026 · P1-9 DONE: nhập 7 ảnh loài mới của PO · claude/gifted-faraday-2q851c
- Gộp `main` (`9730ada`): Rau Muống, Ngô, Hành & Mùi, Cải (4 giai đoạn), vịt, Bếp Củi (đổ nát/đã sửa), 2 món.
- `import_sheet.py`: cây/vịt vào `art/source/p0_ai/` → atlas `slice` (48 khung, khung cũ giữ nguyên); Bếp + món vào `art/source/p1_ai/` → atlas `estate` (33 khung); icon món chép sang `src/assets/icons/PROD_01|03.png`. Thêm tách 2 hình chạm nhau trong cùng dải (Hành giai đoạn 3–4 chạm lá) + test (9 test art).
- HUD: icon món ở bảng nấu và Kho. 0 pixel đen, 0 lạc bảng.
- Kiểm: typecheck, 289 test, test:art, build, check:docs PASS; `p1-9-smoke.cjs` 2 cỡ PASS (thêm ảnh ruộng 5 cây), 0 lỗi JS, 0 nút < 44 px. Ảnh `docs/screenshots/p1-9-*`.
- **Dừng ở:** P1-8 (chờ quyền Supabase), rồi P1-12 chơi thử.

## 11/11/2026 · P1-12 chuẩn bị chơi thử (QD-88) · claude/gifted-faraday-2q851c
- PO chọn: thu số liệu qua server sau P1-8; PO tự triển khai link (không có project Vercel cho VAC, tài khoản Vercel nối chỉ có nama-crm-hrm) → QD-88, kế hoạch `07` LT-13.
- Code: `src/game/slice/playtest.ts` (nhật ký ẩn danh `vac_slice_playtest_v1`: phiên, thao tác thành công theo loại, cấp, bước hướng dẫn; tối đa 3.000 sự kiện; mốc `sent` cho P1-8; gộp phiên mở 2 lần do StrictMode); `playtestMetrics.ts` (D1 theo giờ VN, phễu 8 bước, phiên đầu, cấp); `npm run playtest:report`; mã chơi thử ở ⚙️ Cài đặt.
- Kiểm: typecheck, 295 test (+6), build, check:docs PASS; smoke người mới 844×390: nhật ký đủ MOVE→DONE, 1 phiên; smoke p1-9 + slice 2 cỡ PASS, 0 lỗi JS, 0 nút < 44 px; bản build production (`vite preview`) chạy `?p1`, ghi sự kiện, không lộ công cụ dev.
- **Dừng ở:** chờ P1-8 (quyền Supabase VAC) để gửi sự kiện lên server; PO triển khai link + mời người chơi. Chưa có người chơi thử nào.

## 11/11/2026 · P1-8 DONE: lưu online (QD-89) — ĐÃ ÁP DB THẬT, ĐÃ TRIỂN KHAI FUNCTION · claude/gifted-faraday-2q851c
- PO duyệt QD-89, bật đăng nhập ẩn danh. Kết nối Supabase nay thấy project VAC `znabynzbcimpesrxxxsz` (17 bảng MVP, 0 dòng, chưa có function).
- Migration `0016_p1_state_ledger.sql` (chỉ thêm): `farm_states`, `ledger`, `_commit_farm_state` (chỉ service_role), `playtest_events` (chỉ thêm dòng của mình), view `playtest_logs`. Test `supabase/tests/p1_state.test.sql`. **Đã áp lên DB thật 11/11** (`apply_migration`); advisors: không cảnh báo mới ngoài "anonymous đọc dòng của mình" (chủ ý), cảnh báo cũ của MVP giữ nguyên.
- Edge Function `apply-actions` (luật `src/engine/sliceServer.ts` đóng gói `npm run build:edge`, kiểm dạng lô, token qua `getClaims`, CORS + `x-region`). **Đã triển khai 11/11** bằng Supabase CLI (`--use-api`; access token PO lưu ở môi trường, không vào repo). Môi trường cloud thêm host `znabynzbcimpesrxxxsz.supabase.co`.
- Client `src/services/sliceSync.ts`: đăng nhập ẩn danh (gộp gọi trùng), hàng chờ lưu máy, gửi lô 0,8 s, dựng lại = ảnh chụp server + hàng chờ, mất mạng thử lại 2–30 s, 404 → về chơi trên máy; gửi nhật ký chơi thử; HUD báo mất kết nối; online ẩn công tắc mùa / chơi lại; `?offline` cho kiểm thử khói.
- Kiểm: typecheck, 303 test, test:sql (8 file), build, check:docs PASS. Cục bộ (Postgres + Deno): p95 3,6 ms, sổ cái khớp. Thật: xử lý trên server p95 11 ms; từ máy cloud (xa, qua proxy) tính cả mạng p95 379 ms (vùng mặc định p95 ~3,4 s → ép `ap-southeast-1`); sổ cái khớp số dư. `tools/qa/p1-8-online-smoke.cjs` PASS (ONLINE → gieo lên server → xóa bản lưu máy, tải lại lấy từ server → nhật ký lên server). Smoke offline 3 kịch bản PASS.
- Dữ liệu kiểm thử còn trên DB thật: 7 người chơi ẩn danh, 2 trạng thái, 4 dòng sổ cái, 8 sự kiện (chờ PO cho xóa).
- **Dừng ở:** P1-12 — PO triển khai link, mời người chơi.

## 11/11/2026 · Rà soát dự án và bộ công cụ agent · codex/ra-soat-du-an (nền c58623e)
- Kiểm kê 999 tệp Git; tra Graphify cục bộ (1.984 nút), đối chiếu hai luồng MVP và P1 từ điểm vào tới lưu trạng thái.
- Đọc cấu hình Claude, 7 skill VAC, Graphify và 6 agent VAC; rà danh mục 116 skill và 21 playbook Game Studio (c5dac46). Skill dùng: Graphify, Supabase (đọc mã cục bộ).
- Kiểm thật: build và check:docs PASS. Typecheck thiếu kiểu Node; Vitest chưa cài; SQL thiếu Postgres cục bộ; test art thiếu numpy (6 lỗi import).
- **Dừng ở:** rà soát xong; P1-12 vẫn chờ PO phát hành link và mời người chơi.

## 11/11/2026 · Mẫu VFX tưới trong P1 · codex/p1-vfx-tuoi
- Kiểm atlas `slice` và `estate`, không pixel đen/lạc bảng/alpha lẻ. Skill dùng: vac-studio, vac-scope-check, vac-asset-audit, game-feel, technical-artist, vac-story-done.
- Mẫu dùng sự kiện tưới thành công của P1, vẽ giọt nước ở ô vừa tưới (AR-31). Tác động giới hạn ở hiển thị P1. Mẫu dùng lại atlas và bảng màu VAC.
- Kiểm: typecheck, 303 test, build, check:docs PASS. Chrome 1280×720 và 844×390: dùng nút hành động, VFX đúng ô rồi tự dọn, ô đã tưới không phát lại, 0 lỗi JS. Bản production mở P1 ở cả hai cỡ.
- **Dừng ở:** mẫu trên nhánh riêng, chờ PO xem. P1-12 vẫn theo LT-13.

## 11/11/2026 · Hoạt ảnh nông trại P1 · codex/p1-hoat-anh-nong-trai
- PO duyệt làm tiếp. Dùng vac-studio, game-feel, technical-artist, vac-asset-audit và vac-story-done.
- Tái dùng sprite và bảng màu VAC. Lớp công cụ tạo trong Phaser, thêm tư thế và VFX gieo/tưới/gặt, vật nuôi lệch nhịp, gợn ao (AR-30, AR-31).
- Typecheck, 303 test, build và check:docs PASS. Chrome ở 1280×720 và 844×390 xác nhận ba công cụ đạt kiểm màu/alpha, VFX đúng ô thành công, đi bộ ngắt tư thế, vật nuôi/ao chuyển động và không có lỗi JS.
- Smoke P1-9 hai cỡ PASS, hướng dẫn 844×390 tới DONE và nhận Chương 1. Bản production mở P1 hai cỡ.
- Nhánh đang chờ PO duyệt, còn bước kiểm trên điện thoại thật. Chơi thử P1-12 theo LT-13.

## 11/11/2026 · Đối chiếu engine cho web/PWA · codex/doi-chieu-engine-web-pwa
- Đối chiếu Godot 4, PixiJS và Phaser đang chạy. Đề xuất giữ Phaser 3 để phát hành P1 qua web/PWA, đóng gói `dist/` bằng Capacitor khi cần app.
- Đối chiếu trực tiếp `src/main.tsx`, manifest, service worker và cấu hình Capacitor. Manifest mở `/`, còn P1 vào bằng `/?p1`. Nếu PWA phục vụ P1, cần chọn đúng điểm vào.
- Kiểm thật `npm run build` trên main và `npm run check:docs` trên nhánh tư vấn. Chưa có số đo trên máy thật, APK hay bản iOS.
- Ghi nhận đề xuất để PO cân nhắc. P1-12 tiếp tục theo LT-13.

## 11/11/2026 · Kế hoạch chuyển P1 sang Godot · codex/ke-hoach-chuyen-godot
- PO chọn Godot 4, Web/PWA trước (QD-90). LT-14 ghi phạm vi P1, tác động, các bước và tiêu chí qua bước.
- Đối chiếu mã lưu/đồng bộ P1 và tài liệu Godot, Supabase chính thức. Dùng vac-studio, godot-export, game-production-scrum và Supabase.
- Giữ engine luật TS và Supabase trong đề xuất. Chốt riêng hành vi offline và phương án mang phiên/lưu cũ trước phát hành.
- `npm run check:docs` và `git diff --check` qua. Kế hoạch chờ PO duyệt bước thử Web/PWA trên máy thật.

## 11/11/2026 · Godot P1 bước 0 · codex/godot-p1-kiem-chung
- PO duyệt bắt đầu LT-14. Cảnh Godot 4.7.2 dùng lại sprite, mở Web/PWA, chạm gieo một ô và đọc lại trạng thái. Dùng vac-studio, godot-export và Supabase.
- Handler `apply-actions` dùng PostgreSQL tạm và danh tính thử. Chrome đọc đúng ô lúa sau tải lại, sổ cái có một giao dịch. Chrome mở lại từ cache khi mất mạng. WebKit trên máy tính đọc được nông trại.
- Link HTTPS thử đã qua Chrome và WebKit trên máy tính. Chrome đo một lần tải nguội khoảng 17,1 giây và tải lại 0,55 giây. WASM gửi dạng gzip 9,6 MiB.
- Kiểm typecheck, 303 test, build, test:sql 8 file, check:docs, Godot headless/export và màu 8 PNG đều qua. Cách chạy lại ở LT-14.
- Bước 0 đang chờ kiểm Chrome Android và Safari iPhone thật, gồm mở từ icon và đo tải/FPS.

## 11/11/2026 · Scene nông trại chỉnh tay trong Godot · codex/godot-scene-nong-trai
- PO yêu cầu dùng Godot trên Mac và có scene chỉnh tay. Dùng godot-tilemap. Bản đồ có các lớp cỏ, đất, node vật trang trí, điểm xuất phát và ô gieo chỉnh được.
- Mở Godot 4.7.2 từ ~/Applications, xác nhận bản đồ 2D và Inspector. Đã thử nhập sprite từ thư mục dự án sạch với `--prepare-only`.
- Xuất Web/PWA, thử Chrome ở 1280×720 và 844×390, tải lại giữ lúa, đọc cache khi mất mạng. WebKit mô phỏng đọc được. Ảnh đã chụp ở hai cỡ.
- Bản sao dời ô bằng scene nhận chạm ở vị trí mới, không gửi gieo ở vị trí cũ. PostgreSQL tạm ghi một lần trừ vàng. Typecheck, 303 test, build và check:docs qua.
- Dừng ở scene chỉnh tay trên nhánh riêng chờ PO duyệt. LT-14 bước 0 còn kiểm trên Android và iPhone thật.

## 11/11/2026 · Hoạt ảnh đi và gieo trong Godot · codex/godot-hoat-anh-di-gieo
- PO yêu cầu làm tiếp trên Mac. Godot có chạm để đi, phím mũi tên/WASD, hoạt ảnh 4 hướng và thứ tự lớp theo chân. Hai cột cỏ PO tô vẫn nằm trong bản cục bộ.
- Mở SpriteFrames trong Editor. Dùng godot-animation và vac-asset-audit. Kiểm 16 PNG về kích thước, nền, viền và bảng màu. Bỏ khung đi phải quay sai hướng khỏi clip Godot.
- Godot headless kiểm đi/dừng, phím ngắt chạm và VFX chỉ sau xác nhận gieo. Chrome hai cỡ và WebKit mô phỏng qua. Ảnh xác nhận che khuất, di chuyển và hiệu ứng. PostgreSQL tạm ghi một giao dịch.
- Typecheck, 303 test, build, Godot Web/PWA export và check:docs qua. Dừng ở nhánh chờ PO duyệt, còn kiểm điện thoại thật.

## 12/11/2026 · Joystick hai ngón trong Godot · codex/godot-joystick-cam-ung
- PO yêu cầu tiếp tục. Dùng godot-ui-control, dựng joystick nổi góc dưới trái trong scene chỉnh tay. Nhập clip đi phải đã bỏ khung sai hướng. Hai cột cỏ PO tô vẫn ở bản cục bộ.
- Chrome mô phỏng 1280×720 và 844×390: giữ joystick, dùng ngón khác gieo đúng một lần trên PostgreSQL tạm. Kéo qua ô, thả ngón, hủy chạm và nút HUD đều qua. Chụp ảnh hai cỡ.
- Godot headless kiểm vùng chết, giới hạn lực, mất focus và resize. Mở scene trong Godot Editor trên Mac. Typecheck, 303 test, build, Web/PWA export và check:docs qua.
- Dừng ở nhánh chờ PO duyệt, còn kiểm joystick, safe-area và mở từ icon trên điện thoại thật theo LT-14.

## 12/11/2026 · Camera nông trại Godot · codex/godot-camera-nong-trai
- PO yêu cầu tiếp tục LT-14. Camera bám chân, kéo đất trống hoặc hai ngón để xem, giới hạn theo lớp Ground. HUD và joystick neo màn hình. Scene chính mở trên Mac.
- Chrome mô phỏng 1280×720 và 844×390 kiểm kéo, giữ góc nhìn, chạm đúng ô sau kéo cùng joystick, bám lại và giữ mép. Mỗi lần ghi một giao dịch thử. WebKit đọc đúng ô đã lưu.
- Typecheck, 303 test, build, Godot headless, Web/PWA export và check:docs qua. Chụp ảnh hai cỡ.
- Dừng ở nhánh chờ PO duyệt. Bước 0 còn kiểm điện thoại thật. Bước 1 còn vòng ruộng bằng fixture.

## 12/11/2026 · Vòng ruộng Godot · codex/godot-vong-ruong
- PO duyệt làm tiếp LT-14. Dùng godot-gameplay-scripter. Một ô lúa nhận gieo, tưới, gặt theo trạng thái, kho có nút bán. Cảnh chỉnh được hình cây, đất ướt và VFX.
- Fixture Deno gọi engine, tăng tốc đồng hồ và giữ nông trại riêng trong bộ nhớ. Chrome 1280×720 và 844×390 chơi hết vòng, tải lại giữ kho, vàng/XP/thể lực đúng. WebKit đọc lại đúng kết quả.
- 303 test, typecheck, build, Godot headless và Web/PWA export, check:docs và kiểm 5 PNG qua. Ảnh hai cỡ đã chụp. Hai cột cỏ PO tô còn ở bản cục bộ.
- Dừng ở nhánh chờ PO duyệt, máy Mac có ô trống để thử. Còn kiểm điện thoại thật và mốc lưu online LT-14.

## 12/11/2026 · Godot lưu online · codex/godot-luu-online
- PO yêu cầu tiếp tục LT-14. Dùng skill Supabase. Web/native dùng chung transport, đăng nhập ẩn danh, làm mới phiên và lưu bản xem theo tài khoản. Nhật ký LT-13 bật bằng cấu hình.
- Chrome với Supabase Auth và PostgreSQL cục bộ chạy hết vòng. Token bị từ chối thì làm mới cùng tài khoản. Lệnh gieo mất phản hồi được đối chiếu bằng đọc lại, sổ cái ghi một lần. PWA đọc cache khi offline.
- WebKit có nông trại riêng, Godot native mở lại giữ phiên. Typecheck, 303 test, build Godot Web, check:docs qua. Ảnh hai cỡ đã chụp.
- Dừng ở nhánh chờ PO duyệt. Còn kiểm staging, phiên Phaser và thiết bị thật. Chưa triển khai lên Supabase thật.

## 12/11/2026 · Staging Godot Web/PWA · codex/godot-staging-pwa
- PO duyệt triển khai staging. Xuất Phaser và Godot cùng origin HTTPS tạm qua Cloudflare Tunnel, dùng Supabase Auth và PostgreSQL thử trên Mac.
- Godot Web dùng lại phiên Phaser qua Supabase SDK. Chrome và WebKit giữ cùng tài khoản. Chrome kiểm ô, kho, vàng, XP, token bị từ chối, hàng chờ Phaser và bán ở Godot rồi đọc lại trên Phaser.
- Chrome qua kiểm cài PWA, mở cache offline và giữ joystick khi gieo ở 844×390. Một lượt đo trên Mac tới khi đọc nông trại là 10,3 giây lần đầu và 1,4 giây khi tải lại. Typecheck, 303 test, build và check:docs qua.
- Dừng ở staging tạm chờ kiểm Android/iPhone thật và duyệt merge. Tiến trình người chơi thật chưa chuyển.

## 12/11/2026 · Lịch mùa trong Godot P1 · codex/godot-p1-seasons
- PO duyệt làm tiếp LT-14 bước 3. Godot hiển thị ngày trong mùa, đổi nền cỏ bằng bốn ảnh P1 và báo khi lúa trái vụ. Lịch build từ dữ liệu chuẩn, dùng giờ máy chủ.
- Chrome 1280×720 và 844×390 qua bốn mùa, Thu chuyển Đông khi đang chơi. Gặt và bán lúa trong Đông, gieo lại khi sang Xuân. Chạm ô và nút trái vụ đều không gửi lệnh. WebKit đọc đúng cây đã lưu.
- Typecheck, 303 test, build, Godot headless và Web/PWA export, check:docs và audit bốn ảnh qua. Chụp ảnh hai cỡ.
- Dừng ở bản cục bộ và nhánh chờ PO duyệt. Tiếp theo chuyển điền trang. Staging trước vẫn dùng để thử mở từ icon, cảm ứng và hiệu năng trên điện thoại thật.

## 13/11/2026 · Điền trang Godot P1 · codex/godot-p1-estate
- PO duyệt làm tiếp LT-14 bước 3. Chuyển dọn, sửa và khai hoang theo GP-14. Dùng sprite P1 và dữ liệu engine. Cảnh có marker chỉnh tay, tán cây và ao đổi màu theo mùa.
- Godot headless kiểm sáu chướng ngại, sửa giếng/chuồng/nhà, hai vùng mở tới 28 ô ruộng, xác nhận chi phí, tưới cả loạt và đọc lại. Chrome hai cỡ kiểm hủy, mở vùng, gieo ô mới, kéo hai ô. WebKit đọc lại tiến trình.
- Typecheck, 303 test, build, Web/PWA export, check:docs và audit ảnh qua. Đã chụp 1280×720 và 844×390.
- Dừng ở bản chạy cục bộ và nhánh chờ duyệt. Còn chuyển vật nuôi, Bếp Củi và đơn HTX, cùng kiểm PWA trên thiết bị thật.

## 14/11/2026 · Merge Godot điền trang vào main · codex/merge-godot-p1-estate
- PO yêu cầu merge main. Nhánh nguồn là `codex/godot-p1-estate` tại `953d210`, bản main trước gộp là `2d42566`.
- Giải quyết ba xung đột thêm cùng file bằng scene `estate_map.tscn`, TileSet và cấu hình Godot của main. Bản đồ 902 ô, tài nguyên và thiết lập Editor của PO được giữ trong cây gộp.
- Kiểm bản gộp bằng typecheck, 303 test, build và check:docs. Godot headless kiểm cảnh, lịch mùa, xác nhận/hủy, thiếu vật liệu và tìm đường. Xuất Web/PWA qua.
- Gộp mã và bàn giao vào main theo duyệt của PO. Còn chuyển vật nuôi, Bếp Củi, đơn HTX và kiểm PWA trên Android/iPhone thật.

## 15/11/2026 · Vật nuôi, Bếp Củi, đơn HTX trong Godot P1 · ccr-b91fc534-n2yctl
- PO yêu cầu làm tiếp theo kế hoạch, dùng bản Game Studio mới và graphify. Nâng bản ghim Game Studio lên `fa7b1db` (125 skill, 340 file), mở nhóm skill Godot trong INDEX. Dựng lại đồ thị graphify và dùng để tra luật P1-9.
- LT-14 bước 3: Godot có 9 chỗ nuôi (gà, vịt, cá) theo marker `Slot_<id>`, chọn 5 giống, bảng Kho (bán, ăn), Bếp Củi (nấu, lấy món, Nồi Đất) và bảng đơn HTX (giao, bỏ, tự xin đơn). Luật vẫn ở server, không đổi DB hay kinh tế.
- Kiểm thật: `tools/qa/godot-p1-9-flow.sh` chạy cảnh Godot không cửa sổ qua máy chủ thử, 41/41 bước. Typecheck, 303 test, build, xuất Web và check:docs qua. Chrome 1280×720 và 844×390 mở các bảng, 0 lỗi JS, ảnh `docs/screenshots/godot-p1-9-*`.
- Đã code và đẩy nhánh, chưa merge, chưa deploy. Chưa thử với Supabase thật và trên điện thoại. Còn NPC, Chương 1, hướng dẫn và âm thanh của bước 3.

## 15/11/2026 · Chương 1 trong Godot P1 · ccr-b91fc534-n2yctl
- PO duyệt nhánh vật nuôi, Bếp, đơn HTX: đã merge vào `main` tại `225f9b5`. PO yêu cầu làm tiếp cho xong Chương 1.
- LT-14 bước 3: Godot có cảnh mở đầu chọn hướng (TG-40), hướng dẫn 8 bước của Bác Bảy kèm mũi tên (GP-62), hai NPC có tim với nói chuyện và tặng quà (GP-50), Sổ Gia Phả nhận thưởng Chương 1 (TG-30), âm thanh tổng hợp theo AR-40 có nút tắt. Lời cảnh mở đầu chuyển vào `src/data/sliceStory.ts` để Phaser và Godot dùng chung. HUD hết tràn lề ở 1280×720. Không đổi luật, DB hay kinh tế.
- Kiểm thật: `tools/qa/godot-chapter1-flow.sh` 50/50 bước từ người chơi mới, `godot-p1-9-flow.sh` 41/41. Typecheck, 303 test, build, xuất Web, check:docs và kiểm thử hướng dẫn Phaser qua. Chrome hai cỡ bấm chuột thật qua cảnh mở đầu, NPC, Sổ; 0 lỗi JS. Ảnh `docs/screenshots/godot-ch1-*`.
- PO duyệt, đã merge vào `main` tại `667445e`. Chưa deploy. Chưa nghe âm thanh bằng tai (chỉ kiểm không lỗi), chưa thử Supabase thật và điện thoại. Tiếp theo là LT-14 bước 4.

## 18/11/2026 · Staging phát hành Godot P1 · codex/godot-p1-release-qa
- PO duyệt tiếp LT-14 bước 4. Dựng lại Godot và Phaser cùng origin HTTPS tạm, dùng Supabase Auth và PostgreSQL thử trên Mac.
- Chrome giữ cùng tài khoản, ô lúa và vàng qua hai client. Giả lập token lỗi thì làm mới phiên. Đạt kiểm điều kiện cài PWA, xem bản lưu khi mất mạng, kết nối lại, nhận phiên bản cache mới và mở lại nông trại trên Phaser. WebKit mở được cảnh đầu. Chrome phát tín hiệu âm thanh khi chuyển trang.
- Đo một lượt Chrome trên Mac từ tải đến đọc nông trại, 10,0 giây lần đầu và 1,3 giây với cache. Chụp ảnh hai cỡ. Typecheck, 303 test, build, Godot Web/PWA và check:docs qua.
- Script kiểm fixture chạy trên macOS bằng Python và tách cache từng lượt. Chương 1 qua 50/50, vật nuôi/Bếp/đơn HTX qua 41/41. Chờ kiểm mở từ icon, cảm ứng, âm thanh và hiệu năng trên Android/iPhone thật, cùng phương án cho bản lưu offline cũ.

## 18/11/2026 · Giữ bản lưu Phaser khi thử Godot P1 · codex/godot-p1-save-qa
- PO duyệt tiếp LT-14 bước 4. Tái hiện online ghi đè bản offline vì dùng chung ô lưu. Tách ô lưu cho `?p1&offline` và sao chép một lần bản chung còn trong trình duyệt.
- Chrome staging 1280×720 và 844×390 đọc mẫu v1 sau khi mở online. Giữ 4.321 vàng, 3 lúa và lựa chọn mở đầu qua tải lại. Godot đợi hàng chờ, Phaser gửi một lần và Godot thấy đúng ô lúa. Chụp đủ hai cỡ.
- Typecheck, 305 test, build và check:docs qua. Bản sửa chạy trên staging, chờ duyệt merge. Còn kiểm Android/iPhone thật và chốt phương án online/offline trước phát hành.
- PO yêu cầu tiếp tục kiểm PWA. Chrome 844×390 mô phỏng hai ngón giữ joystick, gieo và tải lại đúng ô. Mac kết nối iPhone 14 Pro Max qua iPhone Mirroring, điều khiển Safari gián đoạn trước khi mở staging. Chrome trên Mac thiếu lệnh cài qua DevTools. Chờ thử từ icon trực tiếp trên iPhone và Android.

## 18/11/2026 · Nhật ký chơi thử Godot P1 · codex/godot-p1-playtest-report
- PO yêu cầu phát triển tiếp. Nối mốc hướng dẫn và DONE vào nhật ký LT-13. Hàng chờ lưu theo tài khoản và tự thử lại. Mã chơi thử ở cuối Sổ Gia Phả.
- Godot online cục bộ qua Supabase Auth và PostgreSQL thử chạy Chương 1 50/50. Xuất view và chạy báo cáo thật, nhận đúng tám bước, DONE và nhận thưởng. D1 còn 0 người đủ điều kiện vì đây là lượt diễn tập.
- Chrome hai cỡ gửi phiên và mốc MOVE, có ảnh. Typecheck, 305 test, build, xuất Web/PWA và check:docs qua. Đã code trên nhánh riêng, chưa bật nhật ký trên URL thử công khai. Còn kiểm PWA trên Android/iPhone và chờ duyệt phát hành.
- PO duyệt merge `codex/godot-p1-playtest-report` tại `cf53a36` vào main, gồm bản lưu offline và bộ kiểm Godot trên Mac. Phát hành PWA và mời nhóm thử theo LT-13 vẫn chờ kiểm điện thoại thật.

## 19/11/2026 · Vùng an toàn Web/PWA Godot · codex/godot-pwa-safe-area
- Tiếp LT-14 bước 4 theo PO. Thêm `safe_area.gd` cho HUD, bảng danh sách và nội dung xác nhận; giữ lề gốc chỉnh trong scene. Bản Web đọc CSS safe-area, quy đổi theo canvas; cập nhật khi đổi kích thước. Native có nhánh đọc vùng an toàn nhưng chưa kiểm thiết bị.
- Xuất Web bằng Godot trên Mac từ bản sao tạm. Chrome 1280×720 và 844×390 qua kiểm vùng khuyết mô phỏng, đổi cỡ và đổi phía; có ảnh, không lỗi trình duyệt. Chương 1 qua 50/50; cảnh/tài nguyên qua kiểm cấu trúc. Typecheck, 305 test và build qua.
- Đã code trên nhánh riêng, chưa merge/phát hành. Còn kiểm icon PWA, cảm ứng, âm thanh và hiệu năng Android/iPhone thật. Dừng ở cổng nghiệm thu LT-14, chưa mở P1-12.

## 19/11/2026 · Sửa hoạt ảnh nông trại Godot · codex/godot-living-farm-animation
- PO yêu cầu sửa theo prompt repo. Đối chiếu `p0_samples`, `p1_estate_npc`, `p1_nature` và AR-30. Gà/vịt có nghỉ, mổ, rỉa lông, bước ngắn; cá lặn/nổi/nhảy; chân điền chủ theo quãng đường, sửa thứ tự đi ngang và hướng phải. NPC thở, nói, bước quanh trong vùng marker. Cây/lúa có gió giữ gốc. Dùng khung sẵn có, chưa có clip NPC đi đủ hướng.
- Thêm cảnh `animation_preview.tscn` chạy F6 không chạm bản lưu. Godot trên Mac xuất Web; kiểm chuyển động 19/19, Chương 1 50/50, vật nuôi/Bếp/đơn 41/41. Chrome cảnh thật và preview hai cỡ UI-10 không lỗi; đã chụp ảnh và ghi WebM. Kiểm màu/viền/nền 52 PNG nguồn qua; không đổi PNG. Typecheck, 305 test và build qua.
- Nhánh kế thừa safe-area `94ae93e`, chưa merge/phát hành, không đổi DB/kinh tế. Dừng ở nghiệm thu hình ảnh; điện thoại thật chưa kiểm. Bằng chứng tạm tại `/private/tmp/vac-animation-current`, ảnh/video `godot-animation-*` trong thư mục visualizations của phiên.
- PO góp ý bước ngang và đầu cá. Đã dựng 8 khung đi ngang có chân trụ và chân vung, thêm atlas bước gà/vịt và NPC. Cá xoay theo cung, đầu lên khi bật và chúi khi rơi. Motion 25/25, 5 atlas qua kiểm palette và alpha. Chrome cảnh F6 hai cỡ qua, có WebM lượt sửa. Chờ PO xem lại chuyển động trên nhánh.
- PO thấy chân bị bóp. Phục hồi dáng đứng và bốn khung đi ngang gốc trong clip. Chỉ chèn bốn khung dịch pixel ống quần/giày. Motion 28/28 có kiểm texture gốc và pixel thân. Typecheck, 305 test, 9 test art, build và check:docs qua. Có dải khung đối chiếu và video lượt sửa. Nhánh chờ duyệt hình ảnh.
- PO góp ý bàn chân. Tách giày khỏi phần dịch ống quần trong bốn khung chèn. Chân trụ giữ đế nguyên pixel/cao độ, chân nhấc xoay ở cổ chân. Motion 29/29, Chương 1 50/50, 305 test và 9 test art. Đã xuất Web, đối chiếu dải khung và ghi clip hai cỡ. Dừng ở duyệt hình ảnh trên nhánh.
- PO đánh dấu Chèn 2/3 giật bàn chân trước. Hai khung giữ giày trước từ dáng gốc liền trước và chuyển chân sau theo dáng kế. Chèn 1/4 giống bản trước từng pixel. Motion 30/30, Chương 1 50/50, 305 test và 9 test art. Xuất Web, có ảnh trước/sau và clip. Chờ PO duyệt hình ảnh.

## 19/11/2026 · Nghiệm thu staging Web/PWA · codex/godot-pwa-staging-qa
- Tiếp LT-14 bước 4. Thêm script đóng gói Phaser và Godot từ cùng commit để phục vụ cùng origin, kèm checksum. Xuất `3fb5ea0` và `e26571b` bằng Godot trên Mac.
- HTTPS staging dùng GoTrue và PostgreSQL thử. Chrome giữ một danh tính và ô lúa/2.498 vàng sau làm mới phiên, mất mạng, cập nhật PWA và quay Phaser. Hai ngón mô phỏng đạt. WebKit giữ phiên khi tải lại bản mới. Typecheck, 305 test, build, check:docs qua.
- Đang phục vụ `e26571b` trên tunnel thử. Chưa phát hành URL chính. Còn nghiệm thu Android thật và PO chốt offline. Xem [phiếu staging](qa/GODOT-PWA-STAGING-2026-11-19.md).
- iPhone 14 Pro Max cài icon qua Safari, gieo thử, đóng hẳn rồi mở lại vẫn giữ ô lúa và 2.498 vàng. Safari tải lại vẫn ở thư mở đầu. Hai nơi mở có phiên khách riêng. Chờ thử màn ngang, hai ngón, âm thanh và offline thật; cần chốt luồng iPhone cho nhóm thử. check:docs qua.
- `codex/godot-ios-install-guide` thêm hướng dẫn iOS mới ngay trên staging. WebKit ba cỡ xác nhận đợi lựa chọn trước khi tải hoặc đăng nhập. Phiên cũ, icon và Chrome vào thẳng. Icon iPhone đã cài còn 2.498 vàng. 305 test, typecheck, build, check:docs qua. Còn nghiệm thu Android và các mục iPhone LT-14.

## 19/11/2026 · Cache Web/PWA lần mở đầu · codex/godot-pwa-first-load-cache
- Tiếp LT-14. Tái hiện lần đọc nông trại đầu có HTML trong cache nhưng thiếu WASM/PCK. Bản xuất đợi worker nhận trang trước khi tải gói, có giới hạn chờ và nạp online dự phòng.
- Chrome/WebKit đóng và mở lại ngay khi ngắt mạng sau lần đầu, có game từ cache. Chrome thử gieo đã ghi trên server nhưng rơi phản hồi. Đọc lại giữ 2.498 vàng và đúng ô lúa, không gửi lại gieo.
- Typecheck, 305 test, build, xuất Web và check:docs qua. Đang thử trên staging. Còn nghiệm thu trực tiếp offline, ngang, hai ngón, âm thanh trên iPhone và Android thật.

## 19/11/2026 · Nhịp đi bốn hướng theo sheet PO · codex/godot-walk-reference
- Đọc hàng Walk. Mỗi hướng có hai nhịp qua dưới hông xen hai nhịp đặt chân, thêm vươn và dồn lực. Bốn khung nguồn vẫn dùng trực tiếp. Khung mới giữ thân và cụm giày gốc, chỉnh vị trí chân theo góc. Dáng đi tính theo quãng đường, tốc độ điều khiển giữ nguyên.
- F6 đi bốn hướng. Motion 35/35, Chương 1 50/50, 305 test, 9 test art, typecheck, build, Web và check:docs qua. Mở cảnh farm và preview ở hai cỡ. Có dải khung và video.
- PO duyệt merge `001f209` vào `main`. Gộp bước đi cùng hoạt ảnh, safe-area và các sửa PWA kế thừa. Chưa đổi staging. Còn cổng nghiệm thu thiết bị LT-14.

## 19/11/2026 · Godot main trên staging · codex/godot-main-staging-qa
- Xuất `5687b0e` trên Mac và đưa lên cùng URL HTTPS thử. Chrome xác nhận PCK đổi từ `ca63b20`, giữ cùng phiên, lúa và 2.498 vàng. Mở offline, nối mạng rồi quay Phaser đều giữ dữ liệu. WebKit mở lại offline. Có ảnh 1280×720 và 844×390.
- iPhone 14 Pro Max đóng hẳn, mở icon và giữ ruộng lúa chín, 1.970 vàng và bước 5/8. Chạm đất trống đi được. Chưa đo mã gói trên iPhone. Chi tiết ở [phiếu staging](qa/GODOT-PWA-STAGING-2026-11-19.md).
- Typecheck, 305 test, build, xuất Web và check:docs qua. Còn kiểm Android thật và màn ngang, hai ngón, tiếng và mất mạng trên iPhone theo LT-14.
- `codex/godot-lt14-device-checks` thử tiếp `5687b0e`: WebKit đo tiếng nút 880 Hz, HUD dịch 55 px khi đổi phía vùng khuyết, mở standalone offline và Đọc lại giữ lúa/vàng. Chrome mô phỏng Android dùng hai điểm chạm, gửi một lần gieo. iPhone Mirroring trả `cgWindowNotFound`, Mac chưa thấy Android. Chờ thiết bị cho mục nghiệm thu thật.

## 19/11/2026 · Cập nhật PWA và mở lại offline · codex/godot-pwa-offline-update
- PO chọn tiếp tục mô phỏng. Tái hiện lỗi trên Chrome và WebKit khi bản cập nhật đã chờ, mất mạng rồi đóng/mở game. Worker kích hoạt với cache thiếu WASM/PCK.
- Script xuất Web chờ nạp đủ tài nguyên của bản cập nhật. Chrome/WebKit mở game offline từ gói mới, giữ cache cũ nếu WASM trả 503 và chỉ tải WASM một lần ở hồ sơ mới. Xuất Web Godot 4.7.2, typecheck, 305 test, build và check:docs qua.
- WebKit trên HTTPS staging cắt yêu cầu gieo trước khi gửi và cắt phản hồi sau khi server lưu. Đọc lại cho kết quả tương ứng 2.500 vàng/ô trống và 2.498 vàng/có lúa, mỗi lượt chỉ có một lần bấm gieo.
- Sửa trên nhánh riêng, bản staging chính vẫn là `5687b0e`. Còn thử nâng cấp ở HTTPS staging và nghiệm thu thiết bị LT-14. Xem [phiếu staging](qa/GODOT-PWA-STAGING-2026-11-19.md#cập-nhật-pwa-rồi-mở-lại-offline).

## 21/11/2026 · Rà soát tiến độ LT-14 · codex/progress-review-2026-11-21
- GitHub main ở `5687b0e`. Typecheck, 305 test, build và check:docs qua trên main. Bản dựng staging trên máy khớp `5687b0e`; hôm nay không phân giải được tên miền tunnel thử.
- Đối chiếu phiếu staging và nhánh `d325444`. Bản sửa cập nhật cache đã qua mô phỏng Chrome/WebKit và còn chờ kiểm nâng cấp trên HTTPS staging.
- Dừng ở LT-14 bước 4. Còn nghiệm thu Android và các mục iPhone trên máy thật, PO chốt phiên Safari/icon, offline và URL chính trước P1-12.

## 21/11/2026 · Nâng cấp PWA trên HTTPS staging · codex/godot-pwa-https-qa
- Dựng `5687b0e` và `d325444` cho cùng tunnel HTTPS mới với GoTrue/PostgreSQL thử. Bản staging hiện ở `d325444`.
- Chrome và WebKit mô phỏng tải đủ PCK/WASM trước khi worker mới kích hoạt. Ngắt mạng trước khi đóng, mở lại đúng SHA-256 của gói mới. Nối mạng và tải lại vẫn cùng khách, ô P5_7 có lúa và 2.498 vàng.
- Typecheck, 305 test, build, xuất Web, check:docs qua. Có ảnh hai cỡ và [phiếu staging](qa/GODOT-PWA-STAGING-2026-11-19.md#nâng-cấp-trên-https-staging--21112026). Chưa merge. Dừng ở nghiệm thu thiết bị thật LT-14.

## 21/11/2026 · Kiểm thiết bị thật cho PWA · codex/godot-pwa-real-device-qa
- Xác nhận staging HTTPS trả `d325444`. Safari trên iPhone 14 Pro Max mở được hướng dẫn cài. Đến mục thêm icon; Mirroring không hiện rõ màn hình xác nhận. Mac chưa nhận diện Android qua USB.
- PO thử trực tiếp `d325444` trên iPhone và Android: 5/5 mục đạt trên mỗi máy, gồm mở từ icon, màn ngang, hai ngón, âm thanh và mở lại khi mất mạng. Kiểm tra tài liệu qua. Chưa merge. Dừng ở quyết định phát hành LT-14. [Phiếu thiết bị](qa/GODOT-PWA-STAGING-2026-11-19.md#nghiệm-thu-trên-thiết-bị-thật--21112026).

## 21/11/2026 · Đề xuất phát hành Godot P1 · codex/godot-pwa-release-proposal
- Ghi QD-91 đến QD-93 chờ PO duyệt. Giữ phiên khách ở nơi đã chơi, xem bản lưu khi offline và chuyển tạm URL P1 sang Godot cùng origin.
- Bổ sung điều kiện nghiệm thu định tuyến, quay lui và giữ lối Phaser xử lý hàng chờ. Kiểm tra tài liệu qua.
- Dừng ở duyệt phương án. Chưa đổi code, URL, DB hay phát hành. [Đề xuất](GODOT-ONLINE.md#đề-xuất-chốt-phát-hành-p1).

## 21/11/2026 · Triển khai và diễn tập URL Godot P1 · codex/godot-pwa-release-staging
- PO duyệt QD-91 đến QD-93. Có hướng dẫn giữ phiên Safari/icon, chế độ chỉ xem khi mất mạng và chuyển hướng P1 mặc định tắt. Build staging `e12e2d8`.
- Chrome/WebKit qua định tuyến, giữ phiên và nông trại, mở lại offline và quay lui. Chrome qua đồng bộ hàng chờ Phaser. Typecheck, 317 test, build, xuất Godot và check:docs qua.
- Staging đã tắt redirect sau thử. Dừng ở chờ PO chuyển URL chính. Chưa merge. [Phiếu QA](qa/GODOT-PWA-STAGING-2026-11-19.md#chuyển-url-p1-và-quay-lui-trên-staging--21112026).

## 21/11/2026 · Vercel Preview và diễn tập quay lui · codex/godot-pwa-vercel-qa
- PO duyệt dự án Preview riêng và trang giữ chỗ Production bắt buộc, không gán tên miền. Đưa đúng `524ef73` lên hai bản Preview bật/tắt, dùng API staging thử.
- Vercel trả đúng 307 và ngoại lệ. Chrome/WebKit giữ cùng phiên, ô P5_7 và 2.498 vàng qua Phaser → Godot → Phaser. Kiểm tra tài liệu qua.
- Để Preview ở bản tắt, có xác thực. URL chính và main giữ nguyên. Dừng ở chờ PO cho chuyển URL chính. [Phiếu Preview](qa/GODOT-PWA-STAGING-2026-11-19.md#vercel-preview-giữ-phiên-và-quay-lui--21112026).

## 21/11/2026 · Chuẩn bị duyệt chuyển URL chính · codex/godot-pwa-cutover-preflight
- Cấu hình VAC dùng đúng project ref đã ghi và khóa publishable. Host Supabase trả NXDOMAIN ở Google/Cloudflare DNS, Auth và function chưa kiểm được qua HTTP.
- Nhóm Vercel đang kết nối chỉ có dự án VAC cho Preview. Ghi tiêu chí xác minh URL, gói bật/tắt và phương án quay lui giữ đường icon từ kết quả Preview. Kiểm tra tài liệu qua.
- Chờ PO xác nhận URL chính và Supabase đang hoạt động. Chưa đổi URL, ghi API/DB hoặc merge. [Phiếu duyệt](qa/GODOT-PWA-STAGING-2026-11-19.md#phiếu-duyệt-chuyển-url-chính--21112026).

## 21/11/2026 · Hai bản Production chờ duyệt · codex/godot-pwa-cutover-preflight
- PO chọn đích Vercel riêng và khôi phục Supabase VAC (QD-94). Vercel xác nhận tên miền đích. Supabase qua DNS, Auth, kiểm function và CORS bằng yêu cầu chỉ đọc.
- Dựng gói chung từ `524ef73`; bản A tắt chuyển hướng, B bật. Middleware, checksum, 317 test, typecheck, build và check:docs qua.
- Chờ PO duyệt hai bản. Chưa tải gói Production, đổi URL, ghi DB hay merge. [Phiếu duyệt](qa/GODOT-PWA-STAGING-2026-11-19.md#hai-bản-chờ-duyệt-trên-đích-chính--21112026).

## 21/11/2026 · Chuyển P1 chính thức sang Godot · codex/godot-pwa-cutover-preflight
- PO duyệt A/B (QD-95). Đã đưa A lên trước, Phaser và Godot đọc cùng tài khoản QA, P5_7 có lúa, 2.498 vàng, kho và nhánh Chương 1.
- Đã chuyển B. Kiểm 307, cùng phiên/tiến trình, Phaser dự phòng và đường trực tiếp Godot. A là mốc quay lui. Kiểm tra tài liệu qua. [Phiếu Production](qa/GODOT-PWA-STAGING-2026-11-19.md#chuyển-url-chính-sang-godot--21112026).
- Đã triển khai Production từ `524ef73`. Chưa merge `main`, chưa áp migration, chưa mời nhóm P1-12. Dừng ở chuẩn bị P1-12.

## 21/11/2026 · Nghiệm thu bản B trên điện thoại · codex/godot-pwa-cutover-preflight
- HTTPS Production trả 307 sang Godot và build-info đúng B `524ef73`. Typecheck, 317 test, build và check:docs qua.
- Gửi PO các bước kiểm từ icon, giữ phiên và nông trại, đóng/mở offline theo QD-91/QD-92 trên iPhone và Android thật. [Phiếu thiết bị Production](qa/GODOT-PWA-STAGING-2026-11-19.md#nghiệm-thu-bản-b-trên-điện-thoại).
- Dừng ở chờ kết quả hai máy. B đang phục vụ Production, chưa có bản phát hành mới và chưa merge `main`.

## 22/11/2026 · Bản B đạt nghiệm thu trên iPhone và Android · codex/godot-pwa-cutover-preflight
- PO thử B `524ef73` trên URL chính. Mỗi máy đạt 3/3: mở từ icon, đóng/mở vẫn giữ phiên và tiến trình, tắt Wi-Fi và dữ liệu di động vẫn mở xem được bản lưu. [Phiếu thiết bị Production](qa/GODOT-PWA-STAGING-2026-11-19.md#nghiệm-thu-bản-b-trên-điện-thoại).
- Cập nhật LT-14, bàn giao và tóm tắt nghiệm thu. Kiểm tra tài liệu qua. Chưa merge `main`, chưa mở P1-12.

## 22/11/2026 · Chuẩn bị P1-12 trên bản B · codex/godot-pwa-cutover-preflight
- Xác nhận gói B `524ef73` ở URL chính đang tắt nhật ký. Đã đóng gói cục bộ ứng viên bật nhật ký, chưa tải lên Vercel.
- Chrome/PostgreSQL thử ghi hai phiên cùng mã, thao tác và mốc hướng dẫn. Xuất báo cáo 1/1 nhật ký, ghép được phản hồi mẫu. Check tài liệu qua.
- Dừng ở chờ PO duyệt bật nhật ký và kênh thu phản hồi. Còn QA trên bản ứng viên với API chính thức trước khi mời. Chưa gửi lời mời, chưa merge. [Phiếu duyệt](GODOT-ONLINE.md#phiếu-duyệt-chơi-thử-p1-12).

## 22/11/2026 · Bật nhật ký P1-12 và kiểm ghi chính thức · codex/godot-pwa-cutover-preflight
- PO duyệt QD-96. Đã gán B bật nhật ký lên URL chính. Chrome giữ phiên và tiến trình khi cập nhật; Supabase chính thức nhận hai lần mở cùng mã QA, thao tác và mốc hướng dẫn.
- Kiểm quyền khách đọc nhật ký trả 403 như dự kiến. Kiểm lại SQL Editor và danh sách dự án trên Dashboard vẫn thiếu quyền vào VAC. Đã xác nhận URL chính còn phục vụ đúng gói bật nhật ký. Câu truy vấn chỉ đọc đúng mã QA đã sẵn sàng. Dừng ở xuất nhật ký và chạy báo cáo. [Phiếu Production](GODOT-ONLINE.md#kiểm-trên-production).
- Chưa mời nhóm thử, chưa áp migration và chưa merge `main`.

## 22/11/2026 · Chuẩn bị ghép mã, phản hồi và báo cáo P1-12 · codex/godot-pwa-cutover-preflight
- Làm phần độc lập trong lúc PO xử lý quyền Supabase. Có mẫu bảng theo dõi, lọc nhật ký theo mã và mẫu báo cáo riêng. [Mẫu và truy vấn](GODOT-ONLINE.md#xuất-theo-mã-và-chốt-báo-cáo).
- PostgreSQL tạm loại mã ngoài nhóm, xử lý mã lặp/trùng/thiếu. Báo cáo đọc 3/3 nhật ký giả và cho D1 1/2 theo giờ Việt Nam. Kiểm tài liệu qua.
- Chờ PO vào đúng dự án để xuất QA thật, sau đó báo PO trước khi mời. Chưa mời, chưa merge.

## 30/11/2026 · Gói nghiệm thu map P2 · codex/p2-square-farm-bundle-20261130 · nền ff87596
- QD-41: PO nghiệm thu ăn Cơm Trắng và yêu cầu gom lượt. Bảng Việc nối trồng, tưới, bùn, điền trang, HTX, Nồi Đất, NPC và Gia Phả vào cùng phiên thử.
- Godot đạt 137/137 ở mỗi cỡ 1280×720 và 844×390, hồi quy bảy luồng qua. Typecheck, 510 test, build và check:docs qua. [Phiếu nghiệm thu](qa/P2-GOI-MAP-2026-11-30.md) ghi phạm vi còn chờ chốt. Giữ P1 và luật. PO nghiệm thu gói ở `9e99de1` và duyệt đưa vào main theo QD-42. [PR #12](https://github.com/ducpham2806/VAC_Online/pull/12). [Mục trước nguyên văn](archive/WORKLOG-2026-11-30-P2-BUNDLE-PREVIOUS.md).
