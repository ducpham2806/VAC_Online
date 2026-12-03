# LT-02 · Ranh giới Gia Phả trong gói P2 hiện tại

- LT-02 đặt mục tiêu Chương 1–2 cho pha P2. Gói chơi thử hiện tại vẫn lấy danh sách chương từ bản thử P1 (`SLICE_CHAPTERS`, chỉ Chương 1); có dữ liệu mục tiêu Chương 2 không có nghĩa là người chơi đã nhận được chương đó.
- Kiểm Bảng Việc bằng dữ liệu giả: đủ điều kiện và nhận được Chương 1, hồ sơ ở cấp mở Chương 2 và hai mục tiêu Vét Bùn/Bón Bùn đã đạt. Bảng vẫn không hiện Chương 2. Gửi mã yêu cầu Chương 2 trước/sau khi mở lại JSON bị từ chối và không đổi hồ sơ, gồm vàng, ngọc, XP và danh sách chương đã nhận.
- Ca cũ xác minh mục tiêu Vét/Bón và kiểm engine riêng. Ca này kiểm thêm danh sách việc và lệnh qua dispatcher P2. Không dùng test để chốt khóa Chương 2 vĩnh viễn, không triển khai nội dung hoặc sửa nhãn Gia Phả.
- O-W-R: Design đối chiếu LT-02, GP-63/TG-40 và dữ liệu chương; Art/UI rà Bảng Việc; Dev thêm test, QC chạy đối chứng, Reviewer kiểm độc lập. Game Studio: `game-production-scrum`, `evidence-collector`, `code-reviewer`. Graphify 0.9.105 AST nền `5a204f5`, 1.223 nút / 3.732 cạnh.
- Chạy `npm test -- --no-cache prototypes/p2-genealogy-preview-gate.test.ts`. Chỉ dispatcher và JSON giả; không kiểm trình duyệt/thiết bị hoặc nghiệm thu Chương 2. Không đổi gameplay, kinh tế, art/UI, module cũ hoặc DB.
- TG-30 kể mẻ Hoàng Kim đầu tiên nhưng chỉ nguồn dữ liệu nhiệm vụ quyết định tiêu chí đo được: Q_CH2 hiện chỉ đếm Vét/Bón, không bắt kết quả Hoàng Kim. Cảnh mẫu Sổ Gia Phả II và thông báo web cũ không phải bằng chứng Chương 2 đã mở trong gói P2.
- QC bắt đối chứng cố ý hiện Chương 2 trên bảng, dù engine vẫn chặn; bốn ca cũ vẫn qua đối chứng. Reviewer độc lập kiểm ca mới và phạm vi. Tổng: 529/529 test, typecheck, build ứng dụng và check:docs đạt. Bản vá chỉ cục bộ, chưa merge.
