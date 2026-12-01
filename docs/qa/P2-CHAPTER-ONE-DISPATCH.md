# LT-02 · Hồi quy Gia Phả Chương 1 qua bảng Việc · 01/12/2026

**Phạm vi:** TG-30, chỉ Chương 1 của prototype P2. Phương án tình nghĩa (`EMP`) và thực dụng (`PRAG`) được kiểm riêng. Kiểm qua `createFarmSession`: `GET /work` trả bảng đang có, `POST /work/run` nhận mã việc đang hiện. Không thay nội dung truyện, điều kiện, phần thưởng hoặc nguồn dữ liệu.

- Chọn một hướng không tự trả thưởng. Mã của hướng vừa chọn và hướng còn lại không thực thi lại khi đã chọn, kể cả sau dựng lại phiên từ bản lưu tổng hợp.
- Đòi thưởng khi thiếu mục tiêu phải bị từ chối; đủ mục tiêu trả đúng vàng, ngọc, XP, Phong Thủy và Nghĩa Xóm theo nguồn hiện có. Mã nhận cũ sau thành công không trả lần hai. Kiểm trạng thái qua bảng và bản lưu, không chỉ dựa vào thông báo.
- **Cách chạy:** `npm test -- --no-cache prototypes/p2-chapter-one-dispatch.test.ts`.
- **Khác kiểm cũ:** kiểm hàng rào của dispatcher/bảng Việc và khôi phục phiên, không thay kiểm toàn bộ luồng từ gieo đến sửa Nhà đã có ở engine. Fixture đủ mục tiêu chỉ là đối chứng tổng hợp.
- **Giới hạn:** không kiểm click, hiển thị, HTTP socket, DB, lưu online hay thiết bị. Phiên VAC giữ 3D và WebGL2 riêng.

**O-W-R:** dùng `game-designer` đối chiếu TG-30 và mục tiêu, `game-qa-playtest` kiểm entry point và đối chứng, `code-reviewer` rà độc lập. Graphify 0.9.105 dựng AST cùng ref: 1103 nút/3494 cạnh; `query 'chapterGoals choosePath claimChapter workGroups dispatch'` truy ra các điểm thực thi.

**Bằng chứng:** Dev 2/2 và QC chạy độc lập luồng thực qua dispatcher, gồm tưới, gặt và sửa Nhà, không sửa checkout. Bản sao bỏ điều kiện thiếu mục tiêu sau chọn hướng trả thưởng sớm; test phát hiện ở cả EMP và PRAG (2/2 thất bại đúng dự kiến). Toàn bộ 556/556, typecheck, build và kiểm tài liệu đạt; cảnh báo kích thước gói khi build còn nguyên. Không thấy lệch hợp đồng TG-30/KT-19 trong ca này.
Reviewer chạy lại độc lập 2/2; xác nhận ca mới chỉ khóa đề nghị Chương 1, không khóa việc mở Chương 2 sau này.

**Điểm chờ về câu chữ (không đổi luật):** `src/data/quests.ts` vẫn dùng “Đòi Bá Kiến đặt cọc lúa sạch (+350 🪙)”, còn TG-40 mô tả lời hẹn bán lúa Hoàng Kim sau mười mùa và chỉ nhận thưởng khi hoàn thành chương. Giá trị +350 đúng KT-19; kiểm thử trên xác nhận thời điểm phát. Nhãn chung được dùng ở bảng Việc P2 và `src/ui/modals/CoopQuestsModal.tsx`, nên không đổi chung khi chưa kiểm cả phạm vi. Đề xuất nhãn P2 “Hẹn bán lúa Hoàng Kim sau mười mùa”, tiền thưởng ghi riêng “Nhận thêm 350 vàng khi hoàn thành Chương 1”. Chờ kiểm bố cục 1280×720 và 844×390 trước khi đổi giao diện.
