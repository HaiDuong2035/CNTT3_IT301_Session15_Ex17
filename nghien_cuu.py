"""So sánh bộ lọc tự viết (Merge Sort) với sorted(key=...) trên 2.000 sản phẩm."""

import random
import timeit

from bo_loc import CRITERIA, FIELDS, check_criteria, sort_products


def sort_products_with_key(products, criteria):
    """Phiên bản dùng sorted(key=...) để đối chiếu kết quả."""
    norm_criteria, err = check_criteria(criteria)
    if err is not None:
        return [err]

    valid = []
    skipped = []
    for p in products:
        missing = next((f for f in FIELDS if f not in p or p[f] is None), None)
        if missing is not None:
            skipped.append(f"Bỏ qua {p.get('code', '<không rõ>')}: thiếu trường {missing}")
        else:
            valid.append(p)

    def make_key(p):
        parts = []
        for crit in norm_criteria:
            field, direction = CRITERIA[crit]
            val = p[field]
            parts.append(val if direction == 1 else -val)
        parts.append(p["code"])
        return tuple(parts)

    ordered = sorted(valid, key=make_key)
    return [p["code"] for p in ordered] + skipped


def main():
    rng = random.Random(17)
    data = [
        {
            "code": f"SP{k:04d}",
            "price": rng.randint(1, 50) * 10,
            "rating": rng.randint(30, 50) / 10,
            "sold": rng.randint(0, 999),
        }
        for k in range(2000)
    ]
    criteria = ["giá tăng", "đánh giá giảm", "bán chạy"]

    out_custom = sort_products(data, criteria)
    out_builtin = sort_products_with_key(data, criteria)
    assert out_custom == out_builtin, "Kết quả hai cách không khớp!"
    print("Khớp kết quả trên 2.000 sản phẩm:", len(out_custom), "dòng")

    repeat = 20
    t_custom = timeit.timeit(lambda: sort_products(data, criteria), number=repeat)
    t_builtin = timeit.timeit(lambda: sort_products_with_key(data, criteria), number=repeat)

    print(f"Merge Sort tự viết ({repeat} lần): {t_custom:.4f}s (tb {t_custom / repeat:.4f}s/lần)")
    print(f"sorted(key=...)    ({repeat} lần): {t_builtin:.4f}s (tb {t_builtin / repeat:.4f}s/lần)")


if __name__ == "__main__":
    main()