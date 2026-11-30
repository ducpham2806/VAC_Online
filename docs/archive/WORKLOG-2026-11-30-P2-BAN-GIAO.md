# Nhật ký bản thử P2 · bàn giao 30/11/2026

Các mục ghi tại thời điểm thử cục bộ, trước lần hợp nhất. Đường dẫn lưu trữ được sửa tương đối theo vị trí của tệp này.

## 29/11/2026 · lượt 18:02 ICT · Hẹn đơn HTX theo từng ô · 0677cb5b
- LT-02/LT-05/LT-14 · GP-40/QD-87: hai đồng hồ độc lập qua nạp và mốc 1 ms; đủ giờ chỉ hiện có thể làm mới.
- 3/3 dispatcher, Godot 46/46; ba đối chứng đỏ, bản thử rời không đổi đơn/P1. [Lưu mục cũ](WORKLOG-2026-1129-1656-QUA-HANG-XOM.md).

## 29/11/2026 · lượt 20:12 ICT · Thu trứng đúng ô · 0677cb5b
- LT-02/LT-05/LT-14 · GP-13/QD-87: hiệu ứng +1 chỉ theo biên nhận thu Gà Ri, giữ ô bên cạnh và không phát lại.
- 3/3 dispatcher, Godot 48/48; ba đối chứng đỏ. Cảnh thử rời, không đổi lịch lứa/P1. [Lưu mục cũ](WORKLOG-2026-1129-1802-HEN-DON-HTX.md).

## 29/11/2026 · vòng 18:00 ICT · Chuyện hai tim từ 130 điểm · 0677cb5b
- LT-02/LT-05/LT-14 · GP-50/QD-84: giữ nguyên thời điểm mở cảnh; đối chiếu hai thứ tự quà và lời chào từ 130 điểm cho cả hai NPC.
- 5/5 dispatcher, Godot 77/77; ba đối chứng đỏ. Bản thử rời, không đổi lời thoại, luật, P1 hay bản đang chạy. [Lưu mục cũ](WORKLOG-2026-1129-1623-HOI-BEP-THEO-GIO.md).

## 29/11/2026 · vòng 19:00 ICT · Cơm Trắng hồi đúng phần thiếu · 0677cb5b
- LT-02/LT-05/LT-14 · GP-22/GP-30/QD-87: hiện đúng +1 hoặc +5 từ biên nhận, không nhầm hồi tự nhiên với ăn cơm.
- 4/4 dispatcher, Godot 50/50; ba đối chứng đỏ, bản thử rời. [Lưu mục cũ](WORKLOG-2026-1129-1723-DAU-PHIEU-HTX.md).

## 29/11/2026 · vòng 20:00 ICT · Giống hết mùa, chọn lại rõ ràng · 0677cb5b
- LT-02/LT-05/LT-14 · GP-20/GP-61: giữ Ngô/Hành đã chọn qua ranh mùa, từ chối không trừ vàng. Chỉ Lúa được chọn mới trên cùng ô mới có hiệu lực.
- 3/3 dispatcher, Godot 50/50; ba đối chứng đỏ, bản thử rời. [Lưu mục cũ](WORKLOG-2026-1129-1800-CHUYEN-HAI-TIM.md).

## 29/11/2026 · vòng 21:00 ICT · Biên nhận bán nhanh đúng ô · 0677cb5b
- LT-02/LT-05/LT-14 · KT-14: cảnh thử hiển thị đúng dòng và số vàng từ SELL, từ chối/nạp lại không phát hiệu ứng.
- 3/3 dispatcher, Godot 14/14; ba đối chứng đỏ. Chưa tích hợp. [Lưu mục cũ](WORKLOG-2026-1129-1900-COM-TRANG-DUNG-MUC.md).

## 29/11/2026 · vòng 22:00 ICT · Giọt tưới đúng biên nhận · 0677cb5b
- LT-02/LT-05/LT-14 · GP-02/GP-14: mẫu P2 đọc kết quả từng ô khi tưới A rồi B trước/sau sửa giếng, không phát lại khi mở.
- QA Lead và Asset Pipeline: giữ atlas/Lúa nguyên byte, chuyển động 10 khung hoặc tĩnh; Godot headless 13/13, ba đối chứng đỏ; Graphify CLI thiếu, tra theo nguồn đã ghim.
- Dừng ở bản thử cục bộ; không đổi P1, luật, máy chủ; chưa xác nhận thiết bị. Mục cũ [lưu nguyên văn](WORKLOG-2026-1129-2200-PREVIOUS.md).

## 29/11/2026 · vòng 23:00 ICT · Hai mốc chờ đơn HTX · 0677cb5b
- LT-02/LT-05/LT-14 · GP-40/KT-14: cảnh thử HTX đọc trạng thái từ dispatcher, qua hai kỳ hạn và ranh mùa; mở lại giữ từng mốc, không tự cấp đơn.
- Game Studio QA Lead và Godot headless: 16/16 mỗi bố cục; đối chứng 14/16 và 15/16. Không đổi Asset/Animation/VFX; Graphify CLI thiếu, tra nguồn đã ghim.
- Bản thử và dữ liệu giả cục bộ, không đổi P1, luật, DB hay phát hành. [Lưu mục cũ](WORKLOG-2026-1129-2300-PREVIOUS.md).

## 30/11/2026 · lượt 07:40 ICT · Xô bùn cuối cho hai ô lúa · 0677cb5b
- LT-02/LT-05/LT-14, GP-12/KT-12: hai ô lúa đã tưới, một xô còn lại. Bón lần lượt, thử đảo thứ tự; ô đầu báo Hoàng Kim đúng một lần, ô sau hết bùn, không rút mẫu. Mở lại không tạo lại hiệu ứng.
- Qua Godot 23/23 mỗi bố cục, hai fixture exact/carry cùng byte và hai đối chứng đỏ. Không thay P1, số kinh tế hay hình/hoạt ảnh/VFX. [Mục cũ nguyên văn](WORKLOG-2026-11-30-0740-PREVIOUS.md).

## 30/11/2026 · lượt làm ngay 05:36 ICT · Mía qua cửa sổ HTX thử · 0677cb5b
- LT-02/LT-05/LT-14, GP-20/40/61: cuối Thu còn chọn mía ở P2 thử; đầu Đông loại khỏi đơn mới, Xuân trở lại. Đơn mẫu đã mở vẫn giao được nếu đủ kho.
- Dispatcher exact/carry cùng byte, Godot 29/29 mỗi cỡ; đối chứng giữ mùa thứ ba 27/29. Báo thưởng chỉ từ biên nhận mẫu; nạp ảnh không trả lại.
- Không đổi P1, kinh tế, DB, art/animation/VFX hay triển khai. [Mục cũ nguyên văn](WORKLOG-2026-11-30-0536-PREVIOUS.md).

## 30/11/2026 · lượt làm ngay 05:42 ICT · Khóa miền và Đợt trên bảng HTX · 0677cb5b
- LT-02/LT-05/LT-14, GP-20/40/61: ở Xuân Bắc Bộ, Cải Cúc/Su Hào còn cửa mùa Đông từ cấp 6; loài Trung/Đợt 2 vẫn khóa dù cùng mùa hoặc kho đầy.
- Dispatcher P1 giữ nguyên; exact/carry cùng byte, Godot 36/36 mỗi bố cục; ba đối chứng ngắt cấp, miền và Đợt đều đỏ. Không đổi mã chạy, kinh tế, DB hay art. [Mục cũ nguyên văn](WORKLOG-2026-11-30-0542-PREVIOUS.md).

## 30/11/2026 · vòng 00:00 ICT · Bếp Củi nhận món, nấu tiếp · 0677cb5b
- LT-02/LT-05/LT-14 · GP-30/QD-87: cảnh thử bếp đọc lô nhận/nấu/nhận lại; kết quả từng biên nhận, giữ timer và tô cơm khi nạp ảnh.
- Studio QA Lead, Graphify thiếu CLI; Godot headless 20/20 mỗi bố cục, đối chứng chỉ đọc kết quả cuối 14/20. Dùng atlas hơi 8 khung, không sửa Asset/Animation/VFX.
- Chỉ mẫu P2 rời; không đổi P1/công thức/luật hay nghiệm thu thiết bị. [Mục cũ lưu nguyên văn](WORKLOG-2026-1130-0000-PREVIOUS.md).

## 30/11/2026 · vòng 01:00 ICT · Thu trứng hai ô theo biên nhận · 0677cb5b
- LT-02/LT-05/LT-14 · GP-13/QD-87: cảnh thử tách rời cho một ô đủ lứa rồi hai ô cùng đủ. Đọc từng kết quả đúng ô; từ chối cuối không xóa xác nhận trước.
- Studio QA Lead; Graphify thiếu CLI. Dispatcher exact/carry xuất cùng byte. Godot headless 38/38 mỗi bố cục, đối chứng chỉ đọc kết quả cuối 28/38.
- Giữ nguyên Gà Ri, chuồng và atlas 8 khung; hiệu ứng dừng khi nạp lại, giữ kho và hẹn lứa. Không đổi P1, kinh tế, schema hoặc kiểm máy thật. [Mục cũ lưu nguyên văn](WORKLOG-2026-1130-0100-PREVIOUS.md).

## 30/11/2026 · vòng 02:00 ICT · Ao đầy không phải đã vét · 0677cb5b
- LT-02/LT-05/LT-14 · GP-12/GP-13: bảng P2 phát lại từ thu cá và vét bùn tách rời; ao đầy không báo đã vét, từ chối vì thiếu thể lực giữ nguyên bùn.
- Studio QA Lead; Graphify thiếu CLI. Exact/carry xuất cùng byte; Godot headless 29/29 mỗi bố cục, đối chứng nhận xô bùn sai khi ao đầy 25/29.
- Giữ hiệu ứng giảm chuyển động và chữ tĩnh; nạp ảnh không phát lại. Không sửa asset nguồn, P1, luật, kinh tế, schema hoặc kiểm máy thật. [Mục cũ lưu nguyên văn](WORKLOG-2026-1130-0200-PREVIOUS.md).

## 30/11/2026 · vòng 03:00 ICT · HTX giữ đơn qua mùa · 0677cb5b
- LT-02/LT-05/LT-14 · GP-20/GP-40: bảng P2 tách gieo mới trái mùa khỏi khả năng giao đơn cũ từ cây đã gieo; đọc từng biên nhận, không đổi luật.
- Studio Master Router/Design Lead/QA Lead và Godot UI Control. Graphify thiếu CLI. Exact/carry fixture cùng byte, Godot headless 29/29 mỗi bố cục; đối chứng chặn đơn vì không gieo mới 25/29.
- Giữ bố cục và chữ tĩnh khi giảm chuyển động; nạp ảnh không trả thưởng hay phát lại cue. Không thêm asset hoặc đổi P1, kinh tế, DB; chưa nghiệm thu hình ảnh. [Mục cũ giữ nguyên văn](WORKLOG-2026-11-30-0300-PREVIOUS.md).

## 30/11/2026 · vòng 04:00 ICT · Chọn hàng HTX qua mùa · 0677cb5b
- LT-02/LT-05/LT-14, GP-20/GP-40: hai ngữ cảnh làm mới và thay đơn dùng nhóm hàng thử P2 của mùa này hoặc mùa trước; Ngô/Hành Mùi cấp 3 còn là ứng viên ở Hạ dù kho 0, không gieo hoặc giao được.
- P1 giữ nguyên; TS 4/4 trên từng nền, Godot 29/29 mỗi bố cục, đối chứng chỉ mùa hiện tại 21/29. Bảng tĩnh, không thêm art, animation, VFX hoặc tích hợp.
- Studio Master Router/Design Lead/QA Lead; [mục cũ nguyên văn](WORKLOG-2026-11-30-0400-PREVIOUS.md).

## 30/11/2026 · vòng 05:00 ICT · Đơn HTX sau biên nhận lên cấp · 0677cb5b
- LT-02/LT-05/LT-14, GP-20/40/61: so hai lần giao thật trong dispatcher, một lần đủ lên Lv.3 và một lần thiếu 1 XP. Chỉ trường hợp đủ cấp mới mở Hành Mùi trong bộ chọn thử P2 ở Hạ; kho 0 và không gieo được.
- P1 giữ nguyên; TS exact/carry cùng byte, Godot 32/32 mỗi bố cục, đối chứng dùng cấp trước giao 30/32. Bảng tĩnh, không thêm art, animation, VFX hoặc tích hợp.
- Studio Master Router/Design Lead/QA Lead; [mục cũ nguyên văn](WORKLOG-2026-11-30-0500-PREVIOUS.md).

## 30/11/2026 · vòng 06:00 ICT · Ô HTX hết chờ đúng lúc sang Đông · 0677cb5b
- LT-02/LT-05/LT-14, KT-14/GP-20/40/61: bộ xử lý địa phương xuất mốc bỏ đơn 10 phút; so ở hạn −1 ms và đúng lúc vào Đông. Cảnh thử lấy 2 dòng đúng mùa, không chạm đơn mía đang giữ.
- Bản dựng exact/carry giống nhau, Godot 36/36 mỗi bố cục; đối chứng mở sớm và lấy theo mùa khi bỏ đều đỏ. Không đổi runtime, kinh tế, art hay hệ thống dữ liệu. [Mục cũ nguyên văn](WORKLOG-2026-11-30-0600-PREVIOUS.md).

## 30/11/2026 · vòng 07:00 ICT · Hai ô HTX cùng hết hạn · 0677cb5b
- LT-02/LT-05/LT-14, KT-14/GP-20/40/61: bộ xử lý thật nhận bỏ hai ô trong cùng lượt; ở trước hạn 1 ms không rút mẫu. Đúng hạn, ô 1 và 3 nhận hai mã mới, giữ nguyên ô 2. Mở lại không cấp lại.
- Godot 33/33 mỗi bố cục và hai đối chứng đỏ. Duy trì mã chạy, P1, dữ liệu, hình, hoạt ảnh và VFX. [Mục cũ nguyên văn](WORKLOG-2026-11-30-0700-PREVIOUS.md).

## 30/11/2026 · vòng 08:00 ICT · Bản nháp Cải Cúc & Su Hào · 0677cb5b
- LT-02/LT-05/LT-14: CROP_N01 48×48, bốn giai đoạn riêng sau importer chuẩn. Dùng mẫu Gemini CROP_01/02 đã kiểm byte. Thêm kiểm củ tím không biến mất khi tách nền; Godot 33/33 mỗi bố cục.
- Bản nháp chỉ đọc, không thay atlas/gameplay, không VFX hoặc clip động mới. [Mục cũ nguyên văn](WORKLOG-2026-11-30-0800-PREVIOUS.md).

## 30/11/2026 · vòng 09:00 ICT · Đối chiếu gắn CROP_N01 trong ô đất · 0677cb5b
- LT-02/LT-05/LT-14: bốn khung cũ và bốn khung nháp dùng cùng ô đất, không đổi nước, chọn, vật liệu và vùng chạm; hai bố cục headless 37/37.
- Dừng ở liên kết và vị trí logic; không ảnh chụp màn hình, không avatar/điều khiển hay đổi P1. [Mục cũ nguyên văn](WORKLOG-2026-11-30-0900-PREVIOUS.md).

## 30/11/2026 · vòng 10:00 ICT · Giảm chuyển động Hơi Bếp Củi · mẫu rời từ 0677cb5b
- LT-02/LT-05/LT-14, QD-87: dùng khung hơi tĩnh kèm lời báo khi giảm chuyển động; không đổi công thức, giờ xong hay biên nhận. Không đổi asset hoặc tuyến P1.
- Godot 4.7.2: 63/63 ở mỗi bố cục logic; bản cũ và hai đối chứng đỏ. Chưa render hoặc thử thiết bị. [Lưu mục cũ](WORKLOG-2026-1130-1000-cuoi-muc-truoc.md).

## 30/11/2026 · vòng 11:00 ICT · Đọc lại số phiếu HTX sau dấu · mẫu rời từ 0677cb5b
- LT-02/LT-05/LT-14, GP-40/QD-87: cảnh thử ghi số phiếu đã giao, ô và số phiếu thay đến khi nạp/đổi cảnh thử; dấu tám khung vẫn tắt ở 600 ms.
- Godot 55/55 mỗi bố cục, hồi quy cũ 39/39; có bản vá để phát lại kiểm tra. Kho, vàng, PNG, P1 và DB nguyên trạng. Chưa kiểm hình render thật hoặc thiết bị. [Lưu mục cũ](WORKLOG-2026-1130-1100-muc-cu.md).

## 30/11/2026 · vòng 12:00 ICT · Quà Hàng Xóm không nháy lại khi đổi NPC · bản vá cục bộ trên main 0677cb5b7d5e
- LT-02/LT-05/LT-14, GP-50/QD-84: Đổi hàng xóm rồi xem lại không phát tim từ ảnh biên nhận đã xem; biên nhận mới của NPC khác và của ngày mới vẫn phát. Giữ kho/điểm, atlas và 8 nhịp.
- Godot 41/41 ở hai kích thước yêu cầu qua nút thật; bản gốc 36/41, nới biên ngày 37/41, dùng ngày chung 33/41; bài cũ 54/54. Chỉ cảnh rời, chưa thử hiển thị gốc/thiết bị, chưa tích hợp/merge/deploy. [Mục cũ nguyên văn](WORKLOG-2026-1130-1200-muc-cu.md).

## 30/11/2026 · vòng 13:00 ICT · Giảm chuyển động Giọt nước khi thu Cá Rô · bản thử trên 0677cb5b
- LT-02/LT-05/LT-14, AR-30: bật tùy chọn thì dùng một ô ảnh tĩnh cũ cho mỗi lần thu hợp lệ. Hai ao có đồng hồ riêng; tắt tùy chọn đọc lại đúng khung theo đồng hồ, không chạy lại. Không đổi nguồn ảnh, số lượng cá, P1 hoặc DB.
- Godot headless 40/40 ở mỗi cấu hình; trước sửa 25/40, cố chạy hình ở chế độ giảm chuyển động 26/40; ca gốc 88/88. Chưa kiểm ảnh render hay thiết bị, chưa tích hợp/merge/deploy. [Mục cũ nguyên văn](WORKLOG-2026-1130-1300-muc-cu.md).
