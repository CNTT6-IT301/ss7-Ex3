# Phân tích và thiết kế: dọn đơn Pharmacity

## 1. Input / Output

Mỗi đơn là list `[mã đơn, trạng thái, số tiền]`, trạng thái là `"MOI"` hoặc `"HUY"`. Các hàm nghiệp vụ trong `don_thuoc.py` không gọi `input()`, `print()`; mọi lỗi dữ liệu báo bằng `ValueError`, `main.py` bắt và in `Lỗi: <thông báo>`.

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| Menu chính | lựa chọn (str) | chạy chức năng 1-5 | Sai (chữ, 0, 9, rỗng): `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.` |
| 1. Xem danh sách | không | `<i>. <mã> \| <trạng thái> \| <tiền>` từng đơn, rồi `Tổng: <n> đơn` | Danh sách rỗng: `Chưa có đơn nào.` (không báo lỗi) |
| 2. Nhận đơn | mã đơn (str), số tiền (str) | `Đã nhận đơn <mã> - <tiền>.`; đơn `[MÃ, "MOI", tiền]` thêm vào cuối; mã được `strip()` và viết hoa (`" pc1007"` thành `PC1007`) | Mã không khớp `PC` + 4 chữ số: `Lỗi: Mã đơn phải có dạng PC và 4 chữ số`. Số tiền rỗng, có chữ, số âm, số thập phân, bằng 0: `Lỗi: Số tiền phải là số nguyên dương`. Kiểm tra mã trước, tiền sau; lỗi thì không thêm gì |
| 3. Hủy đơn | mã đơn (str) | `Đã hủy <k> đơn.` (mọi đơn mã đó đang `MOI` đổi sang `HUY`; `pc1005` gõ thường vẫn hiểu) | Không có đơn hoặc đơn đã hủy: `Lỗi: Không có đơn <MÃ> đang chờ` |
| 4. Dọn danh sách | lựa chọn menu phụ (str) | xem ba dòng dưới | Sai: `Lựa chọn không hợp lệ.` |
| 4.1 Bỏ đơn hủy | không | `Đã bỏ <k> đơn hủy. Còn <n> đơn.` | Không có đơn hủy: `Đã bỏ 0 đơn hủy. Còn <n> đơn.`; danh sách rỗng: `Đã bỏ 0 đơn hủy. Còn 0 đơn.`. Các đơn còn lại giữ nguyên thứ tự nhận (bẫy 1) |
| 4.2 Gộp đơn trùng | không | `Đã gộp <k> đơn trùng. Còn <n> đơn.` (giữ đơn đầu mỗi nhóm liền nhau) | `A, B, A` không gộp gì: `Đã gộp 0 đơn trùng. Còn 3 đơn.` (bẫy 2); rỗng hoặc một đơn: gộp 0, không lỗi (bẫy 3) |
| 4.3 Đảo thứ tự | không | `Đã đảo thứ tự danh sách.` | Rỗng hoặc một đơn: giữ nguyên, vẫn in thông báo, không lỗi (bẫy 3) |
| 5. Thoát | không | `Đã chốt danh sách đơn. Tạm biệt!` | Hết dữ liệu nhập (EOF): thoát êm, không dừng vì lỗi |

Hàm nghiệp vụ:

| Hàm | Vào | Ra |
|---|---|---|
| `add_order(orders, code, amount_text)` | list đơn, mã, số tiền dạng chữ | đơn mới vừa thêm; `ValueError` nếu sai |
| `cancel_order(orders, code)` | list đơn, mã | số đơn đã hủy; `ValueError` nếu không có đơn nào |
| `compact(orders)` | list đơn | `(số đơn MOI, số lần gán)`; đơn `MOI` lên đầu, `HUY` về cuối |
| `drop_cancelled(orders)` | list đơn | số đơn đã bỏ; list ngắn lại |
| `merge_duplicates(orders)` | list đơn | số đơn đã bỏ |
| `reverse_in_place(orders)` | list đơn | không trả gì, list bị đảo |

## 2. Luồng chương trình

```
main:
    orders = make_orders()
    lặp mãi:
        in menu chính; đọc lựa chọn
        thử:
            1 -> show_orders(orders)
            2 -> đọc mã, đọc số tiền; add_order; in "Đã nhận đơn ..."
            3 -> đọc mã; cancel_order; in "Đã hủy <k> đơn."
            4 -> clean_menu(orders)
            5 -> in lời chào; thoát vòng lặp
            khác -> in "Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5."
        bắt ValueError -> in "Lỗi: <thông báo>"   (quay lại menu, không dừng)

compact(orders):                       # một lượt, tại chỗ
    write = 0; assigns = 0
    với read từ 0 đến n-1:
        nếu orders[read] là "MOI":
            nếu read != write: đổi chỗ orders[write] và orders[read]; assigns += 2
            write += 1
    trả về (write, assigns)

drop_cancelled(orders):
    kept = compact(orders)[0]
    removed = n - kept
    del orders[kept:]                  # cắt đuôi một lần
    trả về removed

merge_duplicates(orders):
    write = 0
    với read từ 0 đến n-1:
        nếu write == 0 hoặc mã orders[read] != mã orders[write-1]:
            orders[write] = orders[read]; write += 1
    del orders[write:]; trả về n - write

reverse_in_place(orders):
    left = 0; right = n-1
    trong khi left < right: đổi chỗ orders[left], orders[right]; left += 1; right -= 1
```

## 3. Chạy tay compact

9 đơn mẫu, viết gọn bằng 4 số cuối của mã, chữ `h` nghĩa là đơn `HUY`. Mỗi lần đổi chỗ tính 2 lần gán.

Ban đầu: `[1001, 1002h, 1003, 1003, 1004h, 1005, 1005, 1005, 1006]`

| Chỉ số đọc | Chỉ số ghi (trước bước) | Danh sách mã sau bước | Số lần gán |
|---|---|---|---|
| 0 | 0 | 1001, 1002h, 1003, 1003, 1004h, 1005, 1005, 1005, 1006 (MOI, đọc = ghi: không gán) | 0 |
| 1 | 1 | không đổi (HUY: bỏ qua) | 0 |
| 2 | 1 | 1001, **1003**, **1002h**, 1003, 1004h, 1005, 1005, 1005, 1006 | 2 |
| 3 | 2 | 1001, 1003, **1003**, **1002h**, 1004h, 1005, 1005, 1005, 1006 | 4 |
| 4 | 3 | không đổi (HUY: bỏ qua) | 4 |
| 5 | 3 | 1001, 1003, 1003, **1005**, 1004h, **1002h**, 1005, 1005, 1006 | 6 |
| 6 | 4 | 1001, 1003, 1003, 1005, **1005**, 1002h, **1004h**, 1005, 1006 | 8 |
| 7 | 5 | 1001, 1003, 1003, 1005, 1005, **1005**, 1004h, **1002h**, 1006 | 10 |
| 8 | 6 | 1001, 1003, 1003, 1005, 1005, 1005, **1006**, 1002h, **1004h** | 12 |

Kết quả: `(7, 12)`. Bảy đơn `MOI` nằm ở đầu, đúng thứ tự nhận ban đầu (1001, 1003, 1003, 1005, 1005, 1005, 1006); hai đơn `HUY` (1002, 1004) ở cuối. Con trỏ đọc đi qua mỗi phần tử đúng một lần, mỗi đơn `MOI` bị đổi chỗ nhiều nhất một lần.

`drop_cancelled` gọi `compact` rồi `del orders[7:]`: bỏ 2 đơn, còn 7 đơn. Sau đó `merge_duplicates` trên danh sách này gộp thêm 3 đơn, còn 4 đơn.

## 4. remove trong vòng lặp và dồn tại chỗ

| Cách | Số phần tử bị dịch | Big-O |
|---|---|---|
| remove trong vòng lặp | Mỗi lần `remove` phải tìm đơn (quét từ đầu) và dịch toàn bộ phần sau nó sang trái 1 ô. Trên 9 đơn mẫu: xóa 1002 dịch 7 phần tử, xóa 1004 dịch 4 phần tử, tổng 11. Trên 200.000 đơn có 100.000 đơn hủy xen kẽ: mỗi lần xóa dịch khoảng 200.000 − 2i phần tử, tổng khoảng 10^10 phần tử | O(n·k), k là số đơn hủy; tệ nhất O(n²) |
| Dồn tại chỗ | Không có phép dịch cả đoạn phía sau. Mỗi đơn `MOI` bị đổi chỗ nhiều nhất một lần: 9 đơn mẫu tốn 12 lần gán, tối đa 2n lần gán cho n đơn | O(n) thời gian, O(1) bộ nhớ thêm |

Vì sao `del orders[k:]` ở cuối chỉ chạy một lần là chấp nhận được: sau khi dồn, toàn bộ phần đuôi từ chỉ số `k` là đơn hủy cần bỏ, và nằm ở cuối list nên không có phần tử nào phía sau cần dịch. Python chỉ phải giải phóng phần đuôi và giảm độ dài list, chi phí tối đa O(số phần tử bị cắt) ≤ O(n), và chỉ trả đúng một lần chứ không trả mỗi đơn hủy một lần. Tổng cả hai bước vẫn là O(n). Tương tự, `merge_duplicates` ghi dồn về đầu rồi cắt đuôi một lần, nên 200.000 đơn chạy trong một lượt, dưới 2 giây.
