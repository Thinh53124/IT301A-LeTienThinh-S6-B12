"""Dọn danh sách đơn GrabFood của nhà hàng tại chỗ."""


def is_cancelled(status):
    """Có sẵn. True nếu trạng thái là đã hủy (không phân biệt hoa thường, bỏ khoảng trắng hai đầu)."""
    return status.strip().upper() == "CANCELLED"


def remove_cancelled(orders):
    """Xóa tại chỗ mọi đơn đã hủy khỏi orders (list các bộ (mã, trạng thái)), giữ thứ tự đơn còn lại; trả về số đơn đã xóa."""
    write_index = 0
    original_length = len(orders)

    # Ghi đè tiến giúp mỗi đơn chỉ được kiểm tra một lần, không dồn list sau từng lần xóa.
    for read_index in range(original_length):
        order = orders[read_index]
        if not is_cancelled(order[1]):
            orders[write_index] = order
            write_index += 1

    removed_count = original_length - write_index
    del orders[write_index:]
    return removed_count


def keep_last(orders, k):
    """Chỉ giữ k đơn mới nhất (cuối list) tại chỗ, theo đúng thứ tự; trả về số đơn đã bỏ."""
    original_length = len(orders)
    keep_count = min(max(k, 0), original_length)
    first_kept_index = original_length - keep_count

    # Sao chép xuôi an toàn: nguồn luôn nằm cùng hoặc sau vị trí đích.
    for write_index in range(keep_count):
        orders[write_index] = orders[first_kept_index + write_index]

    removed_count = original_length - keep_count
    del orders[keep_count:]
    return removed_count


def cleanup_message(orders, k):
    """Dọn đơn đã hủy rồi giữ k đơn mới nhất; trả về dòng thông báo."""
    cancelled_count = remove_cancelled(orders)
    old_count = keep_last(orders, k)
    return (
        f"Đã xóa {cancelled_count} đơn hủy, bỏ {old_count} đơn cũ, "
        f"còn {len(orders)} đơn."
    )


if __name__ == "__main__":
    orders = [("GF1", "DONE"), ("GF2", "CANCELLED"), ("GF3", " cancelled "), ("GF4", "DONE"),
              ("GF5", "PENDING"), ("GF6", "Cancelled"), ("GF7", "DONE")]
    same = orders
    print("Xóa đơn hủy:", remove_cancelled(orders), "|", orders)
    print("Giữ 3 đơn mới nhất:", keep_last(orders, 3), "|", orders)
    print("Vẫn là cùng một list:", same is orders)
    big = [(f"GF{k}", "CANCELLED" if k % 3 == 0 else "DONE") for k in range(200000)]
    print(cleanup_message(big, 1000), "| đơn đầu:", big[0][0])
