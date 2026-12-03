# VAC P2 · Gom các đầu ra đã kiểm ngày 03/12

Bổ sung các đầu ra sau [gói 28 bàn giao](P2-DELIVERED-CONSOLIDATION.md) trên nền `8b52149`. Phạm vi gồm mẫu rời và công cụ QA. Việc đặt vào cảnh, thay tài sản P1, thay dữ liệu và triển khai thuộc quy trình riêng.

| Đầu ra | Ref nguồn | Bằng chứng |
|---|---|---|
| Cột gỗ HTX | `c6276ab`, PR #16 | [Phiếu](P2-HTX-TIMBER-POST-3D.md) |
| Bệ đất HTX | `28c9bfa`, PR #17 | [Phiếu](P2-HTX-EARTHEN-PLINTH-3D.md) |
| Nền ruộng lúa | `3e18cc2`, PR #18 | [Phiếu](P2-RICE-PLOT-EARTH.md) |
| Nón lá | `1940e34`, PR #19 | [Phiếu](P2-FARMER-CONICAL-HAT.md) |
| Xuất bảng Canvas ngoại tuyến | `2f4f1ec`, PR #20 | [Phiếu](P2-OHMYGAME-CANVAS-PILOT.md) |
| Nền cỏ nông trại | `20a733b`, PR #21 | [Phiếu](P2-FARM-GRASS-FOUNDATION.md) |
| Thân áo nông dân | `09e4148`, PR #22 | [Phiếu](P2-FARMER-WORK-SHIRT.md) |
| Icon Canh Cải Cá Rô | `9852519` | [Phiếu](P2-FISH-SOUP-ICON-DELIVERY.md) |
| Lò đất Bếp Củi | `23f4fc2` | [Phiếu](P2-CLAY-WOOD-STOVE.md) |
| Bàn soạn Bếp Củi | `VAC-CHAIN-20261203-0905` | [Phiếu](P2-KITCHEN-PREP-TABLE.md) |

Bản gom giữ các file gameplay và kiểm thử đã có trên main. Icon Canh dùng bốn tệp đã công bố. Bảng Canvas chỉ có bằng chứng xuất ZIP ngoại tuyến. OhMyGame thật, render trong cảnh, WebGL2, thao tác và thiết bị thật chưa được kiểm ở lượt gom.

Trên cây gom, typecheck, 544/544 test, build và kiểm tài liệu đều đạt. Godot 4.7.2 nhập lạnh tám GLB và ba PNG ở dự án tạm. Checker Lò đất và Bàn soạn chạy lại đạt. Canvas tái xuất ZIP khớp từng byte với gói đã bàn giao. Reviewer đối chiếu blob nguồn và duyệt Bàn soạn trong phạm vi mẫu rời.
