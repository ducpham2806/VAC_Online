# ADR-003 · Một nguồn dữ liệu thực thể

**Trạng thái:** Chấp nhận (QD-20, 10/11/2026). **Áp vào:** `docs/04_KY_THUAT.md` KY-20.

## Tiến độ ngày 12/12/2026

PO đã duyệt QD-45 sau [đối chiếu](../qa/ADR-003-DOI-CHIEU-2026-12-12.md). Đã thực hiện bước 2 và 3 cho catalog và công thức. Các bảng khác như nhiệm vụ vẫn giữ nguồn riêng. Không thay đổi dữ liệu trên DB thật.

## Cập nhật catalog

1. Mở [catalog.csv](../../data/catalog.csv) và [recipes.csv](../../data/recipes.csv) ở dạng UTF-8, dùng dấu phẩy và giữ nguyên ID. Một hàng trên một dòng, bao chuỗi có dấu phẩy bằng nháy kép và viết hai nháy kép để biểu diễn một nháy. Thứ tự dòng quyết định thứ tự trong game.
2. Sau `npm ci`, chạy `npm run data:gen` tại gốc. Kiểm thay đổi ở [bảng tóm tắt](../generated/catalog.md), TypeScript và hai seed. `npm run seed:catalog` sinh thêm seed nhiệm vụ. Các lệnh này chỉ ghi tệp.
3. Chạy `npm run data:check` để phát hiện tệp thiếu hoặc cũ mà không ghi đè, `npm run audit:catalog` để đối chiếu, rồi typecheck và test. Commit CSV cùng đầu ra. Bước đối chiếu cần Python 3.10 trở lên.
4. `masterData.ts` và `seasons.ts` xuất lại dữ liệu cho client và engine. Không sửa tay tệp sinh. Hai tệp SQL giữ nguyên định dạng để so được với bản trước. Khi triển khai riêng, seed chỉ upsert nên không tự dọn hàng bị xóa khỏi CSV.

### Quy ước trường

- `Entity_Category` là loại thực thể, `Category` là phân nhóm. `Region` lấy miền trước hậu tố Cross, Hybrid hoặc Recipe. `Seasons` và `Tags` phân cách bằng `|`.
- `Max_Market_Gold_2x` và `Yield_Count` để trống khi code cũ không khai báo. Bộ sinh SQL lần lượt dùng hai lần giá bán gốc và 1. Hai Homestay giữ trần SQL 1.300 và 3.200. Số 0 là giá trị thực.
- `Energy_Restore_Or_Cost` là số nguyên có dấu. `Notes` là mô tả hiển thị. `Design_Notes`, `Effect_Notes` giữ thông tin biên tập cũ, `Stealable_Max_Per_Batch` chưa nối vào luật. Đã bỏ ba cột lợi nhuận và GPM tính sẵn.
- `Input_Ingredients` là chữ hiển thị. Mỗi món có `Machine_ID` phải có nguyên liệu trong recipes.csv, mỗi cặp sản phẩm và nguyên liệu xuất hiện đúng một lần, số lượng nguyên dương.

## Bối cảnh
- **Ba nguồn tại thời điểm lập ADR:** cùng thông số nằm ở `src/data/masterData.ts` (166 mục), `data/catalog.csv` (146 dòng, 43 giá trị lệch) và seed SQL. Tài liệu cũ còn chép số lần thứ tư.
- **Hướng mới cần thêm cột** (`seasons`, công cụ, mùa ra quả). Nếu sửa 3 nơi thì sẽ lệch tiếp.

## Quyết định
1. **Nguồn chuẩn:** thư mục `data/`, mỗi bảng một file CSV (`catalog.csv`, sau này `recipes.csv`, `npcs.csv`, `quests.csv`…). CSV là định dạng PO sửa được bằng Excel/Sheets.
2. **Script `npm run data:gen`** đọc `data/*.csv`, kiểm kiểu và ràng buộc, rồi sinh:
   - `src/data/generated/*.ts` (type chặt, không `any`);
   - `supabase/seed/*.sql` (chỉ upsert);
   - `docs/generated/*.md` (bảng tóm tắt để tài liệu dẫn link, không chép số).
   File sinh có dòng đầu "SINH TỰ ĐỘNG — không sửa tay"; CI chạy lại script và báo nếu khác.
3. **Chuyển dần**, không đổi ID thực thể nào (`docs/04_KY_THUAT.md` KY-31):
   - **Bước 1 (P0-3, đã làm):** thêm cột `Seasons` vào CSV và `src/data/seasons.ts`; test khóa hai nơi phải khớp.
   - **Bước 2 (P1):**
     - gộp 43 giá trị lệch: lấy số trong code làm chuẩn, PO duyệt theo bảng so sánh;
     - thêm 20 dòng `MAC_`/`FASH_` còn thiếu vào CSV;
     - viết `data:gen`, cho `masterData.ts` đọc từ file sinh.
   - **Bước 3:** bỏ các cột tính sẵn trong CSV (lợi nhuận, GPM). Các cột này sai sau luật nhiều lứa; script balance tính lại khi cần.

## Hệ quả
- Đổi một con số chỉ sửa 1 ô CSV, rồi chạy `data:gen` và test.
- `/vac-propagate-change` rút gọn còn: CSV → `data:gen` → test → ghi QD nếu là quyết định kinh tế.
