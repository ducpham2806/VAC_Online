# VAC P2 · Cảnh Godot để chỉnh sửa

Mở `prototypes/vac-low-poly/project.godot` bằng Godot **4.7.2**. Trong FileSystem, mở:

- [FarmEditable.tscn](FarmEditable.tscn): bố cục Nông trại, các khu, cây và Điền chủ. Có thể di chuyển cả nhóm hoặc từng đối tượng.
- [KitchenEditable.tscn](KitchenEditable.tscn): bố cục Bếp Củi trong hệ tọa độ riêng. Hai cảnh không phụ thuộc vào nhau.

Chọn node trong cây **Scene**, chỉnh vị trí, góc xoay hoặc tỉ lệ ở **Inspector → Transform**, bấm **Ctrl/Cmd+S** để lưu. **F6** xem cảnh đang mở. Để chỉnh hình học gốc của model GLB, mở nguồn Blender tương ứng trong `art/`; không chỉnh file cache `.godot/`.

Nếu nhận ZIP, giải nén ra thư mục mới, chọn **Import** trong Project Manager rồi mở `project.godot` trong gói. Bản ZIP dùng Nông trại làm cảnh mặc định; trong repo, cảnh khởi động hiện tại không đổi.

Các cảnh dùng node Godot được lưu sẵn, không tạo geometry trong `_ready()`, không cần dispatcher, không có lưu tiến trình hay kết nối server. Đây là bản bố trí hình ảnh để chỉnh, không phải bản gameplay, Web/PWA hay phát hành.

Cây cảnh Nông trại có các nhóm `NenDat`, `LoiDi`, `Vuon`, `Ao`, `ChuongGa`, `QuayHTX`, `BepCui` và `DienChu`. Mở `DienChu` để chỉnh riêng áo, đầu, nón, tay áo hoặc ống quần. Trong Bếp, `Architecture` giữ nền, khung và mái; `Workstation` giữ bếp, nồi, bàn, bát và hũ. Mỗi cảnh có camera và đèn riêng.

Tệp dựng lại Nông trại trong `tools/` dành cho người phát triển; không cần chạy để chỉnh cảnh. Nếu anh đã chỉnh tay, không chạy tệp dựng lại vào cùng `FarmEditable.tscn` vì nó ghi đè bố cục đã lưu.

## Kiểm tra

Cảnh nền: PR #27, cây main `56ed10b9`. Nhập project ZIP trong thư mục khác, kiểm đường dẫn và chạy trực tiếp cả hai cảnh bằng Godot 4.7.2 headless. Kiểm việc dịch chuyển, lưu bản sao và mở lại: node Bếp `Workstation/BatCom` và node Nông trại `DienChu/AoThan` giữ vị trí mới trong bản sao, các node khác và tệp gốc không đổi. Kiểm biên hình học qua camera ở 1280×720 và 844×390; chưa chụp viewport trên thiết bị. Nồi có clip nắp mở 12 cm, không tự chạy.

O-W-R: Design đối chiếu neo và phạm vi không gameplay; Art dựng Bếp; Dev tách hình học Nông trại thành node; QC nhập mới và lưu/mở lại; Reviewer kiểm diff và gói. Game Studio Agents: `game-production-scrum`, `evidence-collector`, `code-reviewer`. Graphify 0.9.105 dựng AST ở đầu phiên (4.138 nút, 11.166 cạnh), tra `AR-60 farmer kitchen assets Godot farm editor static P2`. Sprite Forge/Pixelfx không dùng cho cảnh mesh tĩnh.
