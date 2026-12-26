"""Bộ lọc sắp xếp nhiều tiêu chí trên trang tìm kiếm Lazada."""

CRITERIA = {
    "giá tăng": ("price", 1),
    "giá giảm": ("price", -1),
    "đánh giá giảm": ("rating", -1),
    "bán chạy": ("sold", -1),
}
FIELDS = ("code", "price", "rating", "sold")


def check_criteria(criteria):
    """Trả về (list tiêu chí đã bỏ trùng, giữ thứ tự, chuẩn hóa chữ thường; dòng lỗi hoặc None)."""
    normalized = []
    seen = set()

    for raw in criteria:
        cleaned = raw.strip().lower()
        if cleaned not in CRITERIA:
            return [], f"Tiêu chí không hợp lệ: {raw}"
        if cleaned not in seen:
            seen.add(cleaned)
            normalized.append(cleaned)

    return normalized, None


def _find_missing_field(product):
    """Trả về tên trường thiếu đầu tiên theo thứ tự FIELDS, hoặc None nếu đủ."""
    for field in FIELDS:
        if field not in product or product[field] is None:
            return field
    return None


def _comes_before(product_a, product_b, norm_criteria):
    """Quyết định thứ tự: so sánh lần lượt theo tiêu chí, hòa thì theo mã sản phẩm."""
    for crit in norm_criteria:
        field, direction = CRITERIA[crit]
        val_a = product_a[field]
        val_b = product_b[field]
        if val_a != val_b:
            # direction == 1: tăng dần; direction == -1: giảm dần
            return val_a < val_b if direction == 1 else val_a > val_b

    # Bằng nhau ở mọi tiêu chí đã chọn -> mã nhỏ hơn đứng trước
    return product_a["code"] < product_b["code"]


def _merge_sort(items, norm_criteria):
    """Merge Sort ổn định (không dùng sort/sorted)."""
    n = len(items)
    if n <= 1:
        return list(items)

    mid = n // 2
    left = _merge_sort(items[:mid], norm_criteria)
    right = _merge_sort(items[mid:], norm_criteria)

    merged = []
    i = j = 0
    while i < len(left) and j < len(right):
        if _comes_before(left[i], right[j], norm_criteria):
            merged.append(left[i])
            i += 1
        else:
            merged.append(right[j])
            j += 1

    merged.extend(left[i:])
    merged.extend(right[j:])
    return merged


def sort_products(products, criteria):
    """List dòng kết quả: mã sản phẩm theo thứ tự lọc, rồi các dòng "Bỏ qua ..."; tiêu chí sai thì một dòng lỗi."""
    norm_criteria, err = check_criteria(criteria)
    if err is not None:
        return [err]

    valid_products = []
    skipped_messages = []

    for product in products:
        missing = _find_missing_field(product)
        if missing is not None:
            code = product.get("code", "<không rõ>")
            skipped_messages.append(f"Bỏ qua {code}: thiếu trường {missing}")
        else:
            valid_products.append(product)

    sorted_products = _merge_sort(valid_products, norm_criteria)
    result = [p["code"] for p in sorted_products]
    result.extend(skipped_messages)
    return result


if __name__ == "__main__":
    products = [
        {"code": "SP301", "price": 199, "rating": 4.5, "sold": 120},
        {"code": "SP302", "price": 149, "rating": 4.8, "sold": 80},
        {"code": "SP303", "price": 199, "rating": 4.9, "sold": 45},
        {"code": "SP304", "price": 149, "rating": 4.8, "sold": 300},
        {"code": "SP305", "price": 99, "rating": 4.1},
        {"code": "SP306", "price": 199, "rating": 4.5, "sold": 120},
    ]
    print(sort_products(products, ["giá tăng", "đánh giá giảm"]))
    print(sort_products(products, ["Bán chạy ", "giá tăng", "bán chạy"]))
    print(sort_products(products, []))
    print(sort_products(products, ["giá tăng", "mới nhất"]))