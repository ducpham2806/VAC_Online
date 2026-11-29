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

## Chạy kiểm tra Godot cục bộ
Dùng bản sao của dự án con để cache QA không vào Git. Chạy `godot --headless --path <bản-sao> --editor --import` rồi dùng `--script res://qa/check.gd` hoặc `check_scene.gd` theo tên tệp có sẵn. Với bài kiểm đường dựng ảnh SVG, đặt `VAC_ART_QA_DIR` thành một thư mục tạm ghi được. Với Khung Chuyển Vụ, đặt `VAC_STAGE_JSON` thành đường dẫn tuyệt đối đến `fixtures/ruong-moc-khung.json` trong dự án con. Đây là fixture dispatcher, không phải dữ liệu máy chủ.
