# AR-60 · Gộp cảnh Godot và mẫu rời VAC · 03/12/2026

Theo yêu cầu PO, gom các phần VAC đã nghiệm thu sau #27. Giữ nguyên cảnh khởi động, luồng chơi, P1, luật Ao/Bếp, DB và cấu hình phát hành.

- [Hai cảnh có thể chỉnh riêng](../../prototypes/vac-low-poly/editor/README.md), nguồn #28 `622e847`: Nông trại và Bếp Củi. ZIP Godot đã kiểm nhập mới và thử chỉnh/lưu/mở lại. Không chép vào bản người dùng đã sửa.
- [Cảnh duyệt bốn GLB Bếp](P2-KITCHEN-ASSET-REVIEW.md), nguồn `c32911b`: scene studio riêng; thân hũ còn bị che một phần ở góc camera hiện tại. Không phải cảnh Bếp chơi thật.
- [Bụi cỏ bờ ao năm lá](P2-POND-REED-CLUMP-3D.md), mẫu GLB rời. Chưa đặt trong bất kỳ cảnh nào. Không thay hay nhân đôi ba cụm cỏ hình khối của Ao tương tác.
- Canvas #20 đã nằm trong lịch sử main; không gộp lặp. Nhánh cũ có migration trùng số vẫn ngoài phạm vi. Không deploy hay áp DB thật.

Xác minh trên cây gộp: 546/546 test, typecheck, build và check:docs. Godot 4.7.2 nhập lạnh, mở trực tiếp cả ba cảnh và kiểm bốn GLB Bếp ở hai cỡ viewport logic; mẫu cỏ nhập lạnh riêng. Không đánh đồng viewport logic với render WebGL2 hay ảnh thiết bị.
