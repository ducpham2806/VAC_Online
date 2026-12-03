# P2 · Cụm sen Ao 3D

**Phạm vi: duyệt dáng mẫu rời, chưa gắn cảnh.** Đây là một cụm lá và hoa trang trí dùng lặp, không phải giống, vật phẩm hay điểm tương tác. Theo [LT-02](../07_LO_TRINH.md), [AR-01/AR-60](../05_ART_AUDIO.md), giữ dáng low-poly làng quê Việt, lá xanh dịu có khe/gân, hoa hồng phấn có nhụy ấm, vật liệu mờ, đọc được từ camera isometric. Hai khung 1280×720 và 844×390 kiểm dáng; không thay nghiệm thu WebGL2 hoặc điện thoại.

## Đối chiếu nền và điểm đặt về sau

[Farm P2, `_pond()`](../../prototypes/vac-low-poly/farm.gd) dòng 29, 276–293: tâm Ao `(2.65,.15,2.30)` trong tọa độ scene farm. Bốn vị trí cũ mỗi nơi có một trụ lá dẹt `.52×.028×.43`, năm cánh và một nhụy. Tính từ kích thước đã khai báo, đáy lá cũ Y=.266; đỉnh lá Y=.294. Mặt nước ngoài/trong tương ứng Y=.255 và .2595. Nếu có lượt gắn được duyệt, dùng model đáy local Y=0 ở các neo thử sau (không xoay, scale 1):

| Cụm nguồn | Tâm lá cũ (X,Y,Z) | Điểm neo đáy đề xuất (X,Y,Z) |
|---|---|---|
| 1 | (3.10, .28, 1.52) | (3.10, .266, 1.52) |
| 2 | (3.37, .28, 1.98) | (3.37, .266, 1.98) |
| 3 | (3.78, .28, 1.67) | (3.78, .266, 1.67) |
| 4 | (1.63, .28, 2.68) | (1.63, .266, 2.68) |

Điểm neo này giữ mặt dưới cao .0065 trên nước trong và .011 trên nước ngoài. Không tự nâng đến tâm cũ Y=.28 hoặc hạ model xuống xuyên nước. Chỉ thay các nhóm lá/cánh/nhụy ở dòng 287–293, không thay mặt nước, đá, sàn gỗ hoặc cá. Không đặt chồng cả mesh mới lẫn primitive cũ.

## Điểm cần kiểm riêng khi gắn

- Với biên X/Z tối đa .54×.46, hộp bao cụm 2 và 3 chồng nhau .13 theo X, .15 theo Z; cụm 1 và 2 có thể vừa chạm biên Z. Đây là tính bảo thủ từ hộp bao, chưa chứng tỏ lá thật chạm nhau. Không tự dịch vị trí. Cụm 3 gần mép lớp nước trong nhất: ở góc hộp bao xa tâm, giá trị elip lý tưởng x²/a²+z²/b² ≈ .988; nước thật là mesh đa giác. Kiểm chân không bị nước che, lá không cắt nhau, khu vực đá thứ 14 (chỉ số từ 0, tâm khoảng X=4.261, Z=1.413) không che cánh.
- Sàn gỗ hiện hữu (`farm.gd:294–298`) kết thúc ở X=1.2525 và Z=2.035; cụm 4 bắt đầu không thấp hơn X=1.36, Z=2.45 với biên mẫu tối đa. Hai hình cá trang trí ở dòng 299–302, tâm thân X/Z (2.47, 2.52) và (2.90, 2.94), tách khỏi bốn hộp bao sen theo X hoặc Z kể cả đuôi. Vẫn xem chồng silhouette từ camera chéo; nhìn chồng trên ảnh không đồng nghĩa giao hình 3D.
- Không sửa `POND_HITBOX` / luồng chọn phòng Ao (`farm.gd:30,401–418`). [GP-12/GP-13](../01_GAMEPLAY.md) là nguồn luật thả–thu thủy sản và bùn, không gắn cụm sen với hành động. [Catalog](../../data/catalog.csv) có `CROP_19` trong Đợt 2 nhưng bốn cụm này không mang ID đó, không mọc/thu, không mở khóa, không giá, không thưởng hay thay DB. Bản pixel P1 và tuyến hiện hành giữ nguyên.

Tọa độ và cảnh báo trên do đọc mã và tính hình học, không phải kết quả đặt model trong map hoặc chạy gameplay.

## Lỗi phát hiện khi xem mẫu trên cloud

Ở bản đầu, ảnh có nêm đen trong khe lá. Chiếu tia thẳng đứng lên GLB cho thấy mặt đáy lõm đã được chia tam giác bắc qua khe (tại các điểm thử cách tâm .08, .10 và .12 m theo hướng khe). Bản sửa chia mặt đáy thành quạt tam giác có tâm và giữ nguyên biên. Tia tại khe phải đi qua, còn tia trên thân lá phải gặp hình học thật. Đây không phải lỗi mặt nước/camera trong game; chưa sửa bản đồ.
