# P2 · Cảnh xem trước cụm asset Bếp Củi

Theo [LT-02](../07_LO_TRINH.md) và [AR-01, AR-60](../05_ART_AUDIO.md), dựng một cảnh xem riêng từ GLB đã nằm trên main. Dùng cảnh này để duyệt tỷ lệ, hướng cửa lò và độ che giữa các đạo cụ trước khi chuyển vào luồng chơi.

## Mở cảnh

Mở [project Godot](../../prototypes/vac-low-poly/project.godot) bằng Godot 4.7.2. Trong FileSystem, mở [KitchenAssetReview.tscn](../../prototypes/vac-low-poly/art/kitchen_review/KitchenAssetReview.tscn), rồi bấm **F6** để chạy cảnh với camera trực giao. Có thể mở bằng dòng lệnh:

```sh
project=prototypes/vac-low-poly
godot --path "$project" --editor --import
godot --path "$project" res://art/kitchen_review/KitchenAssetReview.tscn
```

## Mốc đặt

Các tọa độ tính bằng mét trong hệ Godot X/Y/Z. Cả bốn mẫu dùng tỉ lệ gốc và không xoay. Sàn studio có mặt trên Y = 0,05 m.

| Mẫu | Điểm đặt | Mốc tham chiếu |
| --- | --- | --- |
| Khung gỗ | `(0, 0.05, -1.40)` | [Gốc chân cột](P2-KITCHEN-ROOF-FRAME.md) |
| Lò đất | `(-0.43, 0.05, 0.23)` | [Gốc thân lò, cửa hướng +Z](P2-CLAY-WOOD-STOVE.md) |
| Bàn soạn | `(1.63, 0.065, 0.23)` | [Mặt bàn ở Y = 1,12 m](P2-KITCHEN-PREP-TABLE.md) |
| Hũ đất | `(2.10, 0.06, -0.81)` | [Tâm đáy hũ phía sau bàn](P2-KITCHEN-EARTHENWARE-JAR.md) |

Nguồn đặt là [KitchenArt.gd](../../prototypes/vac-p2-godot/Godot-Thu-Trung-Hai-O/KitchenArt.gd). Trong cảnh chơi hiện hành, Nồi Đất và Bát Cơm dùng GLB và trạng thái Bếp. Cảnh xem này dành riêng cho bốn đạo cụ tĩnh, với camera, ánh sáng và sàn thử riêng. Các phần Điền chủ và nội dung [gói mẫu rời #27](P2-ART-BACKLOG-MERGE-2026-12-03.md) tiếp tục theo quy trình duyệt của chúng.

## Kết quả kiểm

- Godot 4.7.2 nhập lạnh và chạy đúng scene riêng trên bản sao nguyên project. Checker xác nhận bốn đường GLB, vị trí, hướng, bao hình, sàn và camera. Hình học nằm trong viewport logic ở cả 1280×720 và 844×390, lề nhỏ nhất lần lượt khoảng 100 và 54 px. Đối chứng dịch Hũ 0,10 m bị bắt ở cả hai cỡ.
- Blender Cycles dùng cùng bốn GLB, vị trí và camera từ scene. [Ảnh studio 844×390](../screenshots/p2-kitchen-asset-review-844x390.webp) thấy trọn khung, cửa lò và bàn; mặt bàn che một phần thân hũ.
- Cần kiểm camera trong cảnh chơi, độ che nhân vật, WebGL2 và thiết bị thật khi tích hợp.

Chạy checker sau lần import:

```sh
godot --headless --path prototypes/vac-low-poly \
  --script res://qa/check_kitchen_asset_review.gd
```
