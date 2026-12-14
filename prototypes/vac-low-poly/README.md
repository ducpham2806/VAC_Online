# Mẫu Godot low-poly của VAC

[Ảnh và kiểm tra vật liệu, công trình, dáng đi](../../docs/qa/P2-HARVEST-2026-12-14.md). Bật giảm chuyển động để giữ người nông dân đứng yên.

## Chạy P2 cục bộ

Kéo nền để di chuyển, dùng con lăn, chụm hai ngón hoặc nút + và − để thu phóng. Nút **1×** trở về toàn cảnh. Bấm **Mua đất** trên viền đứt để xem lô tiếp theo. Đọc giá và thể lực trước khi xác nhận. Chạm ô mới để chọn việc. [Ảnh và kiểm thử](../../docs/qa/P2-VALLEY-2026-12-14.md).

Chạy `npm ci` một lần trong repo, rồi mở từ thư mục gốc bằng Godot 4.7.2. Dùng biến `GODOT_BIN` nếu Godot chưa có trong PATH.

```sh
bash prototypes/vac-p2-godot/Godot-Thu-Trung-Hai-O/run-local.sh --farm --resolution 1280x720
```

- Bấm **Vườn** hoặc bấm ruộng để mở hai ô lúa. Ô 1 đã chín, ô 2 đang lớn. Thu xong, ô hiện đất trống. Nút **Tới mốc lúa chín** chỉ dịch đồng hồ của hồ sơ thử.
- Trên hồ sơ Điền trang, vào **Việc**, gieo Ngô Nếp hoặc Cải Xanh ở ô đất ngoài hai ô lúa. Mở **Vườn → Ngô và Cải**. Số ô trùng với Việc. Dùng **Luống tiếp** nếu có hơn hai luống. Bấm **Tới mốc kế tiếp (thử)** đến khi cây chín, thu từng ô rồi xem Kho. [Ảnh kiểm Vườn và Chuồng](../../docs/qa/P2-LUONG-GA-RI-2026-12-13.md).
- Bấm **Ao** hoặc mặt ao để mở ba ô Cá Rô Đồng. Lúc mới mở, ô 1 đủ lứa, ô 2 đang chờ và ô 3 chưa thả. Thử thu sớm ở ô 2, sau đó thu ô 1 để xem lượng cá vào kho và bùn ao. Nút **Tới mốc cá đủ lứa** chỉ dịch đồng hồ của hồ sơ thử.
- Bấm **Chuồng** hoặc công trình để mở hai ô Gà Ri. Ô đã thả hiện gà, ổ có trứng khi đủ lứa. Chạm thẳng công trình kế tiếp hoặc **Đóng** để thu bảng. Nhà mái cam mở Kho, giếng mở Việc. [Ảnh và cách tạo hồ sơ mẫu](../../docs/qa/P2-LAND-2026-12-14.md).
- Bấm **HTX** hoặc quầy trên map. Phiếu đọc hàng đã thu từ Vườn, Ao và Chuồng. Để thử phiếu lúa, thu cả hai ô Vườn rồi quay lại HTX giao. Giao thành công trừ đúng số hàng, trả thưởng và thay phiếu.
- **Chương 2 thử riêng**. Từ thư mục gốc, chạy `VAC_P2_WORK_FIXTURE=chapter2 bash prototypes/vac-p2-godot/Godot-Thu-Trung-Hai-O/run-local.sh --farm` hoặc xuất Web vào thư mục riêng bằng `VAC_P2_WORK_FIXTURE=chapter2 bash prototypes/vac-p2-godot/Godot-Thu-Trung-Hai-O/build-web.sh /tmp/vac-p2-ch2`. Vào **Việc → Gia Phả**. [Cách chơi và nhận thưởng](../../docs/qa/P2-CHUONG-2-2026-12-13.md). Không đặt biến này khi xuất bản thường.
- Để giữ Chương 2 qua lần khởi động lại server cục bộ, đặt thêm `VAC_P2_CHAPTER2_SAVE` trỏ tới tệp JSON riêng ngoài repo. Dùng một tiến trình cho mỗi tệp. Không đặt biến thì chỉ lưu trong phiên. [Kiểm khởi động lại và nhận đồng thời](../../docs/qa/P2-SERVER-CH2-2026-12-13.md).
- Bấm **Kho** trên map để xem lúa, Rau Muống, Ngô Nếp, Hành Lá, Cải Xanh, cá, trứng, Cơm Trắng, Canh Cải Cá Rô và vàng sau khi thu hoạch, giao hoặc nấu. Mỗi lần mở sẽ đọc số dư mới từ dispatcher.
- Bấm **Bếp Củi** hoặc công trình Bếp trên map. Thu lúa ở Vườn rồi chọn **Nấu Cơm Trắng**. **Tới mốc nấu xong (thử)** đưa đồng hồ hồ sơ đến đúng mốc engine trả về. Bấm **Nhận cơm** để đưa món vào Kho. Bếp đã được sửa trong hồ sơ thử.
- Mở **Kho**, chọn **Ăn Cơm Trắng** và đọc lượng hồi. Hồ sơ mặc định bắt đầu sau một lượt dọn gốc cây qua engine. Khởi động với `VAC_P2_EAT_FIXTURE=full` để thử giữ món khi thể lực đầy.

Mở **Việc** trên map, chọn nhóm rồi chọn thao tác. Bảng có Vườn, Ao và Chuồng, Điền trang, HTX, Bếp, Dân làng, Gia Phả và Đồng hồ thử. Với sửa và khai hoang, đọc chi phí rồi bấm xác nhận.

Để thử hết trong một phiên, dùng lệnh dưới đây từ thư mục gốc. Hồ sơ này bắt đầu với các hạng mục chưa sửa, cấp mở Canh và đủ nguồn lực để kiểm các nhánh chi phí. Lượt bón bùn trong hồ sơ này dùng kết quả ngẫu nhiên cố định để có ca Hoàng Kim. Luật xử lý vẫn là luật của engine.

```sh
VAC_P2_WORK_FIXTURE=estate bash prototypes/vac-p2-godot/Godot-Thu-Trung-Hai-O/run-local.sh --farm --resolution 1280x720
```

Thêm `--script res://farm/integration/check_farm_bundle.gd` vào lệnh trên để chạy ca xuyên suốt, có ảnh và kết quả trong [phiếu nghiệm thu gói](../../docs/qa/P2-GOI-MAP-2026-11-30.md).

Để kiểm toàn tuyến ở hai cỡ cửa sổ, chạy lệnh trên với `--script res://farm/integration/check_farm_eat.gd` cho ăn cơm, `--script res://farm/integration/check_farm_kitchen.gd` cho Bếp, `--script res://farm/integration/check_farm_inventory.gd` cho Kho, `--script res://farm/integration/check_farm_htx.gd` cho HTX, `--script res://farm/integration/check_farm_garden.gd` cho Vườn, `--script res://farm/integration/check_farm_pond.gd` cho Ao hoặc `--script res://farm/integration/check_farm_coop.gd` cho Chuồng và đổi `--resolution` giữa `1280x720` và `844x390`. Đặt `VAC_P2_EGGS_SHOTS` bằng thư mục có sẵn để lưu ảnh.

| Cỡ | Map vuông | Trong khu Chuồng | Trong khu Ao | Trong khu Vườn | Bảng HTX |
|---|---|---|---|---|---|
| 1280×720 | [Toàn cảnh](../../docs/screenshots/p2-vac-map-vuong-1280x720.png) | [Thu ô 1](../../docs/screenshots/p2-vac-chuong-1280x720.png) | [Thu cá ô 1](../../docs/screenshots/p2-vac-ao-ca-ro-dong-1280x720.png) | [Thu lúa ô 1](../../docs/screenshots/p2-vac-vuon-lua-1280x720.png) | [Đã giao phiếu](../../docs/screenshots/p2-vac-htx-1280x720.png) |
| 844×390 | [Toàn cảnh](../../docs/screenshots/p2-vac-map-vuong-844x390.png) | [Thu ô 1](../../docs/screenshots/p2-vac-chuong-844x390.png) | [Thu cá ô 1](../../docs/screenshots/p2-vac-ao-ca-ro-dong-844x390.png) | [Thu lúa ô 1](../../docs/screenshots/p2-vac-vuon-lua-844x390.png) | [Đã giao phiếu](../../docs/screenshots/p2-vac-htx-844x390.png) |

[Phiếu nghiệm thu ăn Cơm Trắng](../../docs/qa/P2-AN-COM-2026-11-30.md) · [Phiếu nghiệm thu Bếp Củi](../../docs/qa/P2-BEP-CUI-2026-11-30.md) · [Phiếu nghiệm thu Kho](../../docs/qa/P2-KHO-MAP-2026-11-30.md) · [Map có quầy HTX](../../docs/screenshots/p2-vac-htx-map-1280x720.png) · [Phiếu nghiệm thu HTX](../../docs/qa/P2-HTX-MAP-2026-11-30.md)

## Mô hình 3D trong Bếp, Vườn và Ao

Nồi Đất, Bát Cơm, lúa đang lớn, lúa chín và Cá Rô Đồng dùng GLB theo QD-98/AR-60. Mã nguồn Blender nằm trong thư mục [art](art/). [Bếp 3D](art/KitchenSet.tscn) dùng chung trên bản đồ và trong phòng. Chạy qua launcher để gom các GLB và atlas hơi nước từ mẫu Hơi Bếp Củi. Khi nấu, bật **Giảm chuyển động** để dừng nắp và hơi. Khi chín, mẹt hiện đúng một bát. Với Canh Cải Cá Rô Đồng, khám phá và nấu ở **Việc**, rồi mở **Bếp Củi** và chọn **Nhận canh** khi chín. Gặt ô lúa đưa riêng ô đó về đất trống. Cá dùng chung một mô hình ở ba ô Ao và đổi cỡ ở mốc thu.

Để kiểm nhập GLB, số bề mặt, bounds và điểm neo, chạy từ gốc repo:

```sh
project=prototypes/vac-p2-godot/Godot-Thu-Trung-Hai-O
stage=$(mktemp -d)
trap 'rm -rf "$stage"' EXIT
bash "$project/stage.sh" "$stage" --farm
"${GODOT_BIN:-godot}" --headless --path "$stage" --editor --import
"${GODOT_BIN:-godot}" --headless --path "$stage" --script res://qa/check_imported_models.gd
```

Launcher với `--farm --headless --script` chạy được các ca `res://farm/integration/check_farm_kitchen_reentry.gd`, `check_farm_inventory_lifecycle.gd` và `check_farm_pond_models.gd` cùng thư mục, dùng hồ sơ mặc định. Tín hiệu headless kiểm trạng thái qua dispatcher loopback. Ảnh render và thao tác thật cần kiểm riêng.

## Xuất Web cho Vercel Preview

Từ gốc repo đã cài dependency, kiểm `godot --version` đúng 4.7.2.stable. Tải `Godot_v4.7.2-stable_export_templates.tpz` và `SHA512-SUMS.txt` từ [bản phát hành Godot chính thức](https://github.com/godotengine/godot-builds/releases/tag/4.7.2-stable) vào cùng thư mục. Đặt `download_dir` thành đường dẫn tuyệt đối tới thư mục đó. Chạy trong Bash:

```bash
set -eu -o pipefail
tpz=Godot_v4.7.2-stable_export_templates.tpz
(cd "$download_dir" && awk -v f="$tpz" '$2 == f { print; n++ } END { if (n != 1) exit 1 }' SHA512-SUMS.txt | sha512sum --check --strict)

run_dir=$(mktemp -d)
export XDG_DATA_HOME="$run_dir/data" XDG_CONFIG_HOME="$run_dir/config" XDG_CACHE_HOME="$run_dir/cache"
templates="$XDG_DATA_HOME/godot/export_templates/4.7.2.stable"
mkdir -p "$templates" "$XDG_CONFIG_HOME" "$XDG_CACHE_HOME" "$run_dir/site"
unzip -j "$download_dir/$tpz" 'templates/web_nothreads_debug.zip' 'templates/web_nothreads_release.zip' -d "$templates"
bash prototypes/vac-p2-godot/Godot-Thu-Trung-Hai-O/build-web.sh "$run_dir/site"
for file in index.html index.js index.wasm index.pck p2-engine.js vercel.json; do
  test -s "$run_dir/site/$file"
done
python3 -m http.server 4173 --bind 127.0.0.1 --directory "$run_dir/site"
```

Lệnh checksum kiểm toàn bộ TPZ theo dòng có tên tệp khớp chính xác trong manifest. Mở `http://127.0.0.1:4173/` bằng Chromium có WebGL2 ở 1280×720 và 844×390. Kiểm tài nguyên JS/Wasm/PCK tải thành công, ghi lỗi console nếu có, thử thu sớm, thu ô chín một lần rồi tải lại và mở Kho để đối chiếu số lúa. Ghi kết quả từng cỡ màn và phân biệt mô phỏng chạm với máy thật.

Kiểm đủ 11 phản hồi HTTP và chạy bridge Bếp/Kho với bộ nhớ giả trong Node VM:

```sh
node prototypes/vac-p2-godot/Godot-Thu-Trung-Hai-O/qa/check-web-export.mjs "$run_dir/site"
```

Thêm `--manifest /đường/dẫn/SHA256SUMS` để đối chiếu toàn bộ tệp với bản xuất đã xác minh. Thu bằng chứng khởi động WebGL2 ở hai cỡ bằng runner Python khi có Playwright và Chromium chạy sandbox:

```sh
python3 prototypes/vac-p2-godot/Godot-Thu-Trung-Hai-O/qa/check_web_browser.py \
  "$run_dir/site" "$run_dir/browser-evidence" --source-ref "$(git rev-parse HEAD)"
```

Chỉ triển khai thư mục đích vào môi trường Preview. [Bản đã triển khai và kết quả kiểm](../../docs/qa/P2-GOI-MAP-2026-11-30.md#vercel-preview-cho-điện-thoại).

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
