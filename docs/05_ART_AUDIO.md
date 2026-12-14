# 05 · Art & âm thanh

**Sở hữu:** phong cách, palette, góc nhìn, kích thước, viền, hoạt ảnh, VFX, âm thanh, pipeline asset.
**Không chứa:** danh sách thực thể (dữ liệu), số lượng asset từng pha (`07`), bố cục màn hình (`06`).
Kiểm tự động: `/vac-asset-audit`, `npm run test:art`, `src/data/palette.test.ts`.

### AR-01 · Phong cách (QD-98, QD-99, QD-35)
- Đích hình ảnh của VAC là **low-poly 3D dạng tiểu cảnh làng quê Việt**. Mặt bằng nông trại hình vuông, cạnh thẳng. Camera trực giao, góc isometric hơi chéo, thấy hai mặt khối đất và mái. Giữ thành phần tương tác nhìn rõ ở màn ngang. Dùng nắng vàng dịu, bóng mềm, mặt khối mờ và cạnh vát nhẹ. Tông ấm lấy từ tre mật ong, ngói đất nung và giấy kem, phối xanh lá trầm. [Concept Vườn–Ao–Chuồng](art/vac-low-poly-concept.png).
- Gỗ, tre, rơm, mái ngói đất nung, ao sen. Nhân vật dáng chibi, nhìn rõ nón lá và công cụ. Dùng hình dáng khác nhau cho vật nuôi và từng giai đoạn lớn của cây.
- Giữ giấy dó, gỗ và tre trong HUD. Nền sáng chữ tối, tương phản đủ để đọc trên cả vùng nước và đất. Trạng thái chọn có cả dấu trên cảnh lẫn nhãn, bố cục và thao tác theo UI-20.
- AR-10 đến AR-31 và AR-50 mô tả chuẩn asset pixel art của bản phát hành hiện hành. Chuẩn triển khai đồ họa mới ở AR-60. Âm thanh theo AR-40.

### AR-10 · Palette (QD-07)
- **Nguồn duy nhất:** `art/palette/vac_base.gpl`, 64 màu.
  - Viền/bóng 4 màu: `#3D2314`, `#1B3B2B`, `#23192D`, `#2A180C`.
  - Còn lại: gỗ/tre/giấy, lá, nước, đất, da, đỏ/cam, vàng lúa, hồng/tím, đá, trời, trắng.
- **Cấm `#000000`.** `#FF00FF` chỉ dùng làm nền để tách.
- VFX cũng chỉ dùng 64 màu này. Các màu VFX cũ ngoài bảng (`#4DD0E1`, `#FFEB3B`, `#90E0EF`, `#D9ED92`, `#FF9F1C`) đổi sang màu gần nhất trong bảng.
- Mỗi miền có 4 màu chủ đạo, chọn từ trong bảng:
  - **Bắc:** `#7FB800`, `#C85A32`, `#5C6B73`, `#F4A7B9`.
  - **Trung:** `#F5B700`, `#5E4B56`, `#8D3B24`, `#2EC4B6`.
  - **Nam:** `#8AC926`, `#C99E67`, `#FFB703`, `#2E8B8D`.
- Màu giao diện HTML không bắt buộc theo bảng.

### AR-11 · Mùa trên bản đồ (QD-14)
- **4 bộ tile theo mùa** cho cỏ, tán cây, đường, ao, cảnh.
  - Làm bằng **đổi màu trong palette** (cùng hình, khác bảng con) để giảm khối lượng.
  - Đông của miền Bắc: cỏ úa, ao đục, cây trơ cành; không có tuyết.
- **Cây trồng:** cây đang lớn khi hết mùa vẫn thu được (GP-20), không cần hình héo. Có 1 hình "đất trống vụ sau".

### AR-20 · Lưới và kích thước
| Loại | Kích thước | Ghi chú |
|---|---|---|
| Lưới bản đồ, ô đất trồng | 32×32 | Mỗi ô trồng 1 cây (GP-11). Ô đất 168×80 kiểu cũ bỏ (QD-27) |
| Nhân vật người | 48×64 | Neo `(0,5, 0,95)` (khớp `player.ts`). NPC có tim: 56×74 (QD-85) |
| Vật nuôi | 48×48 | Neo đáy |
| Cây trồng 4 giai đoạn | khung 32×48, neo đáy | Đường ống `import_sprite.py` (hiện là 48×48, đổi khi làm lại) |
| Icon, vật phẩm, công cụ | 32×32 | |
| Công trình | bội số 32, chiều ngang 96–224 | Kích thước chính xác ghi trong manifest asset, không ghi ở đây |
| Bằng khen xuất PNG | 960×540 | |

- Alpha chỉ 0 hoặc 255, không dithering, phóng to kiểu `nearest`.
- Sắp lớp theo trục y (vật ở dưới vẽ đè lên vật ở trên).

### AR-21 · Viền
Viền ấm chọn lọc theo chất liệu:
- `#3D2314`: gỗ, thân cây, nhân vật;
- `#1B3B2B`: tán lá, bờ ao;
- `#23192D`: bóng đổ.

Hậu kỳ bắt buộc: `tools/art/recolor_outline.py --check` phải ra 0 pixel đen.

### AR-30 · Hoạt ảnh
- **Vòng lặp:** 8–12 frame ở 8–15 FPS. Nhịp đi xen hai pha chân qua dưới hông với hai pha đặt chân đổi bên. Các khung chuyển tiếp cho bàn chân mở dần tới dáng đặt gốc. Giữ thân, độ dài ống quần và dáng giày của sprite gốc. Chân trụ bám đất.
- **Nhân vật người chơi** (4 hướng, 8 frame mỗi clip): đứng, đi, cuốc, tưới, gặt (liềm), rìu/búa, câu cá, cho ăn, cầm đồ.
- **Vật nuôi:** đứng, đi, ăn, vui. Gà/vịt nghỉ giữa các đợt mổ, rỉa lông và bước ngắn; cá chủ yếu lặn, thỉnh thoảng nổi → nhảy → lặn. Đầu cá xoay theo hướng bay, tới nước có gợn và giọt bắn. Nhịp độc lập từng con, không gắn hoạt ảnh vào trạng thái tới lứa.
- **NPC:** đứng, đi, nói chuyện. Với bộ ảnh P1 hiện có, dùng thở nhẹ, đổi dáng và nhấc từng chân khi bước ngắn quanh chỗ đứng, giữ marker tương tác; chưa có clip đi đủ hướng. Thợ làm việc thì thêm clip làm việc.
- **Cây:** 4 giai đoạn (hạt → non → ra hoa/trái xanh → chín) + biến thể Hoàng Kim.
- **Phản hồi chạm:** tween `scaleX 1,07 / scaleY 0,92` trong 90 ms + 6–12 hạt + âm thanh.
- **Cảnh:** sóng lúa và mặt nước lệch pha theo vị trí.
- Bản thử dùng sprite điền chủ hiện có và lớp công cụ pixel để tạo động tác rắc hạt, nghiêng bình và vung liềm. Chân giữ nguyên tại chỗ, bước đi ngắt động tác. Gà, vịt và cá lệch nhịp giữa các ô.

### AR-31 · VFX
- **Tối thiểu cho Đợt 1:** giọt nước (8×8), sao Hoàng Kim (6×6), mưa (2×12), đom đóm (8×8).
- Trong bản thử, gieo bật bụi đất và hạt giống, tưới có giọt nước rơi và tan, gặt có hạt vàng bật lên. Hiệu ứng chỉ xuất hiện trên từng ô ruộng làm thành công và bám theo ô khi camera di chuyển.
- **Đợt sau:** khói bếp, sao món ngon, hơi tàu, cảnh báo trộm, hào quang đột biến, pháo giấy cưới, lửa bánh chưng.
- Code: `src/game/vfx/farmVfx.ts`.

### AR-40 · Âm thanh (WebAudio tổng hợp, không file ngoài)
- **Chuỗi xử lý:** lọc thấp 2.950 Hz (Q 0,7); không dùng sóng vuông/răng cưa thô; vọng stereo 190 ms, phản hồi 22%, độ trộn 18%. Gọi `resume()` ở lần chạm đầu.
- **Nhạc cụ:** đàn tranh/kalimba gảy, sáo trúc (LFO 5,2 Hz), chuông celesta, tiếng chim.
- **Nhạc nền ngũ cung:** sáng, trưa, đêm, lễ hội. Thêm **4 chủ đề theo mùa** (mới).
- **SFX có sẵn:** 16 tiếng (tưới, thu tiền, Hoàng Kim, gieo, click phách tre, lật trang, xào nấu, vật nuôi, chó sủa, còi tàu, đập niêu, cồng, mưa, va chạm, chém, lên cấp).
- **SFX cần thêm:** bước chân theo nền (đất/cỏ/gỗ), cuốc, liềm, rìu, cần câu.
- Code: `src/services/soundEffects.ts`.

### AR-50 · Pipeline asset
1. **Ảnh gốc:** plugin `agent-sprite-forge` (`generate2dsprite`, `video2dsprite` cho hoạt ảnh nhân vật, `generate2dmap` cho tilemap) hoặc ảnh PO tự tạo bỏ vào `art/source/inbox/`.
   - Prompt mẫu: `art/prompts/`.
   - Nguồn ảnh: QD-33 (không dùng API key), QD-80 (PO tự tạo bằng ChatGPT/Gemini).
2. **Chuẩn hóa:** `tools/art/import_sprite.py` (1 ảnh → 1 khung) hoặc `tools/art/import_sheet.py` (1 tấm nhiều khung, chung tỉ lệ thu, thu bằng màu đa số); cả hai tách `#FF00FF`, alpha 0/255, khóa palette, viền ấm.
   - AR-11: cỏ Hạ/Thu sinh từ cỏ Xuân bằng đổi màu khóa bảng (`SEASON_SHIFT` trong `import_sheet.py`); cỏ Đông là ảnh riêng.
   - QD-82: vật nuôi thu về ~40×40 trong khung 48; cây lọc bỏ ụ bùn/nước (`strip_soil`).
   - Ảnh AI hay sai hướng (cả 2 hàng trái/phải cùng quay phải) và vẽ khung tối quanh ô nền: script lật gương hàng trái và cắt mép ô.
3. **Đóng gói:** `tools/art/pack_atlas.py` → `public/assets/atlas/<lô>.png/.json`. Phaser đặt tên khung `<ID>_<giai đoạn>`.
4. **Kiểm:** `/vac-asset-audit`. Mẫu hướng hình theo chuẩn này: `tools/art/codeart_p0_samples.py` → `art/source/p0_samples/` (lúa 4 giai đoạn 32×48, gà 48×48, cá 32×32, nhân vật đi 4 hướng × 4 khung, ô đất/cỏ 2 mùa); prompt cho ảnh thật: `art/prompts/p0_samples.md`, nhà/giếng/chuồng/NPC P1: `art/prompts/p1_estate_npc.md` (đã nhập: `import_sheet.py --p1` → `art/source/p1_ai/` → atlas `estate`, chân dung `public/assets/portraits/`); cây đa/tre/đá/cỏ dại/rào: `art/prompts/p1_nature.md` (đã nhập cùng `--p1`); 4 cây, vịt, Bếp Củi, 2 món: `art/prompts/p1_species.md` (cây/vịt nhập cùng `--p0` → atlas `slice`, Bếp/món cùng `--p1`) ( rào AI vẽ xéo được nắn thẳng bằng `shear`); ảnh thật đã nhập: `art/source/p0_ai/` (`preview_x4.png`, cảnh ghép `scene_x3.png`). Thiếu khung thì game dùng hình vẽ bằng code (`codeart_*.py`).
5. **Chỉ làm art cho miền đang mở** (QD-15). 30% đặc sản của miền khác làm khi mở miền đó.

### AR-60 · Chuyển hệ đồ họa low-poly theo từng lớp

Rau Muống có tán xanh xòe, lá nhọn có gân. Hành Lá có gốc trắng, lá ống dựng. Dùng chung mẫu 3D cho bản đồ và luống Vườn, đổi tỷ lệ theo độ chín.

P2 · Dùng vân gỗ, đá, ngói và bóng tiếp xúc theo vật liệu. Người làm vườn đội nón lá, bước theo quãng đường, dừng và vẫy chào. Chế độ giảm chuyển động giữ nguyên tư thế.

P2 · Mua từng lô kế bên qua lệnh khai hoang hiện có. Giữ kích thước luống, đánh dấu lô mở tiếp, có thu phóng và nút về toàn cảnh. Cử động trang trí không thay đổi giờ chơi.

P2 · Thử một thửa đất liên tục theo yêu cầu ngày 14/12/2026. Vườn, Ao, Chuồng, Bếp và HTX cùng camera. Chạm công trình để đổi bảng thao tác ngay tại chỗ. Mái ngói cong, tán cây tròn, nền cỏ sáng và lối đất ấm. Dựng hình riêng cho VAC từ ảnh tham khảo của PO.

[Bếp Củi P2](qa/P2-BEP-CUI-3D-2026-12-12.md) dùng cùng bố cục trên bản đồ và trong phòng. Chỉ bật lửa, hơi và nắp chuyển động khi đang nấu. Chế độ giảm chuyển động giữ nắp đóng và hơi tĩnh. Khi chín, mẹt hiện đúng bát của món đang chờ nhận. Sau khi nhận hoặc khi đọc lỗi, mẹt để trống.

| Lớp | Phạm vi thay thế | Kiểm khi tích hợp |
|---|---|---|
| Thế giới | Địa hình, đất trồng, đường, mặt nước, cây cảnh, kiến trúc, đạo cụ và vật liệu các mùa | Camera trực giao, các vùng hoạt động dễ phân biệt. Khớp tọa độ và vùng chọn của ô hiện có, đủ tầm nhìn trên điện thoại ngang. |
| Mô hình có trạng thái | Điền chủ, NPC, toàn bộ loài và công trình thuộc Đợt đang mở. Giai đoạn cây, trạng thái vật nuôi, khai hoang và sửa chữa | Giữ ID, điểm neo và trạng thái từ engine. Kiểm vật che người chơi, dễ nhận diện giai đoạn và mẫu ngoại hình theo mùa. |
| Hoạt ảnh và VFX | Di chuyển, công cụ, cử chỉ, sóng nước, gió mùa, gieo/tưới/gặt, Hoàng Kim, phiếu HTX và thu trứng | Bám đúng ô và phản hồi engine, chống phát lặp sau mở lại, có chế độ chuyển động giảm. |
| Giao diện và ấn phẩm | HUD, bảng thao tác, kho, cửa hàng, nhiệm vụ, chân dung, icon vật phẩm, màn tải, icon PWA và hình quảng bá | Hai ngón, safe area, kích thước nút và dấu tiếng Việt theo UI-20. Kiểm icon PWA sau khi nâng phiên bản. |

Nguồn mô hình có thể chỉnh sửa, nhập Godot qua glTF/GLB. Dùng vật liệu mờ dùng chung, gom đối tượng lặp để giảm lượt vẽ, ưu tiên bóng từ một nguồn sáng. Icon kho có thể render từ cùng mô hình để giữ hình dáng nhất quán. Chuẩn pixel của asset cũ tiếp tục được kiểm bằng pipeline hiện hành.

Thứ tự tích hợp: cảnh chuẩn và HUD → mô hình Đợt 1 và hoạt ảnh → từng màn và gói asset phát hành. Dùng cảnh riêng để nghiệm thu hướng nhìn và hình dáng, sau đó kiểm lớp hiển thị mới với dữ liệu thật của client ở staging. Chỉ chốt cấu hình dựng hình và thay giao diện tuyến chính sau khi đạt ở 1280×720, 844×390 và Web/PWA trên iPhone, Android thật.
