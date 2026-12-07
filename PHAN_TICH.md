# Phân tích và thiết kế: dọn đơn Pharmacity

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| 1. Xem đơn | không | `<i>. <mã> \| <trạng thái> \| <tiền>` từng đơn, rồi `Tổng: <n> đơn` | Danh sách rỗng: `Chưa có đơn nào.` |
| 2. Nhận đơn | mã (`str`), số tiền (`str`) | thêm `[MÃ, "MOI", tiền]` vào cuối; in `Đã nhận đơn <MÃ> - <tiền>.` (chữ này tự đặt, đề không quy định); mã được `strip()` và viết hoa | `Lỗi: Mã đơn phải có dạng PC và 4 chữ số` (vd `PC12`); `Lỗi: Số tiền phải là số nguyên dương` (vd `0`, `-5`, `1.5`, `abc`, rỗng) |
| 3. Hủy đơn | mã (`str`) | `Đã hủy <k> đơn.`: mọi đơn mã đó đang `MOI` → `HUY` | Không có đơn nào để hủy (không có mã, hoặc đã hủy): `Lỗi: Không có đơn <MÃ> đang chờ` |
| 4.1 Bỏ đơn hủy | `1` | `Đã bỏ <k> đơn hủy. Còn <n> đơn.`; thứ tự các đơn còn lại giữ nguyên | Rỗng hoặc không có đơn hủy: `k = 0`, không lỗi |
| 4.2 Gộp đơn trùng | `2` | `Đã gộp <k> đơn trùng. Còn <n> đơn.`; giữ đơn đầu mỗi nhóm liền nhau | `A, B, A` → `k = 0` (chỉ gộp đơn liền nhau); rỗng → `k = 0` |
| 4.3 Đảo thứ tự | `3` | `Đã đảo thứ tự danh sách.` | Rỗng hoặc 1 đơn: giữ nguyên, không lỗi |
| 4 (menu phụ sai) | bất kỳ khác 1, 2, 3 | — | `Lựa chọn không hợp lệ.` |
| Menu chính sai | bất kỳ khác 1–5 | — | `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.` |
| 5. Thoát | `5` | `Đã chốt danh sách đơn. Tạm biệt!` | — |

Hàm trong `don_thuoc.py`: `compact` trả `(số đơn MOI, số lần gán)`; `drop_cancelled`, `merge_duplicates` trả số đơn đã bỏ; `reverse_in_place` không trả gì; `cancel_order` trả số đơn đã hủy; `add_order` trả đơn mới. Các hàm này không gọi `input()` hay `print()`.

## 2. Luồng chương trình

```
orders = make_orders()
lặp:
    in menu chính; đọc lựa chọn (hết dữ liệu nhập → thoát)
    thử:
        1 → show_orders
        2 → đọc mã, đọc tiền → add_order → in thông báo
        3 → đọc mã → cancel_order → in "Đã hủy k đơn."
        4 → clean_menu: đọc thao tác 1/2/3 → gọi hàm → in thông báo (sai → "Lựa chọn không hợp lệ.")
        5 → in lời chào, thoát
        khác → in thông báo menu chính sai
    bắt ValueError → in "Lỗi: <thông báo>", quay lại menu
```

Ý tưởng dọn tại chỗ trong một lượt: dùng hai chỉ số, **đọc** quét từ đầu tới cuối, **ghi** là ô tiếp theo dành cho đơn được giữ. Phần đuôi dư (nếu cần bỏ) được cắt một lần bằng `del orders[k:]`.

## 3. Chạy tay compact

Chạy trên 9 đơn mẫu. Ký hiệu: số là mã đơn, M = `MOI`, H = `HUY`. Mỗi lần gặp đơn MOI ở chỉ số đọc khác chỉ số ghi thì đổi chỗ hai ô (2 lần gán). Cột "chỉ số ghi" là giá trị trước khi xử lý bước đó.

| Chỉ số đọc | Chỉ số ghi | Danh sách mã sau bước | Số lần gán |
|---|---|---|---|
| 0 (1001M) | 0 | 1001M 1002H 1003M 1003M 1004H 1005M 1005M 1005M 1006M | 0 (cùng ô, không gán) |
| 1 (1002H) | 1 | không đổi (bỏ qua đơn hủy) | 0 |
| 2 (1003M) | 1 | 1001M 1003M **1002H** 1003M 1004H 1005M 1005M 1005M 1006M | 2 |
| 3 (1003M) | 2 | 1001M 1003M 1003M **1002H** 1004H 1005M 1005M 1005M 1006M | 4 |
| 4 (1004H) | 3 | không đổi | 4 |
| 5 (1005M) | 3 | 1001M 1003M 1003M 1005M 1004H **1002H** 1005M 1005M 1006M | 6 |
| 6 (1005M) | 4 | 1001M 1003M 1003M 1005M 1005M 1002H **1004H** 1005M 1006M | 8 |
| 7 (1005M) | 5 | 1001M 1003M 1003M 1005M 1005M 1005M 1004H **1002H** 1006M | 10 |
| 8 (1006M) | 6 | 1001M 1003M 1003M 1005M 1005M 1005M 1006M 1002H 1004H | 12 |

Kết quả: `(7, 12)`. Bảy đơn MOI đứng đầu giữ nguyên thứ tự nhận; hai đơn HUY nằm ở cuối.

## 4. remove trong vòng lặp và dồn tại chỗ

Với 9 đơn mẫu: `remove` đơn PC1002 làm dịch 7 phần tử phía sau, rồi `remove` đơn PC1004 dịch thêm 5 phần tử, tổng **12** lần dịch (chưa kể mỗi `remove` còn phải tìm đơn). Dồn tại chỗ: 12 lần gán, nhưng số này tăng tuyến tính theo n chứ không theo n × k.

| Cách | Số phần tử bị dịch | Big-O |
|---|---|---|
| `remove` trong vòng lặp | mỗi lần xóa dịch toàn bộ phần sau: với k đơn hủy, khoảng k × (n − vị trí) lần. Với n = 200.000, k = 100.000: cỡ 10¹⁰ lần dịch | O(n·k), tệ nhất O(n²) |
| Dồn tại chỗ | mỗi đơn MOI được chuyển nhiều nhất 1 lần (≤ 2n lần gán), đơn HUY không bị dịch riêng lẻ | O(n) thời gian, O(1) bộ nhớ phụ |

Đo thực tế: `drop_cancelled` với 200.000 đơn (100.000 hủy) mất ≈ 0,02 giây, trong khi yêu cầu là 2 giây.

**Vì sao `del orders[k:]` ở cuối chấp nhận được?** Sau khi dồn, mọi đơn cần bỏ đã nằm ở đuôi, nên xóa một đoạn liên tục ở cuối chỉ giải phóng các ô cuối, không có phần tử nào đứng sau để phải dịch lên. Lệnh này chạy đúng **một lần**, chi phí O(số ô bị bỏ) ≤ O(n), nên không làm tổng thời gian vượt O(n). Cái làm chậm ở bản cũ là xóa **giữa list nhiều lần**, mỗi lần dịch phần đuôi.
