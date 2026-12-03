# P2 · Bụi lá trang trí 3D

**Phạm vi: mẫu rời, chưa gắn cảnh.** Theo [LT-02](../07_LO_TRINH.md) và [AR-01/AR-60](../05_ART_AUDIO.md), bụi gồm ba lá non dáng rộng, khác góc, tông lá mờ, gân nhẹ; tránh đế nổi hoặc hình dáng giống lúa, cỏ dại cần dọn và dấu tương tác. Kiểm dáng ở 1280×720 và 844×390; việc gắn bản đồ, WebGL2 và thiết bị thật kiểm riêng.

## Bảy vị trí nguồn

[`farm.gd`](../../prototypes/vac-low-poly/farm.gd) dòng 195–196, 253–258: mỗi lần gọi tạo ba cone nghiêng, tâm theo vòng bán kính .10, phần cao của transform Y=.20, kích thước `(.12,.43,.09)`. Từ vertex cone 8 cạnh (dòng 60–74) và transform (108–113), AABB **tương đối với điểm gọi** là X≈[−.09869,+.19737], Y≈[−.01886,+.39169], Z≈[−.17093,+.17093], span khoảng .296×.411×.342. Đây là hình học nguồn; lấy một bounding box đối xứng không cho cùng số. Mẫu mới giữa đáy X/Z, đáy Y=0, X/Z mỗi chiều tối đa .46, cao .33–.44; có thể phủ rộng hơn và bỏ phần chân cũ lún nhẹ.

| Bụi | Điểm gọi gốc (X,Y,Z), local scene farm | Lưu ý nếu gắn sau |
|---|---|---|
| 1 | (−5.56, .14, 1.40) | Sát mép đất ô ruộng phía tây; hộp mẫu tối đa có thể lấn vào mặt luống. |
| 2 | (−1.72, .14, 3.99) | Sát đầu luống phía nam; tâm cách đầu luống Z=3.905 đúng .085. |
| 3 | (3.90, .14, −.20) | Tâm cách mép đường Z=−.17 khoảng .03, đáy có thể cắt đường cao .164. |
| 4 | (5.34, .14, −.40) | Tâm nằm trong đế sạp HTX cao đến .26; đáy Y=.14 chìm khoảng .12 ở phần trên đế. |
| 5 | (.91, .14, −4.01) | Gần cây ở (1.10,.13,−4.45): so bóng và dáng ở góc camera; không suy va thân từ khoảng cách tâm. |
| 6 | (−3.10, .14, 4.22) | Ngoài luống; với biên mẫu tối đa, Z thấp nhất 3.99 vẫn tách khỏi mép luống 3.905. |
| 7 | (2.15, .14, 4.62) | Phía ngoài bờ Ao; không đặt vào mặt nước hay thay vùng chọn Ao. |

Mặt cỏ Y=.14, đường ngang Y=.164, đất luống trên Y=.23 (`farm.gd` 165–183, 260–262); vì vậy dùng đúng X/Z gốc và scale 1 khi dựng đối chứng, không tự nâng đồng loạt. Bụi 3 thử so Y=.14 với Y=.164 để xem chân chìm hoặc hở ở nền chia hai mức. Bụi 4 thử Y=.14 (tái hiện chỗ cũ) và kiểm xem có cần Y=.26 cho phần đặt trên đế sạp; **không** chốt neo mới từ phép tính, vì mép đế và cảnh nhìn chưa được duyệt. Giữ HTX, đường, ruộng và cây nguyên trạng. Nếu được duyệt gắn, chỉ thay bảy nhóm cone cũ, không vẽ trùng. Chưa mount, chưa kiểm lớp che trong map.

## Không đổi luật hay kinh tế

Bảy bụi do `_make_farm` trang trí, không dùng ID ô, trạng thái `WILD`, giai đoạn lúa, kho hay điền trang. [GP-14](../01_GAMEPLAY.md) và [Phaser EstateScene](../../src/game/slice/EstateScene.ts) có cỏ dại của đất hoang riêng; không thay các sprite P1, không thêm loại cây, giống, sản phẩm, giá, thu hoạch, điểm, va chạm, phương thức tương tác hay DB. Màn P2 chọn phòng qua ray–AABB (`farm.gd` 401–418), không phải qua mesh bụi. Tọa độ trên là đối chiếu nguồn, không phải bằng chứng runtime đã đổi.

## Lỗi thấy khi xem bản đầu

Cả ba cuống bản đầu kết thúc ngoài phiến lá; ảnh có khe sáng ở mối nối. QC kiểm hình học GLB xác nhận không có tiếp xúc mỗi cuống với phiến tương ứng. Bản sửa đưa đầu từng cuống vào trong phiến và làm sáng nhẹ mặt dưới; kiểm lại mối nối bằng hình học và hai ảnh. Đây là lỗi mẫu, không phải lỗi bản đồ hay chức năng cây.
