# Mẫu Godot low-poly của VAC

## Chạy P2 có thu trứng

Chạy `npm ci` một lần trong repo, rồi mở từ thư mục gốc bằng Godot 4.7.2. Dùng biến `GODOT_BIN` nếu Godot chưa có trong PATH.

```sh
bash prototypes/vac-p2-godot/Godot-Thu-Trung-Hai-O/run-local.sh --farm --resolution 1280x720
```

Bấm **Chuồng** hoặc bấm công trình trên map. Ô 1 có trứng, ô 2 đang chờ. Dùng **Về nông trại** để quay lại map vuông. Vào Chuồng lần nữa sẽ đọc kho và lịch lứa từ cùng phiên dispatcher. Dữ liệu thử tồn tại trong phiên chạy launcher.

Để kiểm toàn tuyến ở hai cỡ cửa sổ, chạy lệnh trên với `--script res://farm/integration/check_farm_coop.gd` và đổi `--resolution` giữa `1280x720` và `844x390`. Đặt `VAC_P2_EGGS_SHOTS` bằng thư mục có sẵn để lưu ảnh.

| Cỡ | Map vuông | Trong khu Chuồng |
|---|---|---|
| 1280×720 | [Toàn cảnh](../../docs/screenshots/p2-vac-map-vuong-1280x720.png) | [Thu ô 1](../../docs/screenshots/p2-vac-chuong-1280x720.png) |
| 844×390 | [Toàn cảnh](../../docs/screenshots/p2-vac-map-vuong-844x390.png) | [Thu ô 1](../../docs/screenshots/p2-vac-chuong-844x390.png) |

## Mở cảnh bản đồ riêng

```sh
godot --path prototypes/vac-low-poly --resolution 1280x720
```

Ở cảnh bản đồ riêng, các nút đổi vùng để xem bố cục. [Hướng nghệ thuật và phạm vi chuyển đổi](../../docs/05_ART_AUDIO.md#ar-60--chuyển-hệ-đồ-họa-low-poly-theo-từng-lớp).

Để chạy kiểm tra bố cục và lưu PNG vào một thư mục có sẵn:

```sh
shots="$(mktemp -d)"
for size in 1280x720 844x390; do
    VAC_ART_SHOTS="$shots" godot --log-file "$shots/$size.log" \
        --path prototypes/vac-low-poly --resolution "$size" --script qa/check_scene.gd
done
```

[Mục tiêu hình ảnh](../../docs/art/vac-low-poly-concept.png) được dựng bằng imagegen từ ba ảnh tham chiếu của PO. Prompt lấy bố cục và độ rõ của ô trồng từ ảnh 1, mặt khối và ánh sáng từ ảnh 2, cạnh vát và bóng mềm từ ảnh 3, rồi dựng lại thành một nông trại Việt có ruộng lúa, ao sen, chuồng tre, nhà ngói và người đội nón lá.

Bản đối chiếu trước khi chuyển sang mặt bằng vuông có 28.332 tam giác hình học so với 9.500 ở bản mẫu đầu. Số đếm gồm hình học của các lô `MultiMesh` trong cảnh, chưa tính vòng chọn.

| Cỡ cửa sổ | Bản tăng chi tiết | Bản mẫu trước |
|---|---|---|
| 1280×720 | [Vườn](../../docs/screenshots/p2-vac-chi-tiet-1280x720.png) | [Vườn](../../docs/screenshots/vac-low-poly-1280x720.png) |
| 844×390 | [Ao](../../docs/screenshots/p2-vac-chi-tiet-844x390.png) | [Ao](../../docs/screenshots/vac-low-poly-844x390.png) |
