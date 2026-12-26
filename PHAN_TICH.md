# Phân tích và thiết kế: bộ lọc sắp xếp nhiều tiêu chí

## 1. Input / Output

| Hàm | Đầu vào (kiểu dữ liệu) | Trả về khi hợp lệ | Trả về trong các bẫy |
|---|---|---|---|
| `check_criteria` | `criteria`: `list[str]` (có thể rỗng, chứa hoa/thường, khoảng trắng thừa, trùng lặp hoặc sai tên) | `(norm_criteria, None)` với `norm_criteria` là `list[str]` đã `strip().lower()`, giữ thứ tự xuất hiện đầu tiên | Bẫy 1 (lặp/hoa/khoảng trắng): chuẩn hóa và khử trùng như thường.<br>Bẫy 2 (tiêu chí sai): `([], "Tiêu chí không hợp lệ: <nguyên văn>")` |
| `sort_products` | `products`: `list[dict]`; `criteria`: `list[str]` | `list[str]` gồm mã sản phẩm theo thứ tự đã xếp, nối tiếp các dòng `"Bỏ qua <mã>: thiếu trường <trường>"` theo thứ tự xuất hiện | Bẫy 1: chạy theo danh sách tiêu chí đã chuẩn hóa.<br>Bẫy 2: `["Tiêu chí không hợp lệ: <nguyên văn>"]`, không xếp gì.<br>Bẫy 3: hòa mọi tiêu chí thì xếp theo `code` tăng dần; `criteria=[]` thì xếp theo `code`.<br>Bẫy 4: bỏ qua sản phẩm thiếu trường (theo thứ tự `code`, `price`, `rating`, `sold`), kể cả khi tiêu chí không dùng trường đó; không mutate `products`.<br>Bẫy 5: 2.000 sản phẩm + 3 tiêu chí hoàn thành trong thời gian ngắn hơn 4 giây. |

## 2. Hàm so sánh theo list tiêu chí: giải thuật và lưu đồ

### Giải thuật `comes_before(a, b, norm_criteria)`
1. Duyệt từng `crit` trong `norm_criteria`:
   - Tra `(field, direction)` từ `CRITERIA[crit]` (`direction = 1` là tăng dần, `-1` là giảm dần).
   - Lấy `va = a[field]`, `vb = b[field]`.
   - Nếu `va != vb`:
     - Nếu `direction == 1`: trả về `va < vb`.
     - Nếu `direction == -1`: trả về `va > vb`.
2. Nếu bằng nhau ở mọi tiêu chí đã chọn (hoặc `norm_criteria` rỗng): trả về `a["code"] < b["code"]`.

### Lưu đồ (dạng bước rẽ nhánh)
- Bắt đầu (`a, b, norm_criteria`) -> Có tiêu chí tiếp theo không?
  - Có -> `va, vb = a[field], b[field]` -> `va == vb`?
    - Có -> sang tiêu chí tiếp theo.
    - Không -> `direction == 1`?
      - Có -> trả về `va < vb`.
      - Không -> trả về `va > vb`.
  - Không -> trả về `a["code"] < b["code"]`.

### Vì sao không thể xếp lần lượt theo từng tiêu chí bằng thuật toán đã học rồi mong kết quả đúng?
- **Nếu dùng thuật toán không ổn định (unstable sort)** ở từng lượt: lượt sau sẽ phá vỡ thứ tự do lượt trước tạo ra trên các phần tử bằng nhau.
- **Nếu xếp theo thứ tự thuận (tiêu chí 1 rồi tiêu chí 2)** bằng thuật toán ổn định: lượt 2 sẽ ghi đè lên tiêu chí 1 (ví dụ xếp theo `price` rồi xếp theo `rating` sẽ làm mất nhóm `price`).
- **Ngược lại, chỉ khi dùng thuật toán ổn định và xếp ngược từ tiêu chí cuối về đầu** (hoặc so sánh tổng hợp trực tiếp trong comparator như ở đây) mới giữ được thứ tự từ điển. Tuy nhiên, so sánh trực tiếp trong comparator rõ ràng hơn và tránh phải đảo chiều danh sách tiêu chí.

## 3. Chọn thuật toán và chạy tay

- **Thuật toán chọn:** **Merge Sort** (trộn đệ quy).
- **Lý do:**
  - Ổn định (stable) và đảm bảo $O(n \log n)$ cả ở trường hợp xấu nhất (không bị $O(n^2)$ như Quick Sort khi dữ liệu đã gần có thứ tự).
  - Với $n = 2.000$, số phép chia/trộn rất nhỏ, dễ dàng đạt tốc độ nhanh hơn nhiều so với ngưỡng 4 giây.

### Chạy tay kịch bản 1: `["giá tăng", "đánh giá giảm"]`
Danh sách hợp lệ ban đầu (đã tách `SP305`):
`[SP301(199, 4.5), SP302(149, 4.8), SP303(199, 4.9), SP304(149, 4.8), SP306(199, 4.5)]`

- Chia nửa trái: `[SP301, SP302, SP303]` -> tách `[SP301, SP302]` và `[SP303]`.
  - Trộn `[SP301]` và `[SP302]` -> `[SP302, SP301]`.
  - Trộn `[SP302, SP301]` và `[SP303]` -> `[SP302, SP303, SP301]`.
- Chia nửa phải: `[SP304, SP306]` -> trộn `[SP304]` và `[SP306]` -> `[SP304, SP306]`.
- Trộn hai nửa cuối cùng:
  - So `SP302(149, 4.8)` vs `SP304(149, 4.8)` -> hòa tiêu chí, `SP302 < SP304` -> lấy `SP302`.
  - So `SP303(199, 4.9)` vs `SP304(149, 4.8)` -> `149 < 199` -> lấy `SP304`.
  - So `SP303(199, 4.9)` vs `SP306(199, 4.5)` -> `4.9 > 4.5` -> lấy `SP303`.
  - So `SP301(199, 4.5)` vs `SP306(199, 4.5)` -> hòa tiêu chí, `SP301 < SP306` -> lấy `SP301`, sau đó `SP306`.
- Kết quả mã: `['SP302', 'SP304', 'SP303', 'SP301', 'SP306', 'Bỏ qua SP305: thiếu trường sold']`.

## 4. Bộ dữ liệu thử

| Đầu vào | Kết quả mong đợi | Kết quả chạy thật |
|---|---|---|
| `(["giá tăng", "đánh giá giảm"], products)` | `['SP302', 'SP304', 'SP303', 'SP301', 'SP306', 'Bỏ qua SP305: thiếu trường sold']` | Khớp (chạy `python bo_loc.py`) |
| `(["Bán chạy ", "giá tăng", "bán chạy"], products)` | `['SP304', 'SP301', 'SP306', 'SP302', 'SP303', 'Bỏ qua SP305: thiếu trường sold']` | Khớp (chạy `python bo_loc.py`) |
| `([], products)` | `['SP301', 'SP302', 'SP303', 'SP304', 'SP306', 'Bỏ qua SP305: thiếu trường sold']` | Khớp (chạy `python bo_loc.py`) |
| `(["giá tăng", "mới nhất"], products)` | `['Tiêu chí không hợp lệ: mới nhất']` | Khớp (chạy `python bo_loc.py`) |
| `(["giá tăng"], [SP301(199,4.5,120), SP306(199,4.5,120)])` | `['SP301', 'SP306']` | Khớp (`test_khong_tieu_chi_va_bang_nhau_theo_ma`) |
| `(["giá tăng", "đánh giá giảm", "bán chạy"], 2000 sp)` | Khớp `sorted(key=...)`, thời gian nhỏ hơn 4s | Khớp (`test_2000_san_pham`) |

## 5. Độ phức tạp

- **Thời gian (với $n$ sản phẩm, $c$ tiêu chí hợp lệ):**
  - Tốt nhất: $\Theta(n \log n)$ (mỗi phép so sánh tốn tối đa $O(c)$).
  - Xấu nhất: $O(c \cdot n \log n)$.
- **Không gian phụ:** $O(n)$ cho mảng tạm của Merge Sort và danh sách tách sản phẩm hợp lệ / dòng bỏ qua.

## 6. Nghiên cứu mở rộng: `sorted` với `key` và `reverse`

- **Tuple key thay comparator như thế nào:** Python so sánh tuple theo từng phần tử từ trái sang phải (lexicographical). Key `(price, -rating, -sold, code)` mã hóa sẵn chiều và thứ tự ưu tiên vào một khóa bất biến, giúp Timsort của CPython chạy trực tiếp ở tầng C.
- **Vì sao dùng số âm cho giảm dần:** Đảo dấu biến số thành `-x` làm cho `a < b` tương đương `-a > -b`.
- **Khi nào cách đó không dùng được:**
  - Kiểu chuỗi (`str`), `None`, `Decimal`/`float` đặc biệt (`NaN`, `-0.0`), hoặc trường cần đảo chiều theo bảng chữ cái ngược (không thể lấy `-` trên `str`).
  - Khi cần `reverse=True` cho toàn bộ tuple thì lại đảo chiều *mọi* trường (không thể trộn tăng/giảm tự do chỉ bằng `reverse`).

## Kết luận gửi nhóm
- **Dùng `sorted()` / `list.sort()` có sẵn:** Khi được phép dùng thư viện chuẩn, khóa là số/tuple đơn giản, cần hiệu năng cao nhất (xem kết quả ở `nghien_cuu.py`).
- **Dùng hàm tự viết:** Khi yêu cầu bài toán/đề thi cấm `sort()`/`sorted()`, cần luật so sánh tùy biến phức tạp (chuỗi giảm dần, logic null/thiếu trường đặc thù, hoặc kiểm soát chặt chẽ thuật toán).

Nguồn đã đọc:
- Tài liệu chuẩn Python: `Sorting HOW TO` (`key`, `reverse`, stability / Timsort), `timeit`.