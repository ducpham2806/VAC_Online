# Bản thử Godot P2 VAC Online

Các cảnh rời này giữ nguyên P1, luật, economy và server. Chúng không được Web/Godot P1 import và không phải feature flags hay bằng chứng nghiệm thu người dùng. Cài Godot 4.7.2, mở `project.godot` của từng thư mục để xem. Bộ chạy TypeScript ở `prototypes/p2-*.test.ts`; khi kiểm cả bộ dùng môi trường theo `vitest.config.ts` (JSDOM). Các mốc fixture máy chỉ là QA cục bộ.

| Cảnh thử rời | Lượt đã kiểm |
|---|---|
| [Godot-Bang-Bo-Ao](Godot-Bang-Bo-Ao/project.godot) | owr0700next |
| [Godot-The-Sot-HTX](Godot-The-Sot-HTX/project.godot) | owr0800next |
| [Godot-Dau-Ro-Trung](Godot-Dau-Ro-Trung/project.godot) | owr0900next |
| [Godot-So-Gia-Pha-II](Godot-So-Gia-Pha-II/project.godot) | owr1000next |
| [Godot-Mua-Nhe](Godot-Mua-Nhe/project.godot) | owr1100next |
| [Godot-Gon-Mat-Ao](Godot-Gon-Mat-Ao/project.godot) | owr1200next |
| [Godot-Manh-Go-Don-Goc-Cay](Godot-Manh-Go-Don-Goc-Cay/project.godot) | owr1600 |
| [Godot-The-Gio-Gat](Godot-The-Gio-Gat/project.godot) | owrm0725 |
| [Godot-Moc-Dat-Khai-Hoang](Godot-Moc-Dat-Khai-Hoang/project.godot) | owrm0743 |
| [Godot-Anh-Hoang-Kim](Godot-Anh-Hoang-Kim/project.godot) | owrm0902 |
| [Godot-Dom-Dom](Godot-Dom-Dom/project.godot) | owrm1107 |
| [Godot-Khoai-Lang-Field](Godot-Khoai-Lang-Field/project.godot) | owrm1149 |
| [Godot-Giot-Tuoi](Godot-Giot-Tuoi/project.godot) | owrm1156 |
| [Godot-Bot-Ca-Noi](Godot-Bot-Ca-Noi/project.godot) | owrm1214 |
| [Godot-Khung-Chuyen-Vu](Godot-Khung-Chuyen-Vu/project.godot) | owrm1239 |
| [Godot-Hat-Lua-Gat](Godot-Hat-Lua-Gat/project.godot) | owrm1332 |
| [Godot-Bui-Hat-Khi-Gieo](Godot-Bui-Hat-Khi-Gieo/project.godot) | owrm1354 |
| [Godot-Giot-Nuoc-Thu-Ca](Godot-Giot-Nuoc-Thu-Ca/project.godot) | owrm1521 |
| [Godot-Bui-Da-Sua-Gieng](Godot-Bui-Da-Sua-Gieng/project.godot) | owrm1534 |
| [Godot-Hoi-Bep-Cui](Godot-Hoi-Bep-Cui/project.godot) | owrm1623 |
| [Godot-Qua-Hang-Xom](Godot-Qua-Hang-Xom/project.godot) | owrm1656 |
| [Godot-Dau-Phieu-HTX](Godot-Dau-Phieu-HTX/project.godot) | owrm1723 |

## Bổ sung bàn giao 30/11

| Cảnh thử rời | Phạm vi |
|---|---|
| [Godot-Ao-Day-Khong-Phai-Da-Vet](Godot-Ao-Day-Khong-Phai-Da-Vet/project.godot) | Fixture P2 tách rời |
| [Godot-Bep-Nhan-Tiep](Godot-Bep-Nhan-Tiep/project.godot) | Fixture P2 tách rời |
| [Godot-Bien-Nhan-Ban-Nhanh](Godot-Bien-Nhan-Ban-Nhanh/project.godot) | Fixture P2 tách rời |
| [Godot-CROP-N01](Godot-CROP-N01/project.godot) | Bản nháp cây, không nhập vào atlas đang dùng |
| [Godot-Chuyen-Hai-Tim](Godot-Chuyen-Hai-Tim/project.godot) | Fixture P2 tách rời |
| [Godot-Com-Trang-Hoi-Luc](Godot-Com-Trang-Hoi-Luc/project.godot) | Fixture P2 tách rời |
| [Godot-Giong-Het-Mua](Godot-Giong-Het-Mua/project.godot) | Fixture P2 tách rời |
| [Godot-Giot-Tuoi-Mot-Lo](Godot-Giot-Tuoi-Mot-Lo/project.godot) | Fixture P2 tách rời |
| [Godot-HTX-Cho-Sang-Dong](Godot-HTX-Cho-Sang-Dong/project.godot) | Fixture P2 tách rời |
| [Godot-HTX-Hai-Moc](Godot-HTX-Hai-Moc/project.godot) | Fixture P2 tách rời |
| [Godot-HTX-Hai-O-Cung-Han](Godot-HTX-Hai-O-Cung-Han/project.godot) | Fixture P2 tách rời |
| [Godot-HTX-Khoa-Dot](Godot-HTX-Khoa-Dot/project.godot) | Fixture P2 tách rời |
| [Godot-HTX-Mia-Het-Mua](Godot-HTX-Mia-Het-Mua/project.godot) | Fixture P2 tách rời |
| [Godot-HTX-Qua-Mua](Godot-HTX-Qua-Mua/project.godot) | Fixture P2 tách rời |
| [Godot-HTX-Sau-Bien-Nhan](Godot-HTX-Sau-Bien-Nhan/project.godot) | Fixture P2 tách rời |
| [Godot-HTX-Tao-Don-Qua-Mua](Godot-HTX-Tao-Don-Qua-Mua/project.godot) | Fixture P2 tách rời |
| [Godot-Hen-Don-HTX](Godot-Hen-Don-HTX/project.godot) | Fixture P2 tách rời |
| [Godot-Thu-Trung-Dung-O](Godot-Thu-Trung-Dung-O/project.godot) | Fixture P2 tách rời |
| [Godot-Thu-Trung-Hai-O](Godot-Thu-Trung-Hai-O/project.godot) | Fixture P2 tách rời |
| [Godot-Xo-Bun-Cuoi](Godot-Xo-Bun-Cuoi/project.godot) | Fixture P2 tách rời |

## Giao phiếu HTX trên P2 cục bộ

Từ thư mục gốc, chạy `npm ci` và lệnh dưới đây. Nếu Godot chưa có trong PATH, đặt `GODOT_BIN` thành đường dẫn tới Godot 4.7.2.

```bash
bash prototypes/vac-p2-godot/Godot-Dau-Phieu-HTX/run-local.sh
```

Hồ sơ mẫu đủ lúa giao ô 1 và thiếu rau muống ở ô 2. Bấm **Giao phiếu** ở ô 2 để thấy từ chối, sau đó giao ô 1. Dấu thuộc phiếu vừa giao, còn bảng hiển thị phiếu thay thế. **Đóng bảng** rồi **Mở bảng HTX** để đọc lại từ máy chủ thử. Trạng thái tồn tại trong phiên chạy launcher. Hai ca thử dùng cùng dispatcher TypeScript và dữ liệu giả trong bộ nhớ.

Để chạy kịch bản và lưu ảnh render, đặt `VAC_P2_HTX_SHOTS` thành thư mục ảnh có sẵn, rồi thêm `--resolution 1280x720 --script res://qa/check_live.gd` vào lệnh trên. Lặp lại với `844x390`. `Preview.tscn` vẫn mở được riêng để phát lại fixture trước đây.

## Thu trứng Gà Ri trên P2 cục bộ

Sau `npm ci`, chạy lệnh sau từ thư mục gốc với Godot 4.7.2 trong PATH. Có thể đặt `GODOT_BIN` thành đường dẫn tới chương trình Godot.

```bash
bash prototypes/vac-p2-godot/Godot-Thu-Trung-Hai-O/run-local.sh
```

Launcher mặc định mở cảnh low-poly theo AR-01. Hồ sơ thử mở với ô 1 đủ lứa, ô 2 chưa đủ. Nhìn trứng trong tổ và nhãn từng ô để biết lúc có thể thu. Thử thu ô 2 trước, rồi bấm **Tới mốc cả hai ô đủ lứa** để dịch đồng hồ của hồ sơ thử tới mốc do engine tính. Thu một ô, đóng mở chuồng và kiểm kho, số lứa và lịch tiếp theo của từng ô. Trạng thái tồn tại trong phiên chạy launcher.

Để chạy bài kiểm và lưu ảnh, đặt `VAC_P2_EGGS_SHOTS` thành thư mục ảnh có sẵn. Thêm `--resolution 1280x720 --script res://qa/check_live.gd -- --low-poly` vào lệnh trên và lặp lại với `844x390`. Bỏ `-- --low-poly` để kiểm giao diện pixel dùng cùng dispatcher. Mở `res://Live.tscn` bằng launcher để đối chiếu bản pixel hoặc `Preview.tscn` để phát lại fixture.

Bản thử tăng chi tiết có 14.292 tam giác so với 4.652 ở bản đầu. Số đếm là tổng số mặt tam giác của các mesh trong cảnh, gồm trứng ở cả hai tổ. Bảng ảnh dùng cùng camera và cùng mốc trong kịch bản.

| Cỡ cửa sổ | Bản đầu | Bản tăng chi tiết |
|---|---|---|
| 1280×720 | [Thu ô 1](../../docs/screenshots/p2-ga-ri-low-poly-1280x720.png) | [Thu ô 1](../../docs/screenshots/p2-ga-ri-chi-tiet-1280x720.png) |
| 844×390 | [Thu ô 2](../../docs/screenshots/p2-ga-ri-low-poly-844x390.png) | [Thu ô 2](../../docs/screenshots/p2-ga-ri-chi-tiet-844x390.png) |

## Chạy kiểm tra Godot cục bộ
Dùng bản sao của dự án con để cache QA không vào Git. Chạy `godot --headless --path <bản-sao> --editor --import` rồi dùng `--script res://qa/check.gd` hoặc `check_scene.gd` theo tên tệp có sẵn. Với bài kiểm đường dựng ảnh SVG, đặt `VAC_ART_QA_DIR` thành một thư mục tạm ghi được. Với Khung Chuyển Vụ, đặt `VAC_STAGE_JSON` thành đường dẫn tuyệt đối đến `fixtures/ruong-moc-khung.json` trong dự án con. Đây là fixture dispatcher, không phải dữ liệu máy chủ.
