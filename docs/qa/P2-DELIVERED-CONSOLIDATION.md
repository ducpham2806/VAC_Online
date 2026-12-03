# P2 · Danh mục các gói đã bàn giao

Ứng viên tích hợp dữ liệu từ cây GitHub main `4fe51b8`. Chỉ đưa mã nguồn mẫu rời đã bàn giao, tài liệu và hồi quy; không tự gắn tài sản vào cảnh hay bật hoạt ảnh trong game. Không thay vùng bấm, điều hướng, gameplay, số liệu kinh tế, P1, DB, Vercel hoặc workflow.

## MoonCat · các mẫu tĩnh

| Nhóm | Mẫu |
|---|---|
| Công cụ | [Liềm](P2-HARVEST-SICKLE-3D.md), [Cuốc](P2-GARDEN-HOE-3D.md), Túi Hạt (mẫu rời `art/tools/seed_pouch.glb`) |
| Tiểu cảnh | [Hàng rào tre](P2-BAMBOO-FENCE-3D.md), [Chum đất](P2-CLAY-JAR-3D.md), [Bụi lá](P2-LEAF-CLUMP-3D.md), [Cây tán bờ](P2-FARM-BOUNDARY-TREE-3D.md), [Lối đất](P2-FARM-DIRT-CROSS-3D.md), [Đá ven lối Tây](P2-WEST-PATH-PEBBLE-3D.md) |
| Ao | [Sàn gỗ](P2-POND-DOCK-3D.md), [Cụm sen](P2-POND-LOTUS-3D.md), [Đá viền](P2-POND-RIM-STONE-3D.md), [Mặt nước](P2-POND-WATER-INSET-3D.md), [Bờ đất](P2-POND-EARTH-BANK-3D.md) |
| HTX | [Mặt quầy tre](P2-HTX-BAMBOO-COUNTER-3D.md), [Mái ngói](P2-HTX-CLAY-ROOF-3D.md), [Diềm gỗ](P2-HTX-WOOD-FASCIA-3D.md) |

## Phiên VAC · mẫu rời đã có nguồn

[Cuốc bổ đất](P2-GARDEN-HOE-STRIKE.md), [Sen Ao đung đưa](P2-POND-LOTUS-SWAY.md), [Nồi Đất nhấc nắp](P2-KITCHEN-CLAY-POT-LID.md), [icon Cơm Trắng](P2-RICE-BOWL-ICON.md), [Bát Canh Cải Cá Rô Đồng](P2-FISH-SOUP-BOWL.md). Những mẫu này không tự thay bản tĩnh hoặc trạng thái/hiệu ứng thật. Không gom ảnh xem thử, nhật ký thô, bản nháp hoặc mẫu chưa có phép đưa lên GitHub.

## Hồi quy và giới hạn

- 11 tệp hồi quy dispatcher bổ sung: [Nhà/Chuồng](P2-ESTATE-SHARED-TIMBER-DISPATCH.md), [trứng cuối](P2-COOP-FINAL-CYCLE-RESTOCK.md), [thu lúa đúng ô](P2-GARDEN-SHARED-HARVEST-DISPATCH.md), [Gia Phả](P2-GENEALOGY-PREVIEW-GATE.md), [giới hạn quà qua hai vật phẩm](P2-NPC-CROSS-ITEM-GIFT.md), [Kho tặng quà](P2-SHARED-GIFT-WORK-BOARD.md), [Ao đầy/tích lại](P2-POND-FULL-HARVEST-REFILL.md), [bùn qua nhiều vùng](P2-POND-MUD-CROSS-ZONE-DISPATCH.md), bón vào đúng ô đã tưới, [tưới lẻ rồi tưới loạt](P2-WELL-SINGLE-THEN-BATCH.md), bán lẻ/giao HTX.
- Dùng hồ sơ giả. Bản gom đã chạy typecheck, 544 test / 126 tệp, build và kiểm docs. Godot 4.7.2 nhập lạnh 21 GLB trong thư mục cô lập; năm phép kiểm native của Túi Hạt, Cuốc bổ đất, Sen đung đưa, Nồi Đất nhấc nắp, Bát Canh và phép kiểm ba kích thước icon đều đạt. Từng phiếu ghi riêng bằng chứng lượt trước; không suy từ nhập GLB/headless rằng đã thấy mẫu trong cảnh thật.
- Chưa chạy WebGL2, thử iPhone/Android hoặc phát hành bản gom.
