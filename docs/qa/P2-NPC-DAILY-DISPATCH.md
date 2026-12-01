# Hồi quy ngày NPC qua Bảng Việc P2

**LT-02 · GP-50 · KT-19.** Ca dùng hồ sơ giả và dispatcher `createFarmSession`: đọc Bảng Việc qua `GET /work` và gửi `POST /work/run`. Không đổi luật hoặc giao diện.

- Chạy: `./node_modules/.bin/vitest run --no-cache prototypes/p2-npc-daily-dispatch.test.ts`.
- Bác Bảy nhận +20 điểm chào một lần trong ngày Việt Nam; chào lại vẫn có lời thoại nhưng không thưởng thêm. Lượt tặng lúa trong cùng ngày độc lập với lượt chào, trừ một lúa và cộng +80 điểm. Thử tặng lại khi còn lúa phải bị từ chối, không đổi điểm hay tồn kho. Kiểm cả hai thứ tự chào và tặng, rồi mở lại phiên từ bản lưu giả. Một ca chuyển đồng hồ hồ sơ qua đúng nửa đêm Việt Nam và xác nhận cả hai lượt lại dùng được.
- Ca này dùng dispatcher trong tiến trình, không phải bấm chuột hoặc chạm trên Godot, Web hay máy thật.

## Điểm vướng phản hồi trên Bảng Việc

[Danh sách việc NPC](../../prototypes/vac-p2-godot/Godot-Thu-Trung-Hai-O/qa/farm-jobs.ts) vẫn đề xuất **Tặng** nếu món còn trong Kho, kể cả khi NPC đó đã nhận quà trong ngày. [Luật NPC](../../src/domain/npc.ts) từ chối đúng và không trừ thêm đồ. Đây là điểm dễ gây nhầm ở danh sách việc, không phải lỗi tính điểm hoặc yêu cầu GP-50 bắt buộc giấu nút. Đề xuất lần sau hiện lý do “Đã tặng hôm nay” hoặc ẩn lựa chọn nếu thống nhất trải nghiệm; giữ chốt từ chối ở engine. Chưa sửa UI hay đóng mục.
