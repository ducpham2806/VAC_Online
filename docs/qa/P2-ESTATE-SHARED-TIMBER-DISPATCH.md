# QA P2 · Nhà chính và Chuồng gà dùng chung gỗ

**Thẻ:** LT-02 · GP-14/KT-18. **Phạm vi:** một ca hồi quy ở Bảng Việc P2 với hồ sơ giả, không phải nghiệm thu Closed Beta.

## Cách chạy lại

```sh
npm test -- --no-cache prototypes/p2-estate-shared-timber-dispatch.test.ts prototypes/p2-house-coop-timber-order-reopen.test.ts prototypes/p2-estate-confirmation.test.ts
```

- Gọi dispatcher thật: `GET /work` và `POST /work/run`. Nạp 7 gỗ và đúng tổng vàng/đá cho cả hai; cả hai dùng chung Kho. Kiểm hai thứ tự Nhà trước và Chuồng trước.
- Sửa hạng mục đầu chỉ sau xác nhận. Hạng mục còn lại vẫn được liệt kê vì chưa sửa, không có nghĩa là đủ tiền/vật liệu. Engine phải từ chối khoản chi thứ hai, không làm mất vật liệu hoặc mở chuồng/nhà sớm.
- Sau khi mở lại bản lưu JSON, dọn gốc cây để tăng từ 1 lên đúng 6 gỗ rồi sửa hạng mục còn lại. Không được áp chi phí hoặc phần mở khóa lần thứ hai nếu gửi lại thao tác hoàn tất.
- Mức kỳ vọng đối chiếu KT-18 và chỗ nuôi hiện có, không tính bằng lại hàm đang được kiểm. Bài cũ kiểm engine trực tiếp; ca này khóa phần nối Bảng Việc với hồ sơ và biên nhận. Không có thay đổi gameplay, kinh tế, UI, tuyến P1 hoặc DB.

## Bằng chứng chạy trên cloud

- Ca mới: 2/2; Reviewer chạy độc lập 6/6 theo lệnh trên, trên tệp test SHA-256 `1aff20083ac8cf03946d82e31a67362a4b4e960feb9040b5962454b36bfc0d8d`.
- QC trên bản sao cố tình giữ nút sửa đã hoàn tất: cả hai ca dispatcher phát hiện lỗi, hai ca engine cũ vẫn qua. Không đưa bản đối chứng vào repo.
- `npm test -- --no-cache`: 531/531. `npm run typecheck`, `npm run build`, `npm run check:docs`, `git diff --check`: đạt. Build còn cảnh báo kích thước chunk.

## Bàn giao O-W-R

- Director: chọn điểm tranh chấp vật liệu giữa hai nút sửa trong GP-14. Không đụng Bếp/Kho hoặc lịch Phiên VAC. Không đổi luật.
- Design và Art/UI: đối chiếu hợp đồng xác nhận và ý nghĩa nút/biên nhận; không tạo asset hay đổi giao diện.
- Dev: bổ sung ca dispatcher. QC dùng bản sao tách riêng, Reviewer đối chiếu phạm vi và bằng chứng.
- Game Studio Agents: `game-production-scrum` để chốt tiêu chí; `evidence-collector` để phân biệt phản hồi dispatcher với ảnh giao diện; `code-reviewer` để rà patch độc lập.
- Graphify 0.9.105 trên cây nền `c995c06`, AST cục bộ: `graphify update .` rồi `graphify query "P2 estate stale confirmation insufficient coins repair well reclaim target dispatcher save reopen"`. Đồ thị 1.227 nút, 3.747 cạnh, trỏ tới `estate.ts` và ca xác nhận. Không dùng phân tích ngữ nghĩa bên ngoài; một số tệp GDScript/SQL không được lập chỉ mục.
- Chưa kiểm thao tác trực tiếp trên Godot/Web, WebGL2, thiết bị thật; không merge hay deploy. Bước sau: khi có đường chạy hợp lệ, kiểm bản map đang phát hành riêng với các ca dispatcher.

## Điểm cần kiểm riêng

- Sau khi sửa Chuồng trước, một lượt qua engine có thể sắp xếp lại hàng Ao/Chuồng; không kết luận bản lưu từng byte hay thứ tự hàng giữ nguyên. Kiểm theo cùng ô/vật liệu và cùng công việc sau chuẩn hóa.
- GP-14 mô tả công trình đổi từ đổ nát sang nguyên vẹn; cảnh map low-poly hiện dựng Nhà/Chuồng từ mô hình cố định (`prototypes/vac-low-poly/farm.gd`, `_make_farm`). Đề xuất đối chiếu trước/sau trên bản map thật trước khi lập việc nối trạng thái vào hình ảnh. Bản vá này không đổi asset hoặc nhận định về render.
