# QA P2 · Vét bùn qua Bảng Việc

**Thẻ LT-02 · P2 Đợt 1.** Phạm vi [GP-12](../01_GAMEPLAY.md#gp-12--ao-bùn-phù-sa-và-hoàng-kim) và [KT-12](../03_KINH_TE.md#kt-12--bùn-phù-sa-và-hoàng-kim). Dữ liệu giả, không đổi luật, kinh tế, UI/asset, module cũ hoặc DB.

- Cách kiểm: `npm test -- --no-cache prototypes/p2-dredge-dispatch.test.ts`. `createFarmSession.dispatch` đọc `/work`, gửi `/work/run` và xác minh qua `/pond`, `/inventory`; không qua mạng hay Godot.
- Điểm chờ PO: `src/domain/farm.ts` chỉ kiểm thể lực, không yêu cầu ao có bùn. GP-12/KT-12 chưa nêu ngưỡng tối thiểu. Từ chối sau lần thành công trong ca này là do đã cạn thể lực, **không phải** chống gửi lặp hoặc cấm vét ao trống. GP-12/72 có mô tả cơ hội Kỷ Vật; dispatcher P2 hiện không cấp Kỷ Vật khi vét. Không biến các điểm này thành luật mới.
- Bảng Việc và cảnh Ao riêng không dùng chung bằng chứng hình ảnh. Không đổi UI, không chạy Sprite Forge/Pixelfx; không nghiệm thu WebGL2 hay thiết bị thật. Không sửa Bếp/Kho hay phần 3D của Phiên VAC.

## Kết quả

- Ao giả bắt đầu đầy (10). 2 thể lực bị từ chối, bản lưu không đổi. Có đủ 3 thể lực thì ao về 0, kho từ 2 lên 5 bùn, nhận +20 XP và lên cấp 5 với 10 XP dư. Không đổi vàng, cá hoặc ô nuôi. Không kiểm cách bắt cá đưa ao lên trần.
- QC và Reviewer chạy test chính riêng: 1/1. Bản sao QC đổi thưởng +3 thành +2 thất bại (kho có 4 thay vì 5), không đổi cây làm việc.
- QC dùng fixture riêng xác minh ao trống với đủ 3 thể lực hiện vẫn vét được. Test chính không khóa hành vi đó. Từ chối lúc hết thể lực vẫn giữ nguyên bản lưu sau khi mở lại.
- Toàn repo 561/561; typecheck, build và check:docs đều đạt. Build còn cảnh báo kích thước bundle; không đo hiệu năng.

## O-W-R

Director chọn ca kiểm biên đã có trong KT-12. Design đối chiếu đặc tả, Art/UI phân biệt hai tuyến, Dev làm hồi quy, QC chạy riêng và Reviewer phản biện trước bàn giao. Game Studio: `game-production-scrum` cho thẻ/tác động, `game-qa-playtest` cho phương pháp kiểm chứng, `code-reviewer` cho review độc lập.

Graphify 0.9.105: `git archive HEAD src/domain src/engine prototypes` tại nền `bfdf5c5`, `graphify update .` AST cục bộ rồi `graphify query 'dredgePond DREDGE_MUD_GAIN MAX_POND_MUD farm-jobs work dispatch'`. Đồ thị 1.146 nút/3.594 cạnh nối `dredgePond` với dispatcher, không bao phủ GDScript. Chưa merge/deploy.
