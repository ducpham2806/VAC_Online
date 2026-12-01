# Hồi quy bán thẳng qua Bảng Việc P2

**LT-02 · MoonCat · 01/12/2026**. Chỉ bổ sung kiểm thử hồ sơ giả; không đổi luật, giá, giao diện, asset, P1 hay DB.

- Tái hiện: `./node_modules/.bin/vitest run --no-cache prototypes/p2-retail-dispatch.test.ts`.
- Dùng `createFarmSession` thật. Lấy việc bán từ `GET /work`, gửi cùng mã qua `POST /work/run` khi kho còn hai đơn vị. Mỗi lần hợp lệ trừ đúng một lúa, cộng đúng số vàng niêm yết. Khi hết lúa, việc biến mất; gửi lại mã cũ bị từ chối, không thay đổi hồ sơ, kể cả sau nạp lại.
- Đây là kiểm thử dispatcher trong tiến trình, không phải HTTP qua socket, nhấp chuột Godot, ảnh hay kiểm trên điện thoại. Hai lệnh giống nhau vẫn là hai lượt bán hợp lệ nếu còn hàng; không thiết lập hợp đồng chống gửi trùng theo ID yêu cầu.

## Sai lệch dữ liệu quan sát được

`CROP_01` trong [CSV](../../data/catalog.csv) ghi giá bán cơ bản/trần chợ **2/4**, trong khi [GAME_CATALOG](../../src/data/masterData.ts) và [SQL seed](../../supabase/seed/master_catalog_seed.sql) ghi **4/8**; ví dụ KT-14 cũng dùng giá lúa 4. Đối chứng dispatcher ghi **+4 vàng cho một lúa**, khớp nhãn Bảng Việc. Mở riêng việc đối chiếu khi xử lý ADR-003 theo KY-20: nếu lấy CSV làm nguồn ngay, bán thẳng và các hệ thống đọc giá danh mục có thể đổi số vàng. KY-20 xác định GAME_CATALOG là nguồn chuẩn hiện tại, do đó ca hồi quy đọc giá ở đó. Không đồng bộ nguồn hoặc thay quy tắc kinh tế trong lượt này.
