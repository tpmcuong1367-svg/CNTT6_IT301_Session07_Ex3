"""Nghiệp vụ danh sách đơn đặt thuốc online trong ngày của Pharmacity.

Mỗi đơn là một list [mã đơn, trạng thái "MOI" hoặc "HUY", số tiền]. Các thao tác dọn danh sách làm TẠI CHỖ
(sửa chính list, không tạo list mới), trong MỘT lượt duyệt, không gọi pop/remove/insert trong vòng lặp.
"""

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
    code = code.strip().upper()
    # Mã hợp lệ: "PC" + đúng 4 chữ số ASCII
    if not (len(code) == 6 and code.startswith("PC") and all(c in "0123456789" for c in code[2:])):
        raise ValueError("Mã đơn phải có dạng PC và 4 chữ số")
    amount_text = amount_text.strip()
    if not amount_text or any(c not in "0123456789" for c in amount_text) or int(amount_text) <= 0:
        raise ValueError("Số tiền phải là số nguyên dương")
    order = [code, "MOI", int(amount_text)]
    orders.append(order)
    return order


def cancel_order(orders, code):
    """Chuyển mọi đơn có mã code đang "MOI" sang "HUY", trả về số đơn đã hủy; không có đơn nào để hủy báo
    ValueError("Không có đơn <MÃ> đang chờ")."""
    code = code.strip().upper()
    cancelled = 0
    for order in orders:  # một lượt duyệt, O(n)
        if order[0] == code and order[1] == "MOI":
            order[1] = "HUY"
            cancelled += 1
    if cancelled == 0:
        raise ValueError(f"Không có đơn {code} đang chờ")
    return cancelled


def compact(orders):
    """Dồn các đơn "MOI" lên đầu, giữ nguyên thứ tự giữa chúng; các đơn "HUY" về cuối (thứ tự giữa chúng không quan trọng).
    Tại chỗ, một lượt. Trả về bộ (số đơn "MOI", số lần gán phần tử vào list)."""
    # Chỉ số ghi write_index: ô tiếp theo dành cho một đơn "MOI".
    # Chỉ số đọc read_index quét một lượt; mọi ô trước write_index đều là "MOI", từ write_index tới read_index - 1 đều là "HUY".
    # Đổi chỗ đơn "MOI" với ô write_index nên giữ đúng thứ tự các đơn "MOI" và không mất đơn "HUY". Thời gian O(n), bộ nhớ phụ O(1).
    write_index = 0
    assigns = 0
    for read_index in range(len(orders)):
        if orders[read_index][1] == "MOI":
            if read_index != write_index:
                orders[write_index], orders[read_index] = orders[read_index], orders[write_index]
                assigns += 2
            write_index += 1
    return write_index, assigns


def drop_cancelled(orders):
    """Bỏ mọi đơn "HUY" khỏi danh sách (tại chỗ: dồn rồi cắt phần đuôi một lần), trả về số đơn đã bỏ."""
    kept, _ = compact(orders)  # O(n): dồn đơn "MOI" lên đầu
    removed = len(orders) - kept
    del orders[kept:]  # cắt đuôi MỘT lần: chỉ giải phóng `removed` ô, không dịch phần tử nào
    return removed


def merge_duplicates(orders):
    """Gộp các đơn liền nhau có cùng mã (hệ thống gửi trùng): giữ đơn đầu tiên của mỗi nhóm liền nhau. Tại chỗ, một lượt.
    Trả về số đơn đã bỏ."""
    # write_index: ô tiếp theo của đơn được giữ; so mã đơn đang đọc với đơn vừa giữ (orders[write_index - 1]).
    # Chỉ liền nhau mới coi là trùng. Thời gian O(n), bộ nhớ phụ O(1).
    write_index = 0
    for read_index in range(len(orders)):
        if write_index == 0 or orders[read_index][0] != orders[write_index - 1][0]:
            orders[write_index] = orders[read_index]
            write_index += 1
    removed = len(orders) - write_index
    del orders[write_index:]  # cắt đuôi một lần
    return removed


def reverse_in_place(orders):
    """Đảo ngược thứ tự danh sách tại chỗ bằng hai chỉ số đi từ hai đầu vào giữa; không dùng reverse(), [::-1], reversed()."""
    left = 0
    right = len(orders) - 1
    while left < right:  # hai chỉ số đi vào giữa, tổng cộng n/2 lần đổi chỗ, O(n)
        orders[left], orders[right] = orders[right], orders[left]
        left += 1
        right -= 1
