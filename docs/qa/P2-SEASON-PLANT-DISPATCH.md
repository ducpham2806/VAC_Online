# QA P2 · Gieo hạt khi giao mùa qua Bảng Việc

**Thẻ LT-02**, theo [GP-20](../01_GAMEPLAY.md#gp-20--bốn-mùa-qd-14). Bảo toàn quy tắc chỉ khóa gieo mới trái mùa; cây đã gieo vẫn lớn và thu được. Chỉ thêm kiểm thử bằng dữ liệu giả, không đổi luật, kinh tế, UI/asset, module cũ hay DB.

- Chạy `npm test -- --no-cache prototypes/p2-season-plant-dispatch.test.ts`. Gọi `createFarmSession.dispatch` trực tiếp qua `/work` và `/work/run`; kiểm đồng hồ Việt Nam và bản lưu, không phải HTTP socket, UI, WebGL2 hoặc thiết bị.
- GP-20 lấy lúa làm ví dụ Xuân/Thu, nhưng `CROP_01` trong `src/data/seasons.ts` và `data/catalog.csv` còn có Hạ. Không dùng lúa để chọn cây cấm gieo Hạ và không tự đổi danh mục hay giải thích ví dụ thành luật.
- Bảng Việc dựng lại danh sách và yêu cầu bấm Thực hiện; cảnh Giống Hết Mùa có lựa chọn cũ và hiệu ứng riêng, không dùng ảnh của cảnh đó để chứng minh Bảng Việc.

## Kết quả

- Mẫu Xuân → Hạ tại 00:00 ngày 12/01/2026 giờ Việt Nam. Gieo Ngô ở mili giây cuối mùa Xuân thành công, mua giống bằng 4 vàng, không trừ thể lực hoặc bớt ngô có sẵn trong Kho.
- Đúng lúc chuyển mùa, lệnh Ngô đã cấp cho ô trống khác biến mất; gửi lại bị từ chối mà bản lưu giữ nguyên. Rau Muống hợp mùa vẫn được cung cấp.
- Cây Ngô đã gieo giữ mốc chín; thu trước hạn 1 ms bị từ chối. Đúng mốc, thu thêm 2 Ngô và 2 XP, không đổi vàng/thể lực. Gửi lệnh thu lần nữa không tăng Kho.
- QC trên bản sao làm chậm riêng danh sách Bảng Việc 1 ms: test mới bắt lựa chọn Ngô còn sót; 8 test cũ vẫn đạt và engine vẫn từ chối. Test chính độc lập 1/1. Không đổi engine để tạo bản vá.
- Toàn repo 562/562; typecheck, build và check:docs đạt. Build còn cảnh báo kích thước bundle, không có số đo hiệu năng.

## O-W-R

Director chốt GP-20 và phạm vi. Design đối chiếu mùa và danh mục; Art/UI rà tuyến Bảng Việc, không tạo ảnh; Dev thêm test; QC làm đối chứng; Reviewer kiểm riêng. Game Studio: `game-production-scrum`, `game-qa-playtest`, `code-reviewer`.

Graphify 0.9.105 AST cục bộ từ `git archive HEAD src/domain src/engine prototypes` tại nền `882f527`, `graphify update .` rồi `graphify query 'sowableSeeds seasonAt dispatch workGroups plant harvest farm-session'`: 1.154 nút/3.609 cạnh, chỉ dẫn `workGroups`, `seasonAt`, `plant`, `harvest`, dispatcher. Không chứng minh nhánh Godot, màn hình hay thiết bị. Không đụng nhánh Phiên VAC.
