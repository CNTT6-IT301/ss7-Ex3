"""Nghiệp vụ danh sách đơn đặt thuốc online trong ngày của Pharmacity.

Mỗi đơn là một list [mã đơn, trạng thái "MOI" hoặc "HUY", số tiền]. Các thao tác dọn danh sách làm TẠI CHỖ
(sửa chính list, không tạo list mới), trong MỘT lượt duyệt, không gọi pop/remove/insert trong vòng lặp.
"""

import re

SAMPLE = [
    ["PC1001", "MOI", 120000], ["PC1002", "HUY", 45000], ["PC1003", "MOI", 89000], ["PC1003", "MOI", 89000],
    ["PC1004", "HUY", 230000], ["PC1005", "MOI", 56000], ["PC1005", "MOI", 56000], ["PC1005", "MOI", 56000], ["PC1006", "MOI", 310000],
]


def make_orders():
    """Có sẵn. Trả về bản sao danh sách mẫu (có đơn hủy và đơn bị gửi trùng liền nhau)."""
    return [o[:] for o in SAMPLE]


def money(amount):
    """Có sẵn. 120000 -> "120.000đ"."""
    return f"{amount:,}".replace(",", ".") + "đ"


def add_order(orders, code, amount_text):
    """Thêm đơn mới trạng thái "MOI" vào cuối. Lỗi: "Mã đơn phải có dạng PC và 4 chữ số", "Số tiền phải là số nguyên dương"."""
    # Chuẩn hóa mã: bỏ khoảng trắng hai đầu, viết hoa
    code = code.strip().upper()
    if re.fullmatch(r"PC[0-9]{4}", code) is None:
        raise ValueError("Mã đơn phải có dạng PC và 4 chữ số")
    # Số tiền chỉ gồm chữ số 0-9 và phải lớn hơn 0
    amount_text = amount_text.strip()
    if re.fullmatch(r"[0-9]+", amount_text) is None or int(amount_text) <= 0:
        raise ValueError("Số tiền phải là số nguyên dương")
    order = [code, "MOI", int(amount_text)]
    orders.append(order)
    return order


def cancel_order(orders, code):
    """Chuyển mọi đơn có mã code đang "MOI" sang "HUY", trả về số đơn đã hủy; không có đơn nào để hủy báo
    ValueError("Không có đơn <MÃ> đang chờ")."""
    code = code.strip().upper()
    cancelled = 0  # số đơn đã hủy
    for order in orders:
        if order[0] == code and order[1] == "MOI":
            order[1] = "HUY"
            cancelled += 1
    if cancelled == 0:
        raise ValueError(f"Không có đơn {code} đang chờ")
    return cancelled


def compact(orders):
    """Dồn các đơn "MOI" lên đầu, giữ nguyên thứ tự giữa chúng; các đơn "HUY" về cuối (thứ tự giữa chúng không quan trọng).
    Tại chỗ, một lượt. Trả về bộ (số đơn "MOI", số lần gán phần tử vào list)."""
    write = 0    # chỉ số ghi: vị trí kế tiếp dành cho đơn "MOI"
    assigns = 0  # số lần gán phần tử vào list
    for read in range(len(orders)):  # chỉ số đọc: duyệt từ đầu đến cuối đúng một lượt
        if orders[read][1] == "MOI":
            if read != write:
                # Đổi chỗ đơn "MOI" với ô ghi (đang chứa đơn "HUY"): 2 lần gán, đơn "MOI" giữ đúng thứ tự
                orders[write], orders[read] = orders[read], orders[write]
                assigns += 2
            write += 1
    return write, assigns


def drop_cancelled(orders):
    """Bỏ mọi đơn "HUY" khỏi danh sách (tại chỗ: dồn rồi cắt phần đuôi một lần), trả về số đơn đã bỏ."""
    kept, _ = compact(orders)      # sau khi dồn, đơn "MOI" nằm ở orders[:kept]
    removed = len(orders) - kept   # phần đuôi toàn đơn "HUY"
    del orders[kept:]              # cắt đuôi một lần duy nhất
    return removed


def merge_duplicates(orders):
    """Gộp các đơn liền nhau có cùng mã (hệ thống gửi trùng): giữ đơn đầu tiên của mỗi nhóm liền nhau. Tại chỗ, một lượt.
    Trả về số đơn đã bỏ."""
    total = len(orders)
    write = 0  # chỉ số ghi: số đơn đã giữ lại
    for read in range(total):
        # Giữ đơn nếu là đơn đầu tiên hoặc khác mã với đơn vừa giữ ngay trước đó (chỉ gộp đơn liền nhau)
        if write == 0 or orders[read][0] != orders[write - 1][0]:
            orders[write] = orders[read]
            write += 1
    del orders[write:]  # cắt phần đuôi thừa một lần
    return total - write


def reverse_in_place(orders):
    """Đảo ngược thứ tự danh sách tại chỗ bằng hai chỉ số đi từ hai đầu vào giữa; không dùng reverse(), [::-1], reversed()."""
    left = 0                  # chỉ số đầu
    right = len(orders) - 1   # chỉ số cuối
    while left < right:
        orders[left], orders[right] = orders[right], orders[left]
        left += 1
        right -= 1
