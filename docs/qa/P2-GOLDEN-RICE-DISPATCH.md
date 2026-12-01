# QA P2 · Lúa Hoàng Kim qua bảng Việc

**Thẻ:** LT-02, P2 Đợt 1. **Căn cứ:** [GP-12](../01_GAMEPLAY.md#gp-12--ao-bùn-phù-sa-và-hoàng-kim), [KT-12](../03_KINH_TE.md#kt-12--bùn-phù-sa-và-hoàng-kim). Chỉ thêm kiểm thử với dữ liệu giả; không đổi điều kiện, sản lượng, UI, asset, module cũ hay DB.

- Bằng chứng: `prototypes/p2-golden-rice-dispatch.test.ts`, qua `createFarmSession.dispatch` với `/work` và `/work/run`. Đây là kiểm dispatcher cục bộ, không phải bằng chứng hình ảnh, WebGL2 hay thiết bị thật.
- Điểm chờ PO, không sửa ở lượt này: GP-12 nói bón cây đã tưới, còn dispatcher/engine hiện không chặn ô khô. Ca này bón ô đã tưới, không biến sai lệch thành tiêu chí. Đối chiếu `qa/farm-jobs.ts` và `src/domain/farm.ts`.

## Kết quả

- Dùng đúng một bùn cho ô đã tưới; chỉ ô đó chín ngay. Kho nhận 6 lúa Hoàng Kim một lần, không cộng vàng, không trừ thể lực; gửi lại lệnh trước và sau mở lại không đổi bản lưu.
- Ô đối chứng chưa thu được trước hạn 1 ms; đúng mốc thì nhận 2 lúa thường, tổng kho 8. Giá bán và xác suất Hoàng Kim không được kiểm; fixture cố định nhánh thành công.
- `npm test -- --no-cache prototypes/p2-golden-rice-dispatch.test.ts`: 1/1. QC đổi hệ số ×3 thành ×2 ở bản sao riêng: test thất bại như dự kiến vì trả 4 thay vì 6. Reviewer chạy độc lập trên bản cuối và đạt.
- Toàn repo: 560/560; typecheck, build và check:docs đạt. Build vẫn có cảnh báo kích thước bundle; không đo hiệu năng ở lượt này.

## Bàn giao O-W-R

Director chọn thẻ và giới hạn tác động. Design đối chiếu GP-12/KT-12; Art/UI đối chiếu nhãn và dấu nhận hiện có, không sinh asset; Dev thêm hồi quy; QC kiểm ca đối chứng; Reviewer kiểm độc lập trước kết luận.

Graphify 0.9.105 dựng AST cục bộ từ `git archive HEAD src/domain src/engine prototypes` tại nền `5efcf8d`, rồi `graphify update .` và `graphify query 'Hoang Kim applyMud harvest farm-jobs dispatcher rice maturity'`: 1.139 nút, 3.576 cạnh; tìm thấy `applyMud` và `harvest`. Đồ thị không bao phủ GDScript. Game Studio: `game-production-scrum` (chọn thẻ và tiêu chí), `game-qa-playtest` (đối chứng và giới hạn bằng chứng), `code-reviewer` (duyệt độc lập).

Art/UI: bảng Việc hiển thị phản hồi Hoàng Kim và tóm tắt Kho, không phát VFX riêng ở ô qua đường này. Asset/dấu ở mẫu riêng không chứng minh tích hợp. Nếu sau này sửa hiển thị, kiểm phản hồi chỉ phát ở ô được chấp nhận, không phát lại khi vào lại, và chế độ giảm chuyển động theo AR-60.

Chưa merge, chưa deploy; không thay thế kiểm hình ảnh ở 1280×720 và 844×390 hoặc trên điện thoại. Nhánh 3D Phiên VAC nằm ngoài phạm vi.
