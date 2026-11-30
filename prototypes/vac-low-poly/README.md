# Mẫu Godot low-poly của VAC

Mở bằng Godot 4.7.2. Chạy lệnh từ thư mục gốc repo:

```sh
godot --path prototypes/vac-low-poly --resolution 1280x720
```

Thử chọn **Vườn**, **Ao** và **Chuồng** ở HUD để kiểm nhãn và dấu tương ứng trên cảnh. Mẫu dùng hình học 3D và vật liệu tại chỗ. Kích thước mô hình dùng riêng cho cảnh mẫu. [Hướng nghệ thuật và phạm vi chuyển đổi](../../docs/05_ART_AUDIO.md#ar-60--chuyển-hệ-đồ-họa-low-poly-theo-từng-lớp).

Để chạy kiểm tra bố cục và lưu PNG vào một thư mục có sẵn:

```sh
shots="$(mktemp -d)"
for size in 1280x720 844x390; do
    VAC_ART_SHOTS="$shots" godot --log-file "$shots/$size.log" \
        --path prototypes/vac-low-poly --resolution "$size" --script qa/check_scene.gd
done
```

[Mục tiêu hình ảnh](../../docs/art/vac-low-poly-concept.png) được dựng bằng imagegen từ ba ảnh tham chiếu của PO. Prompt lấy bố cục và độ rõ của ô trồng từ ảnh 1, mặt khối và ánh sáng từ ảnh 2, cạnh vát và bóng mềm từ ảnh 3, rồi dựng lại thành một nông trại Việt có ruộng lúa, ao sen, chuồng tre, nhà ngói và người đội nón lá.

Cảnh P2 sau khi tăng chi tiết có 28.332 tam giác hình học so với 9.500 ở bản mẫu trước. Số đếm gồm hình học của các lô `MultiMesh` trong cảnh, chưa tính vòng chọn. Góc camera và lựa chọn ba vùng giữ nguyên.

| Cỡ cửa sổ | Bản tăng chi tiết | Bản mẫu trước |
|---|---|---|
| 1280×720 | [Vườn](../../docs/screenshots/p2-vac-chi-tiet-1280x720.png) | [Vườn](../../docs/screenshots/vac-low-poly-1280x720.png) |
| 844×390 | [Ao](../../docs/screenshots/p2-vac-chi-tiet-844x390.png) | [Ao](../../docs/screenshots/vac-low-poly-844x390.png) |
