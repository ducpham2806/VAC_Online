# P2 · Mẫu rời Nhà Chính và Chuồng Gà trước/sau sửa

LT-02, GP-14, AR-01/AR-60. Phục hồi từ gói bàn giao `VAC-P2-Nha-Chinh-Chuong-Ga-GLB.zip`: bốn GLB và hai nguồn Blender tại [thư mục art](../../prototypes/vac-low-poly/art/). Đây là mẫu để duyệt dáng, chưa tích hợp cảnh.

| Hạng mục | Trước sửa | Sau sửa |
|---|---|---|
| Nhà Chính | `estate/house_ruined.glb` | `estate/house_repaired.glb` |
| Chuồng Gà | `estate/coop_ruined.glb` | `estate/coop_repaired.glb` |

Hai biến thể của mỗi hạng mục cùng gốc nền Y=0 và mặt tiền +Z. Bản hư có chi tiết thiếu/gãy, không chỉ đổi màu. Cả hai mẫu Chuồng đều để trống; không suy số gà hoặc trạng thái sửa từ art. Tham chiếu nguồn bàn giao `70253e4`, cây nguồn main `4fe51b8`.

Kiểm từng GLB bằng dự án Godot 4.7.2 cô lập; chưa kiểm fit trên map, bố cục mobile hoặc WebGL2. Nếu tích hợp sau, tách trạng thái sửa và các ô đã thả; giữ quyền xác định từ engine, không tự thêm chi phí, thao tác, vùng bấm hoặc dữ liệu lưu.
