# P2 · Ngô, Cải và Gà Ri 3D · 13/12/2026

[Nguồn 3424141](https://github.com/ducpham2806/VAC_Online/commit/3424141f65a0cde0fa6a8d45f66aa75f79924b7e) trên nhánh `codex/vac-plan-20261212`. Bản thử Điền trang trên máy tính. Không đổi giá, thời gian, sản lượng, luật mở khóa, bản lưu hay tuyến P1.

## Cách thử

1. Vào Việc, chọn gieo Ngô Nếp và Cải Xanh ở ô trống ngoài hai ô lúa. Mở Vườn rồi chọn **Ngô và Cải**. Nút chỉ hiện khi có ít nhất một luống tương ứng.
2. Kiểm số ô khớp với Việc, thời gian chờ và nút thu bị khóa. Nút **Tới mốc kế tiếp (thử)** dùng đồng hồ chung, có thể gặp mốc của việc khác trước khi cây chín.
3. Thu một ô. Cây ở ô kia giữ nguyên vị trí. Với ba luống trở lên, dùng **Luống tiếp** để xem từng cặp. Trang cuối có nút **Về ruộng lúa**.
4. Mở Kho rồi tải lại. Kiểm tồn và hai ô lúa. Vào Việc sửa Chuồng, thả Gà Ri, vào Chuồng và kiểm ổ trứng trước và sau khi đủ lứa.

## Phiếu nghiệm thu

| Tiêu chí | Kết quả |
|---|---|
| [Vườn](../../prototypes/vac-p2-godot/Godot-Thu-Trung-Hai-O/Garden.gd) | [Dữ liệu phiên](../../prototypes/vac-p2-godot/Godot-Thu-Trung-Hai-O/qa/farm-session.ts) lấy số ô theo thứ tự đất ở Việc, nhận diện CROP_03 và CROP_05 theo ID. Mỗi loài dùng một GLB có sẵn, thu nhỏ ở giai đoạn non. Chín theo trạng thái engine. |
| [Thu từng ô](../../prototypes/vac-low-poly/integration/check_farm_bundle.gd) | Đạt 199/199 kiểm tra mỗi cỡ. Thu qua thao tác Việc, mở lại Vườn, xác nhận số tồn sau nấu canh. Hai ô lúa vẫn tách riêng. |
| [Chuồng](../../prototypes/vac-low-poly/integration/check_farm_coop.gd) | Đạt 27/27 mỗi cỡ. Mỗi ô dùng một bản Gà Ri, ổ trứng chỉ hiện khi đủ lứa. Thu nhanh hai lần chỉ cộng một trứng. Mở lại giữ đúng lịch hai ô. |
| Đóng gói | [Script dùng chung](../../prototypes/vac-p2-godot/Godot-Thu-Trung-Hai-O/stage.sh) chép ba GLB cho cả hai chế độ. 310/310 kiểm tra mô hình, 11/11 tệp Web và kiểm SHA-256 qua máy chủ cục bộ đạt. |
| Máy thật | Chưa kiểm trên Safari iPhone và Chrome Android. Chưa triển khai. |

## Ảnh Godot

| Trạng thái | 1280×720 | 844×390 |
|---|---|---|
| Cây non | [Xem ảnh](../screenshots/p2-1280x720-luong-non-20261213.png) | [Xem ảnh](../screenshots/p2-844x390-luong-non-20261213.png) |
| Hai luống chín | [Xem ảnh](../screenshots/p2-1280x720-luong-chin-20261213.png) | [Xem ảnh](../screenshots/p2-844x390-luong-chin-20261213.png) |
| Thu một luống | [Xem ảnh](../screenshots/p2-1280x720-luong-thu-20261213.png) | [Xem ảnh](../screenshots/p2-844x390-luong-thu-20261213.png) |
| Gà Ri và lịch trứng | [Xem ảnh](../screenshots/p2-1280x720-ga-ri-20261213.png) | [Xem ảnh](../screenshots/p2-844x390-ga-ri-20261213.png) |

## Kiểm lại vòng chơi

- TypeScript, build, kiểm dữ liệu và 583/583 Vitest đạt. [Các ca Đợt 1](../../prototypes/p2-wave-one-coverage.test.ts) kiểm cây non, chín và biến mất sau thu, kể cả khi khôi phục phiên.
- Godot 4.7.2 chạy 26/26 lượt qua Vườn, Ao, Chuồng, HTX, Kho, Bếp, Điền trang, xác nhận chi phí và mở lại. Một lượt thăm dò ban đầu chưa tải được Việc. Lượt đầy đủ sau đó đạt cả hai cỡ.
- WebGL2 đạt ở hai cỡ trên Chrome máy tính. Không suy ra D1/D7, cân bằng kinh tế hay nghiệm thu thiết bị từ các hồ sơ thử.
- Kiểm riêng ba luống trên Web ở cả hai cỡ. Gieo hai Ngô và một Cải qua cầu nối Việc, tải lại, bấm chuyển trang trong Vườn. Thử thu sớm, tiến đồng hồ, thu lần lượt ở ô 3, 4 và 5. Sau tải lại còn 4 Ngô và 2 Cải trong Kho. Mở lại Vườn chỉ còn hai ô lúa.
- Chrome 158 đạt 8/8 lượt, mỗi cỡ chạy bốn luồng gồm ba luống, xác nhận sửa Bếp, vòng thu lúa và cá → giao HTX → nấu cơm → ăn → thu trứng, và Điền trang → Nồi Đất → NPC → Chương 1 → nấu canh → nhận món. Dùng chuột ở 1280×720 và mô phỏng cảm ứng ở 844×390. Một số bước chuẩn bị, công việc Điền trang và bắt đầu nấu canh gọi trực tiếp cầu nối Web. Kiểm các nút Việc trong Godot.
