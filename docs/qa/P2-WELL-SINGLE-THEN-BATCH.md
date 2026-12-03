# LT-02 P2 · Tưới lẻ rồi tưới loạt sau mở lại

MoonCat 03:05 ICT ngày 02/12/2026; main đã đối chiếu `4fe51b8`; nền nhánh `43149b6`. GP-10/GP-14 và KT-11/KT-20. Kiểm hồi quy trên hồ sơ giả; không đổi core, kinh tế, art/UI, P1 hoặc DB. Không chạm phần Bếp của Phiên VAC.

- Bảng Việc tưới đúng một ô đang lớn khi Giếng đã sửa. Mở lại bản lưu JSON vẫn còn trạng thái tưới của ô đó. Lệnh tưới loạt chỉ tưới hai ô khô còn lại: hẹn chín rút ngắn theo KT-11, không tưới lại ô đã ướt, không tốn vàng, thể lực hoặc nguyên liệu.
- Ca cũ kiểm sửa Giếng rồi tưới loạt với ô ướt được chuẩn bị sẵn. Ca này tự tưới lẻ trước khi mở lại rồi mới dùng cùng Bảng Việc, không thay quy tắc của nút. Nhánh đối chứng chỉ còn một ô khô giữ việc tưới lẻ và từ chối mã tưới loạt đã cũ mà không đổi bản lưu. Số ô tối thiểu để hiện nút trong dispatcher hiện tại là hai; không suy diễn cho thao tác kéo trên giao diện.
- Design đối chiếu hợp đồng; Art/UI kiểm dữ liệu nhãn và nút; Dev thêm test, không thay asset, không dùng Sprite Forge/Pixelfx. Không có bằng chứng render, thao tác tay, thời tiết/mưa hoặc thiết bị thật.
- Chạy `npx vitest run prototypes/p2-well-single-then-batch-reopen.test.ts`. Ba playbook: game-production-scrum để chọn ca, evidence-collector để giữ phạm vi bằng chứng, code-reviewer rà độc lập. Graphify 0.9.105: `update .` và `query 'water all Work wet dry farm-jobs watering WELL waters P2 crop'` trên nguồn tracked (2.879 nút/8.036 cạnh); AST cục bộ, không bao quát SQL/GDScript.
- QC bắt ba lỗi giả lập: tưới lẻ lan ô, tưới lại ô đã ướt sau mở lại, và hiện tưới loạt khi chỉ còn một ô. Reviewer độc lập đạt 2/2 với ca liền kề. Toàn bộ 542/542 trên 124 file, typecheck, build và check:docs đạt. Chưa merge.
