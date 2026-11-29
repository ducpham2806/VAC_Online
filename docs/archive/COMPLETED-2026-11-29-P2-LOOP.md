# Tóm tắt việc đã hoàn tất

Kết quả theo module. [Thành quả đã lưu trữ](../archive/COMPLETED-2026-11.md). Chi tiết từng ngày: [archive nhật ký cũ](../archive/WORKLOG-2026-11-03-VIEC_CAN_LAM-muc-F.md); hiện trạng đầy đủ: `17` Phần C. "Đã code" ≠ "đã áp DB thật" ≠ "đã có người chơi".

## LT-02/LT-05/LT-14 · Dấu đã giao phiếu HTX · 29/11/2026
- Tám khung dấu 24×24, có tư thế tĩnh khi giảm chuyển động; giữ nguyên sprite Lúa và Rau Muống.
- Đối chiếu Lúa/Rau Muống thật qua gieo, gặt, giao; thiếu hàng, trùng biên nhận hoặc nạp lại không đóng dấu.
- 3/3 TypeScript, Godot 39/39; ba đối chứng đỏ.
- Chỉ cảnh thử và QA cục bộ, giữ nguyên sprite cây và gameplay, P1 và server.
- Xem [bàn giao](../SESSION-HANDOFF.md).

## LT-02/LT-05/LT-14 · Hoạt ảnh quà hàng xóm · 29/11/2026
- Tám khung tim 20×26, có tư thế tĩnh khi giảm chuyển động; giữ nguyên Sprite Bác Bảy và Cô Hương.
- Đối chiếu Lúa/Rau Muống thật qua gieo, gặt, tặng; thiếu quà, tặng lặp cùng ngày và nạp lại không phát.
- 3/3 TypeScript, Godot 54/54; hai đối chứng đỏ.
- Chỉ cảnh thử và QA cục bộ, giữ nguyên hình NPC, gameplay, P1 và server.
- Xem [bàn giao](../SESSION-HANDOFF.md).

## LT-02/LT-05/LT-14 · Hơi bếp theo giờ nấu · 29/11/2026
- Tám khung hơi bếp 24×28. Đối chiếu Cơm Trắng miền Bắc và Canh Cải Cá Rô Đồng miền Trung từ dispatcher.
- Lệnh từ chối không khởi động hơi; nạp khi mẻ chưa xong giữ đúng trạng thái, nạp khi đã đủ giờ không phát hơi.
- 3/3 TypeScript, Godot 35/35; hai đối chứng đỏ.
- Chỉ cảnh thử và QA cục bộ, giữ nguyên hình Bếp Củi, gameplay, P1 và server.
- Xem [bàn giao](../SESSION-HANDOFF.md).

## LT-02/LT-05/LT-14 · Mảnh gỗ khi dọn gốc cây · 29/11/2026
- Chín khung mảnh gỗ 32×24, chỉ phát từ biên nhận dọn gốc cây hợp lệ, đúng gốc.
- Thiếu năng lượng, dọn đá, lặp lệnh/biên nhận, nạp lại đều không phát.
- 3/3 TypeScript, Godot 40/40; hai đối chứng đỏ.
- Chỉ cảnh thử và QA cục bộ, giữ nguyên hình cây, gameplay, P1 và server.
- Xem [bàn giao](../SESSION-HANDOFF.md).

## LT-02/LT-05/LT-14 · Bụi đá khi sửa Giếng · 29/11/2026
- Tám khung bụi đá từ atlas PNG 20×14, phát từ biên nhận sửa Giếng hợp lệ.
- Thiếu Xu/Đá, bù vật tư, lặp biên nhận, sửa hạng mục khác hoặc nạp ảnh đều không phát.
- 3/3 TypeScript, Godot 40/40; hai đối chứng đỏ.
- Chỉ cảnh thử và QA cục bộ, giữ nguyên hình Giếng, gameplay, P1 và server.
- Xem [bàn giao](../SESSION-HANDOFF.md).

## LT-02/LT-05/LT-14 · AR-30 Giọt nước khi thu Cá Rô · 29/11/2026
- Tám khung nước từ atlas PNG 18×12, phát từ biên nhận thu Cá Rô được dispatcher chấp nhận.
- Cả lứa thường và cuối; ô kế và nạp lại không phát nhầm.
- 3/3 TypeScript, Godot 88/88; hai đối chứng đỏ.
- Chỉ cảnh thử và QA cục bộ, giữ nguyên hình cá, gameplay, P1 và server.
- Xem [bàn giao](../SESSION-HANDOFF.md).

## LT-02/LT-05/LT-14 · QA P2 đổi vụ sau Hoàng Kim · 29/11/2026
- Gặt Hoàng Kim và gieo Lúa/Rau Muống khác giống trong cùng lô; nạp lại không mang trạng thái Hoàng Kim, bùn hoặc đã tưới sang vụ mới.
- Vụ mới chỉ thu được đúng thời gian/sản lượng thường, không chạm ô kế.
- 2/2 ca mới, 74/74 kiểm cục bộ; hai đối chứng phát hiện lệch.
- Chỉ patch kiểm thử cục bộ, không đổi gameplay, art, P1 hay server.
- Xem [bàn giao](../SESSION-HANDOFF.md).

## LT-02/LT-05/LT-14 · AR-31 bụi hạt khi gieo · 29/11/2026
- Hai SVG 5×5: hạt rơi, bụi bốc rồi tản.
- Dùng dấu nhận gieo thật và giữ cây chính thức; nạp bản lưu không bật lại.
- TS 3/3, Godot 43/43, có đối chứng; PNG/WebP chưa kiểm thiết bị.
- Cảnh độc lập, không thay gameplay, giá hay P1.
- Xem [bàn giao](../SESSION-HANDOFF.md).

## LT-02/LT-05/LT-14 · P2 khay giống qua Xuân/Hạ/Thu · 29/11/2026
- Đối chiếu selector và dispatcher ngay trước/đúng mốc mùa thật.
- Cùng lô gieo từ Xuân, vào Hạ chặn Ngô/Hành/Cải nhưng không chặn Lúa.
- Giữ nguyên ô và tiền bị từ chối, bấm mới đúng đầu Thu mới gieo.
- 6/6 mới, 69/69 cục bộ; hai đối chứng đỏ; chỉ test offline, không sửa mùa/giá.
- Xem [bàn giao](../SESSION-HANDOFF.md).

## LT-02/LT-05/LT-14 · AR-31 hạt vàng khi gặt · 29/11/2026
- SVG hạt Lúa 6×6 dùng ba sắc vàng chuẩn; 8 nhịp rơi toả.
- Godot theo mẫu gặt thật từ TS; đúng ruộng, ô bị từ chối không chạy.
- 3/3 TS, 45/45 Godot; xem PNG/WebP, chưa thiết bị.
- Không tích hợp vào game hay làm sao Hoàng Kim.
- Xem [bàn giao](../SESSION-HANDOFF.md).

## LT-02/LT-05/LT-14 · P2 gỗ sửa Nhà/Chuồng · 29/11/2026
- Dọn hai gốc xoan và đá thật; thử cả thứ tự sửa Nhà/Chuồng.
- Công trình thiếu gỗ không mất vàng/đá; không mở nhầm mục Gia Phả hoặc sân.
- Dọn thêm, mở bản lưu, bấm mới; giữ đúng sổ, Phong Thủy, sân theo bản đồ.
- 2/2 mới, 60/60 cục bộ, hai đối chứng đỏ.
- Chỉ test offline, không sửa công trình đang chạy; xem [bàn giao](../SESSION-HANDOFF.md).

## LT-02/LT-05/LT-14 · P2 tách bản lưu cục bộ · 29/11/2026
- Hai vị trí ruộng khai có snapshot sinh từ engine thật; giữ đúng byte khi tách.
- Cập nhật khóa chung không ghi đè ruộng offline, bản offline vẫn tưới tiếp riêng.
- Marker trống ngăn nhập nhầm khóa chung về sau.
- 3/3 mới, 58/58 cục bộ, đối chứng ghi đè và mất marker đỏ.
- Chỉ test JSDOM/helper, không sửa app, P1 hay đồng bộ; xem [bàn giao](../SESSION-HANDOFF.md).

## LT-02/LT-05/LT-14 · P2 NPC hai tim qua nửa đêm · 29/11/2026
- Gặt Lúa/Rau Muống thật để tặng Bác Bảy và Cô Hương, kiểm hai thứ tự ngày đầu.
- Tính ngày theo 00:00 Việt Nam, mở cảnh khi nói chuyện đạt 2 tim.
- Đánh dấu đã xem qua JSON; không lặp lại cùng ngày hoặc ngày sau.
- 4/4 mới, 55/55 cục bộ; hai lỗi giả lập đều bị phát hiện.
- Chỉ test offline; xem [bàn giao](../SESSION-HANDOFF.md).

## LT-02/LT-05/LT-14 · P2 khung cây 25/60% · 29/11/2026
- Bốn tình huống Lúa/Rau Muống khô/ướt ở ruộng gốc và khai.
- Giữ đúng sprite tại 25/60% và chín; sau gặt không còn cây.
- TS 5/5 mới, 51/51 cục bộ, Godot 65/65; hai đối chứng đổi ngưỡng đều đỏ.
- Chỉ mẫu kiểm, không sửa asset, giờ chín, giá, P1 hoặc DB.
- Xem [bàn giao](../SESSION-HANDOFF.md).

## LT-02/LT-05/LT-14 · P2 giới hạn kéo tưới · 29/11/2026
- Dùng ruộng chuẩn và hai vùng khai, hai thứ tự kéo nghịch nhau.
- Sau sửa Giếng lấy 12 ô khô/chưa chín khác nhau, bỏ ô lặp và ô lúa đã chín.
- Qua lưu/mở lại, chỉ tưới hai ô còn thiếu sau lượt mới; giữ đồng hồ từng ô.
- 2/2 mới, 46/46 cục bộ, hai đối chứng đỏ. Không đổi luật hay số liệu.
- Chỉ test offline; xem [bàn giao](../SESSION-HANDOFF.md).

## LT-02/LT-05/LT-14 · P2 Bếp và nhịp hồi ⚡ · 29/11/2026
- Gặt, nấu, lấy và mở lại cơm thật qua engine; thử ở Bắc và Trung.
- Đủ ⚡ đúng nhịp thì không mất món, sớm 1 ms chỉ cộng đúng phần thiếu, không vượt trần.
- Khi chưa đầy, giữ phần lẻ thời gian và hồi đúng nhịp kế.
- 6/6 mới, 44/44 cục bộ; hai lỗi giả lập bị bắt đúng.
- Chỉ test, không đổi luật/SQL/client; xem [bàn giao](../SESSION-HANDOFF.md).

## LT-02/LT-05/LT-14 · P2 kho Lúa cho HTX và quà · 29/11/2026
- Giao đơn HTX và tặng Bác Bảy dùng cùng lô Lúa: hai thứ tự, hai vị trí đơn.
- Khi thiếu, giữ đơn và lượt quà chưa được dùng; gặt và thử lại qua lưu/mở.
- Đối chiếu sổ thưởng, XP, kho, số đơn và dữ liệu NPC. 4/4 mới, 38/38 cục bộ.
- Hai đối chứng bỏ trừ kho bị bắt 4/4.
- Chỉ kiểm engine offline, chưa đổi luật, SQL, client hay kinh tế. Xem [bàn giao](../SESSION-HANDOFF.md).

## LT-02/LT-05/LT-14 · AR-30 Bọt cá rô nổi · 29/11/2026
- Năm khung 12×8 trên cá gốc, dưới tán chuyển động nổi sẵn có.
- Chỉ khi cá đã hiện; không báo cá chìm, cắn câu hay tới lứa.
- 18/18 Godot; đối chiếu bốn pha qua 42 mẫu, bắt lỗi sai pha/đóng khung.
- Mẫu độc lập, không đổi thu cá/thả cá/DB/P1 hoặc mở nội dung mới.
- Chưa nghiệm thu thiết bị; xem [bàn giao](../SESSION-HANDOFF.md).

## LT-02/LT-05/LT-14 · AR-30 Gợn mặt ao · 29/11/2026
- Ba gợn pixel lệch pha, chu kỳ hai giây, bờ ao và cỏ tham chiếu gốc.
- Nút giảm chuyển động giữ tại chỗ; bật lại tiếp đúng nhịp.
- 36/36 Godot, hai đối chứng đỏ; WebP kiểm byte theo khung.
- Cảnh riêng, không đổi chỗ nuôi, mùa, tỷ lệ hay DB.
- Chưa nghiệm thu thiết bị; xem [bàn giao](../SESSION-HANDOFF.md).

## LT-02/LT-05/LT-14 · AR-31 Giọt tưới · 29/11/2026
- Dải SVG 10 khung 8×8, bốn màu nước, trên PNG cỏ/luống/lúa gốc.
- AnimationPlayer chạy 12 FPS một lần, bóng giọt theo vị trí ô.
- Godot 40/40, hai đối chứng đỏ; ảnh ghép và WebP kiểm theo khung.
- Tưới/đáp án giả lập, không nối gameplay, kinh tế, máy chủ hoặc P1.
- Chưa thử thiết bị; xem [bàn giao](../SESSION-HANDOFF.md).

## LT-02/LT-05/LT-14 · P2 xem Khoai Lang Mật ngoài ruộng · 29/11/2026
- Đặt đúng bốn PNG nháp vào scene ruộng riêng, hai bên là Lúa/Rau Muống gốc.
- Godot 97/97 trên 4 giai đoạn × 2 nền; giữ đủ 47 px củ tím.
- Đối chứng thay PNG và mất màu củ đều đỏ; 15 tệp nền/ruộng gốc đúng blob.
- Xem hai ảnh ghép, không phải ảnh thiết bị; chưa duyệt asset, chưa đổi game.
- Phạm vi tiếp theo: chỉ cân nhắc nhận dạng/độ đọc ở Godot thực và kiểm client riêng khi chọn tích hợp.
- Xem [bàn giao](../SESSION-HANDOFF.md).

## LT-02/LT-05/LT-14 · AR-31 Đom đóm ven bờ · 29/11/2026
- SVG 8×8, 9 ánh sáng lệch nhịp, trôi nhẹ, không đè nhau.
- PNG Cỏ Xuân/Cây đa ghim; 48 khung/4 giây, Godot 26/26, hai đối chứng đỏ.
- Cảnh mẫu riêng, không thêm giờ/ thời tiết/logic game.
- Xem [bàn giao](../SESSION-HANDOFF.md) và gói bản thử.

## LT-02/LT-05/LT-14 · AR-31 VFX Mưa nhẹ · 29/11/2026
- SVG 2×12 trên nền cỏ/ruộng gốc, 24 nhịp 2 giây.
- Bật/tắt dừng đúng pha; Godot 24/24, hai đối chứng đỏ.
- Cảnh thử độc lập, không có luật thời tiết.
- Xem [bàn giao](../SESSION-HANDOFF.md) rồi mở gói bản thử.

## LT-02/LT-05/LT-14 · P2 Đến đúng ô để bón bùn · 29/11/2026
- Tìm đường trên bản đồ Godot thật; giữ mã lượt đi và tọa độ đích.
- Từ chối đến sớm, đổi ô/vụ, hết bùn; gửi tín hiệu offline đúng một lần.
- Godot 38/38, TS 2/2 mới, 70/70 tích lũy; hai đối chứng Godot đỏ.
- Chưa nối sản phẩm, không đổi giá/rủi may/tiến trình/DB.
- Xem [bàn giao](../SESSION-HANDOFF.md) rồi mở gói bản thử.

## LT-02/LT-05/LT-14 · P2 Bón bùn đúng vụ đã chọn · 29/11/2026
- Ứng viên độc lập xác nhận ô, giống và mốc gieo khi đến nơi.
- Từ chối ruộng khô, cây chín, vật nuôi, vụ đã thay, hết bùn; không rút ngẫu nhiên.
- 5/5 exact, 68/68 tích lũy; hai đối chứng đỏ.
- Chưa nối sản phẩm, không đổi giá/rủi may/tiến trình/DB.
- Xem [bàn giao](../SESSION-HANDOFF.md) rồi mở gói bản thử.

## LT-02/LT-05/LT-14 · P2 Sổ Gia Phả II · 29/11/2026
- Hai icon SVG 32×32 minh họa Vét/Bón; chưa gắn Sổ chính.
- Hai bộ đếm Q_CH2 đủ với kết quả bón thường hoặc Hoàng Kim; không mở nhận thưởng.
- 2/2 exact, 63/63 tích lũy, Godot 26/26; hai đối chứng đỏ.
- Art/QA bản độc lập, không đổi luật/giá/tiến trình/DB.
- Xem [bàn giao](../SESSION-HANDOFF.md) rồi mở gói bản thử.

## LT-02/LT-05/LT-14 · P2 Hai đơn HTX dùng chung kho trên Godot · 29/11/2026
- Hai thứ tự giao trong bảng HTX thật; nút hiện đúng kho và phản hồi đúng ô.
- Engine nhận lúa từ ca thu thật, giao qua JSON, không gọi API trực tiếp.
- 2/2 exact, 61/61 tích lũy, Godot 32/32; hai đối chứng đỏ.
- Chỉ QA trên bản sao, không đổi luật/giá/tiến trình/DB.
- Xem [bàn giao](../SESSION-HANDOFF.md) rồi mở gói bản thử.

## LT-02/LT-05/LT-14 · P2 Dọn chướng ngại sau khai hoang · 29/11/2026
- Cảnh điền trang gốc, AStar kiểm trước/sau xóa cả cụm xoan hoặc một ô đá.
- Lô JSON khai hoang, dọn, sửa đúng vật liệu; mở lại không tiêu hay nhận lần nữa.
- 2/2 exact, 59/59 tích lũy, Godot 32/32; hai đối chứng đỏ.
- Chỉ QA trên bản sao, không đổi luật/giá/tiến trình/DB.
- Xem [bàn giao](../SESSION-HANDOFF.md) rồi mở gói bản thử.

## LT-02/LT-05/LT-14 · P2 Ánh Hoàng Kim · 29/11/2026
- Bốn SVG 32×32 tạo một nhịp nở/tan theo palette VAC ghim.
- Bón thật qua nhánh thử ngoại tuyến, đọc diff sự kiện trước/sau JSON.
- 2/2 exact, 57/57 tích lũy, Godot 40/40; ba đối chứng đỏ.
- Chỉ asset/QA tách biệt, không đổi luật/giá/tiến trình/DB.
- Xem [bàn giao](../SESSION-HANDOFF.md) rồi mở gói bản thử.

## LT-02/LT-05/LT-14 · P2 Dấu rổ trứng Gà Ri · 29/11/2026
- Hai SVG 32×32 rổ rơm/trứng theo palette VAC ghim.
- Engine sửa chuồng, mua, thu qua JSON, kiểm số lứa và ô bên cạnh.
- 2/2 exact, 55/55 tích lũy, Godot 34/34; ba đối chứng đỏ.
- Chỉ asset/QA tách biệt, không đổi luật/giá/tiến trình/DB.
- Xem [bàn giao](../SESSION-HANDOFF.md) rồi mở gói bản thử.

## LT-02/LT-05/LT-14 · P2 Thẻ sọt HTX · 29/11/2026
- Hai SVG 32×32 sọt vơi/đầy theo palette VAC ghim.
- Engine sinh phiếu, gặt qua mở lại, đối chiếu thiếu/đủ và phiếu thay.
- 2/2 exact, 53/53 tích lũy, Godot 29/29; ba đối chứng đỏ.
- Chỉ asset/QA tách biệt, không đổi luật/giá/tiến trình/DB.
- Xem [bàn giao](../SESSION-HANDOFF.md) rồi mở gói bản thử.

## LT-02/LT-05/LT-14 · P2 Mốc đất khai hoang · 29/11/2026
- Hai SVG 32×32 bụi rễ/mầm trên luống theo palette VAC ghim.
- Engine kiểm vùng 1/2, mã đất và ô LAND sau mở lại.
- 2/2 exact, 51/51 tích lũy, Godot 20/20; hai đối chứng đỏ.
- Chỉ asset/QA tách biệt, không đổi luật/giá/tiến trình/DB.
- Xem [bàn giao](../SESSION-HANDOFF.md) rồi mở gói bản thử.

## LT-02/LT-05/LT-14 · P2 Thẻ giờ gặt · 29/11/2026
- Tạo mẫu SVG/Godot 32×32 với hai dấu khác hình và trạng thái ẩn.
- Mẫu Lúa/Cải Xanh giữ mốc từ engine qua JSON; đúng hạn đổi dấu, gặt xong ẩn.
- 2/2 exact, 49/49 tích lũy, Godot 18/18; hai đối chứng đỏ.
- Chỉ art/demo/QA, không sửa luật, map, server, P1; chưa thử thiết bị.
- Xem [bàn giao](../SESSION-HANDOFF.md) rồi mở gói asset lõi độc lập.

## LT-02/LT-05/LT-14 · P2 thử Bảng bờ ao đọc số liệu · 29/11/2026
- Thu Cá Rô thật trong bản sao engine mới chuyển mức chờ thành đầy.
- Mở JSON/lứa sau giữ trần. Godot nhận mẫu chỉ đọc, lỗi mẫu thì ẩn.
- 2/2 exact, 47/47 tích lũy, đối chứng đỏ; Godot 16/16.
- Không dựng thêm asset; không thay gameplay, map, server hoặc P1.
- Xem [bàn giao](../SESSION-HANDOFF.md) và gói bản thử độc lập.

## LT-02/LT-05/LT-14 · QA P2 phiếu HTX ba dòng · 29/11/2026
- Sinh phiếu Lúa/Rau Muống/Cá Rô qua engine, không viết đè mẫu phiếu.
- Thiếu hai hoặc một dòng không trừ phần đủ hoặc thưởng qua JSON.
- Thu đủ hai loại theo hai thứ tự thì giao đúng một phiếu và đổi ID.
- 2/2 ca mới, 45/45 tích lũy; hai đối chứng đỏ; không đổi cân bằng.
- Xem [bàn giao](../SESSION-HANDOFF.md); không chạy server/thiết bị.

## LT-02/LT-05/LT-14 · QA P2 lứa cuối Chuồng/Ao · 29/11/2026
- Gà Ri và Cá Rô qua đủ các lứa bằng bộ đọc thao tác JSON và engine.
- Lứa cuối trống đúng ô; mở lại không thu lặp hay ảnh hưởng ô bên cạnh.
- Mua mới trừ một lần, khởi tạo đủ lứa và chỉ thu tiếp khi tới hạn.
- 2/2 ca đích, 43/43 tích lũy; hai đối chứng đỏ; không đổi luật.
- Xem [bàn giao](../SESSION-HANDOFF.md); không chạy server/thiết bị thật.

## LT-02/LT-05/LT-14 · QA P2 tưới sát mốc gặt · 29/11/2026
- Lúa/Cải Xanh: tưới chỉ cắt phần giờ còn lại, không cộng lượt hai.
- Qua JSON, trước hạn thiếu 1 ms không gặt; đúng hạn gặt đúng một lần.
- Gieo vụ sau trả tiền giống, đặt lại thời gian và cho tưới mới.
- 2/2 ca đích, 41/41 tích lũy; 3 đối chứng đỏ, chỉ engine cục bộ.
- Xem [bàn giao](../SESSION-HANDOFF.md); không thay luật hoặc nghiệm thu.

## LT-02/LT-05/LT-14 · QA P2 thưởng Chương 1 · 29/11/2026
- Qua lô thao tác thật: chọn hướng, gieo/tưới/gặt và sửa Nhà chính.
- Chưa đủ mục tiêu không trả thưởng; đủ rồi chỉ nhận một lần đúng nhánh.
- Mở JSON giữ nhánh/đã nhận; Chương 2 vẫn khóa trong bản thử.
- 2/2 ca mới, 39/39 tích lũy; ba đối chứng đỏ, chỉ engine cục bộ.
- Xem [bàn giao](../SESSION-HANDOFF.md); không đổi chính sách P1-12 hoặc P2.

## LT-14 · Hồi quy Nồi Đất có sẵn · 29/11/2026
- Bếp chưa sửa hoặc chưa đủ cấp không ghi công thức.
- Thiếu trong công thức hoặc trong kho không mất nguyên liệu.
- Thử đúng giữ kho và thưởng một lần kể cả khi mở lại JSON; nấu mới tiêu.
- Bắc/Trung lấy đúng một phần Canh; 3/3 ca mới, 37/37 tích lũy; ba đối chứng đỏ.
- Không mở Bếp + xưởng nghề Đợt 2; xem [bàn giao](../SESSION-HANDOFF.md).

## LT-02/LT-05/LT-14 · QA P2 hai ô Cá Rô · 29/11/2026
- Chỗ cá và ruộng/mép ao dùng đúng giống; không mất vàng khi thả sai.
- Hai mốc thu lệch giữ đúng sau mở lại; thu sớm và thu lặp không được.
- Mỗi ô trả đúng sản phẩm, XP và mốc lứa sau; bùn dừng ở trần.
- Ba đối chứng đỏ, 34/34 Vitest; chỉ QA cục bộ.
- Xem [bàn giao](../SESSION-HANDOFF.md).

## LT-02/LT-05/LT-14 · QA P2 khai hoang vùng hai · 29/11/2026
- Từ vùng chưa mở, yêu cầu vùng hai trước vùng một bị chặn.
- Gieo tại vùng một và mở lại: cây giữ nguyên, lệnh cũ không phát lại.
- Khi vừa đủ vàng và thể lực, bấm lần mới chỉ mở đúng các ô vùng hai.
- Ba đối chứng đỏ; 32/32 Vitest; chỉ QA cục bộ.
- Xem [bàn giao](../SESSION-HANDOFF.md).

## LT-02/LT-05/LT-14 · QA P2 nhận món trước mẻ kế · 29/11/2026
- Dọn vật liệu sửa Bếp, gieo và gặt Lúa.
- Qua mở lại, mẻ đã chín còn khóa Bếp tới khi lấy món.
- Lệnh cũ không phát lại; bấm mới bắt đầu mẻ kế.
- Hai đối chứng đỏ; 30/30 Vitest; chỉ QA cục bộ.
- Xem [bàn giao](../SESSION-HANDOFF.md).

## LT-02/LT-05/LT-14 · QA P2 quà lúa chung kho · 29/11/2026
- Bán lúa, còn một quà; đúng một NPC nhận.
- NPC hụt giữ lượt; mở lại, gặt thêm rồi bấm mới.
- NPC đầu không nhận trùng, hai sở thích riêng.
- 28/28 Vitest; hai đối chứng đỏ.
- Chỉ QA cục bộ. Xem [bàn giao](../SESSION-HANDOFF.md).
