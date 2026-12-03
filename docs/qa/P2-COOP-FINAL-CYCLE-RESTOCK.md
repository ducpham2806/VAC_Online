# LT-02 P2 · Lứa trứng cuối và thả Gà Ri lại

Bản cloud MoonCat 00:05 ICT ngày 02/12/2026. Main đối chiếu: `4fe51b8`; nền nhánh: `d27f700`. GP-13/14, KT-13/21. Không chạm phần Bếp/Kho của Phiên VAC.

## Ca kiểm
- Mẫu Chuồng có hai Gà Ri. Mỗi ô lần lượt được chọn làm đích trong hồ sơ độc lập. Thu đủ năm lứa qua tuyến Chuồng; ô nhắm hết lứa thì trống, ô kế bên đang chín không bị thu hộ. Kho chỉ tăng đúng phần thu; không tự bỏ vàng mua gà.
- Mở lại JSON, gửi lại lệnh thu lúc ô trống vẫn không đổi hồ sơ. Bảng Việc có nút thả cho đúng ô. Chỉ thao tác thả chủ động mới trừ đúng giá một Gà Ri theo KT-21; không cộng trứng, không đổi ô bên cạnh.
- Gửi lại lệnh thu ngay khi vừa thả bị từ chối vì gà mới chưa đến lứa. Không có bảo đảm phân biệt thế hệ khi gà mới đã đến lứa: tuyến này định danh ô, không định danh vòng nuôi.
- Chạy: `npx vitest run prototypes/p2-coop-final-cycle-restock-dispatch.test.ts`.

## O-W-R
- Director giới hạn hồi quy GP-13/14. Không đổi core, kinh tế, art/UI, module P1 cũ hoặc DB.
- Design đối chiếu lứa cuối, thả mới và ranh giới rule; Art/UI rà trạng thái panel và không suy ra hình ảnh; Dev viết test; QC chạy đối chứng cô lập. Reviewer sau khi gom kết quả.
- Game Studio: game-production-scrum chốt tiêu chí, evidence-collector tách trạng thái thử khỏi hình ảnh, code-reviewer rà bằng chứng. Graphify 0.9.105: `update .` và truy vấn Vườn/Công Việc trên nguồn tracked (2.649 nút / 7.458 cạnh); truy vấn bổ sung cho Chuồng. Không dùng semantic bên ngoài, không coi GDScript/SQL là đã được lập đủ chỉ mục.
- Kết quả: 2/2 ca đích, 538/538 toàn bộ. QC phát hiện cả lệnh cũ bị chuyển sang ô đang chín và lựa chọn luôn bị đổi thành ô chín đầu tiên. Reviewer xác nhận độc lập đúng bản test. Typecheck, build và check:docs đạt.
- Không đổi cảnh, asset hay luật cho ăn. Chưa render Web, chạy trên thiết bị thật hay merge.
