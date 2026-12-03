# QA P2 · Thu lúa và thu cá qua bộ đếm bùn Ao

**Thẻ LT-02 · GP-12 / KT-12.** Hồi quy dispatcher P2 với hồ sơ giả, không đổi luật hoặc mở nội dung mới.

## Chạy lại

```sh
npm test -- --no-cache prototypes/p2-pond-mud-cross-zone-dispatch.test.ts prototypes/p2-dredge-dispatch.test.ts prototypes/p2-pond-dredge-receipt.test.ts
```

- Khi Ao đang 9/10, thu lúa chín qua `POST /garden/harvest` không thêm bùn ở Ao. Thu cá quá sớm qua `POST /pond/harvest` không làm đầy Ao. Khi cá chín, thu được thì Ao đạt 10/10; kiểm đúng trạng thái sau khi nạp lại JSON.
- Vét qua `POST /work/run` với vừa đủ thể lực: bộ đếm Ao về 0, cộng 3 xô và 20 XP, không trừ cá hay vàng. Nếu yêu cầu lại ở cùng thời điểm, lý do bị từ chối là hết thể lực, **không phải** luật cấm vét ao rỗng. `/pond.mud` là lượng bùn trong Ao; `/work.mud` là số xô đang có. Ca này kiểm chạm mức 10 từ 9, không thay ca kiểm giữ trần khi đã đầy.
- Không giả định phải đủ 10 bùn mới được vét: KT-12 không nêu ngưỡng ấy, và `src/domain/farm.ts` hiện chỉ chặn thiếu thể lực. Nếu muốn đổi, cần chủ dự án chốt trước vì ảnh hưởng cân bằng. GP-12/GP-72 mô tả cơ hội nhặt Kỷ Vật; ca này không thêm hoặc xác nhận phần đó. Quy tắc Vịt Cỏ vẫn chờ quyết định riêng: `data/catalog.csv` nói giảm bùn, trong khi helper chung `pondMudAfterHarvest` tăng bùn cho ô `POND`. Bản chơi thử không liệt kê Vịt ở hai đường đang kiểm; giữ nguyên cả dữ liệu lẫn quy tắc.

## Bằng chứng trên cloud

- QC: 1/1 bình thường; đối chứng tại riêng đường thu Vườn cố ý tăng bùn làm đúng test mới thất bại; 5 test liên quan cũ vẫn đạt. Reviewer kiểm độc lập 1/1, file test SHA-256 `6880aae3f01f160e17a6d8f9b311543aeb75f6f9f4a97a46d5b2ae79e828c773`.
- `npm test -- --no-cache`: 532/532. Typecheck, build, check:docs và diff check đạt; build còn cảnh báo kích thước chunk.

## O-W-R

- Director: một ca Vườn–Ao theo LT-02, tách Nồi Đất và tài liệu art 3D; chỉ test, không đổi core, kinh tế, art/UI, P1/legacy hay DB.
- Design đối chiếu GP-12/KT-12; Art/UI đối chiếu chỉ số trạng thái; Dev bổ sung test; QC dùng bản sao đối chứng và Reviewer rà độc lập.
- Game Studio Agents: `game-production-scrum` cho tiêu chí, `evidence-collector` cho phạm vi bằng chứng, `code-reviewer` cho rà độc lập.
- Graphify 0.9.105 AST trên nền `a7f3981`: `graphify update .` và `graphify query "P2 pond dredge refill boundary pondMudCounter harvest cooldown Bảng Việc reopen"`; 1.236 nút và 3.767 cạnh, định vị `dredgePond` và `pondMudAfterHarvest`. Không dùng phân tích ngữ nghĩa bên ngoài.
- Chưa kiểm hình ảnh hay thao tác trên WebGL2, lưu trình duyệt hoặc thiết bị thật. Chỉ làm trên nhánh MoonCat; chưa merge/deploy.
