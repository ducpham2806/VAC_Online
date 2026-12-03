# AR-60 · Gộp các mẫu 3D VAC P2 · 03/12/2026

Mục tiêu: mang phần đã nghiệm thu về main. Gộp asset và công cụ kiểm riêng, không nối asset vào runtime và không thay P1, gameplay, kinh tế, DB, build Web hoặc cấu hình deploy.

| Phần đã kiểm | Nguồn GitHub | Phiếu nghiệm thu |
|---|---|---|
| Đầu Điền chủ | #24 · f09378e | [GLB và kiểm](P2-FARMER-HEAD.md) |
| Ống quần Điền chủ | #25 · 0bc22e8 | [GLB và kiểm](P2-FARMER-TROUSER-LEG.md) |
| Ống tay áo Điền chủ | #26 · 69247e7 | [GLB và kiểm](P2-FARMER-WORK-SLEEVE-3D.md) |
| Hũ đất miệng rộng | 8280f4e | [GLB và kiểm](P2-KITCHEN-EARTHENWARE-JAR.md) |
| Khung gỗ đỡ mái Bếp Củi | 90bb030 | [GLB và kiểm](P2-KITCHEN-ROOF-FRAME.md) |

Gói 28 đầu ra (1a4382c) và Asset Canvas #20 đã có nội dung trên main nền `55daae8`; không chép lại. Các phiếu riêng được giữ nguyên; xung đột nhật ký giải bằng một mục tổng hợp và giữ nguyên thân mục đã lưu trữ. Cảnh chỉnh riêng không thay startup hoặc `farm.tscn`. Không suy từ kiểm nhập GLB hoặc ảnh studio thành nghiệm thu WebGL2 hay thiết bị thật.

- Lấy thêm đúng hai ca hồi quy quà bị ghét qua nửa đêm từ `9341dad` (fixture giả, không đổi luật), và [ảnh kiểm Cá Rô desktop lịch sử](../screenshots/vac-p2-ca-ro-20261130/README.md) từ `5388df8`.
- Giữ nhánh cũ để truy vết, không ghi đè main: `247743b` và `202094e` có migration trùng số với bản mới; `96b580c` đã có tương đương; `d370540`, `215f5a1`, `5709d0a` là bàn giao/đề xuất đã được thay thế. Không chạy migration trên dữ liệu thật.
