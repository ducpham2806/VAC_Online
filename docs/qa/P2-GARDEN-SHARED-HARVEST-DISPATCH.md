# QA P2 · Thu đúng ô lúa giữa Bảng Việc và Vườn

**Thẻ LT-02 · GP-10/GP-11.** Hồ sơ giả; hồi quy cách hai đường thao tác đọc và ghi cùng ô, không đổi luật thu hoạch.

## Chạy lại

```sh
npm test -- --no-cache prototypes/p2-garden-shared-harvest-dispatch.test.ts
```

- Đưa hai ô lúa đến lúc chín qua đồng hồ thử. Kiểm cả hai thứ tự Bảng Việc → Vườn và Vườn → Bảng Việc, mỗi thứ tự chọn cả ô 1 lẫn ô 2 trước: thu một ô, rồi gửi lại yêu cầu cũ cho chính ô đã trống qua cả hai đường. Yêu cầu cũ không được tự chuyển sang ô bên cạnh dù ô đó đang chín, cộng thêm lúa/XP, hay thay đổi bản lưu.
- Bảng Việc và Vườn đọc cùng hồ sơ. Sau nạp JSON, ô thứ nhất vẫn trống, ô thứ hai vẫn chờ đúng thao tác. Chọn ô còn lại một cách rõ ràng mới thu được; số lúa trên hai đường và payload Kho nhất quán 3 → 5 → 7. Không đổi giá, phần thưởng, lịch vụ hay giao diện.
- Chỉ kiểm gửi lại khi ô vẫn trống; không khẳng định chặn mọi yêu cầu cũ nếu ô đã gieo lại và cây tiếp theo đã chín. Không thêm mã vụ hoặc quy tắc mới.

## Bằng chứng trên cloud

- QC và Reviewer độc lập: 4/4 trên SHA-256 `f0af1555b367ec42a1337e546522c4b1677dfa3f10177f4696023dc562ab846a`. Cả hai bản đối chứng ở bản sao đều bị bắt: lệnh cũ chuyển sang ô chín kế bên, hoặc lệnh hợp lệ luôn chọn ô chín đầu tiên thay vì ô được bấm.
- `npm test -- --no-cache`: 536/536; typecheck, build, check:docs và diff check đạt. Build có cảnh báo cỡ chunk, không đổi mã runtime.

## O-W-R

- Director: giới hạn GP-11 ở hai entry point. Không đổi core, kinh tế, art/UI, P1/tuyến cũ hoặc DB. Không làm trùng ca thiếu lúa của Phiên VAC.
- Design đối chiếu luật và trạng thái từng ô; Art/UI rà đường chọn ô và tín hiệu thu lúa; Dev khóa hồi quy; QC dùng bản sao đối chứng và Reviewer rà độc lập.
- Game Studio Agents: `game-production-scrum` chốt tiêu chí, `evidence-collector` xác định bằng chứng, `code-reviewer` rà bản vá.
- Graphify 0.9.105 AST cục bộ trên nền `ffc5202`: `graphify update .`; `graphify query "P2 Garden harvest stale selected plot different rice mature empty replant dispatcher"` (1.244 nút / 3.781 cạnh). Không dùng phân tích ngữ nghĩa bên ngoài.
- Không chạy giao diện, render WebGL2, browser storage hoặc điện thoại thật; chưa push/merge/deploy.
