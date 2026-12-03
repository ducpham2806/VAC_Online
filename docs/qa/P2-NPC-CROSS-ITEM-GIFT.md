# LT-02 P2 · Hạn tặng quà theo NPC, không theo món

MoonCat 05:05 ICT ngày 02/12/2026; main `4fe51b8`; nền `8db5ba8`. GP-50 và KT-19. Không đổi core, kinh tế, art/UI, P1 hay DB. Không chạm ca Bếp của Phiên VAC hoặc sai lệch GP-12 đang chờ PO.

- Qua Bảng Việc, Bác Bảy nhận Trứng Gà (quà thường), trừ một món và tăng 30 điểm. Lúa vẫn còn trong Kho, nhưng tặng món thứ hai trong cùng ngày cho cùng người phải bị từ chối. Mở lại bản lưu JSON không xóa lượt tặng, không trừ Lúa, không tăng điểm hay ghi sở thích khi từ chối.
- Vượt đúng 00:00 giờ Việt Nam mà chưa sang ngày UTC: cùng mã tặng Lúa nhận một lần, trừ đúng một Lúa, cộng 80 điểm và lưu sở thích. Không khóa việc nút tặng có còn hiển thị khi đã dùng lượt; kiểm quyết định nhận/từ chối và dữ liệu.
- [Phiếu trước](P2-SHARED-GIFT-WORK-BOARD.md) đã ghi có thể vẫn hiện dòng tặng theo tồn kho; bộ xử lý vẫn giữ giới hạn. Không đổi hiển thị ở lượt này.
- Design đối chiếu GP-50/KT-19, Art/UI kiểm nhãn và dữ liệu, không tạo asset hay dùng Sprite Forge/Pixelfx. Đây là kiểm dispatcher và JSON bằng dữ liệu giả, không chứng minh hiệu ứng tim, thao tác thật, WebGL2 hay điện thoại.
- Game Studio: game-production-scrum chọn phạm vi, evidence-collector tách dữ liệu khỏi hình, code-reviewer rà độc lập. Graphify 0.9.105 `update .` và `query 'P2 NPC gift Work vnDay midnight daily counters dispatch reopen'`, 3.073 nút/8.448 cạnh, AST cục bộ. Chạy `npx vitest run prototypes/p2-npc-cross-item-gift-dispatch.test.ts`.
- QC bắt ba lỗi giả lập: đổi món để vượt hạn, ghi sở thích dù từ chối, và dùng ngày UTC. Reviewer độc lập đạt 8/8 ca liên quan. Toàn bộ 544/544 trên 126 file; typecheck, build và check:docs đạt. Chưa merge.
