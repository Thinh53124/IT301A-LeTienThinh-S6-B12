# Phân tích và thiết kế: dọn danh sách đơn tại chỗ

## 1. Input / Output
Hàm `remove_cancelled(orders)` nhận `orders` là list các bộ `(mã: str, trạng thái: str)`. Hàm sửa chính list đầu vào, giữ thứ tự đơn không hủy và trả về `int` là số đơn hủy đã xóa. Nếu list rỗng hoặc không có đơn hủy, hàm trả `0` và list không đổi. Nếu tất cả đơn đều hủy, hàm trả số phần tử ban đầu và list thành `[]`. Các trạng thái như `" cancelled "` được nhận diện nhờ `is_cancelled`; identity của list được giữ nguyên.

Hàm `keep_last(orders, k)` nhận `orders` là list và `k` là số nguyên. Hàm sửa chính list đầu vào để chỉ còn `k` phần tử cuối theo đúng thứ tự, rồi trả về `int` là số phần tử đã bỏ. Nếu `k >= len(orders)`, hàm trả `0` và list không đổi. Nếu `k <= 0`, hàm trả độ dài ban đầu và list thành `[]`. Với list rỗng, hàm trả `0`. Identity của list luôn được giữ.

Hàm `cleanup_message(orders, k)` nhận `orders` là list các bộ `(mã, trạng thái)` và `k` là số nguyên. Hàm lần lượt lọc đơn hủy rồi giữ `k` đơn cuối, sửa list tại chỗ và trả về chuỗi theo mẫu `Đã xóa X đơn hủy, bỏ Y đơn cũ, còn Z đơn.` Các trường hợp biên của hai bước được xử lý theo đúng thứ tự đó; `Z` là độ dài list sau cùng.

## 2. Vì sao duyệt rồi gọi `remove` bị sai và chậm
Xét cách cũ:
for order in orders:
    if is_cancelled(order[1]):
        orders.remove(order)

Chạy tay trên list ban đầu:
idx:    0       1       2       3       4       5       6
đơn:   GF1     GF2     GF3     GF4     GF5     GF6     GF7
       DONE    CANCEL  CANCEL  DONE    PEND    CANCEL  DONE

1. Iterator đọc `GF1`, rồi đọc `GF2` ở chỉ số 1. `remove(GF2)` xóa phần tử đó và dồn 5 tham chiếu phía sau sang trái. List thành `[GF1, GF3, GF4, GF5, GF6, GF7]`.
2. Iterator đã tăng chỉ số kế tiếp lên 2; tại chỉ số 2 giờ là `GF4`. Vì vậy `GF3` (đơn hủy liền sau `GF2`) bị bỏ qua.
3. Iterator đọc `GF5`, rồi `GF6`; xóa `GF6` dồn thêm 1 tham chiếu (`GF7`).
4. Kết quả sai còn sót `GF3`: `[GF1, GF3, GF4, GF5, GF7]`.

Chỉ tính số tham chiếu phần đuôi phải dịch do xóa, hai lần xóa đã dịch `5 + 1 = 6` tham chiếu. Ngoài ra, mỗi `remove` còn tìm phần tử từ đầu list. Khi có nhiều phần tử cần xóa, việc tìm và dồn lặp lại khiến thời gian xấu nhất là `O(n²)`.

## 3. Một lượt đọc, ghi đè tiến và sửa tại chỗ
`remove_cancelled` dùng hai chỉ số:
- `read_index` duyệt từng phần tử từ đầu đến cuối đúng một lần.
- `write_index` đánh dấu vị trí kế tiếp để ghi đơn không hủy; luôn có `write_index <= read_index`.
- Đơn hủy thì không ghi. Đơn còn lại được gán vào `orders[write_index]`, sau đó tăng `write_index`.
- Cuối lượt, phần từ `write_index` trở đi là đuôi thừa (các tham chiếu cũ hoặc trùng); `del orders[write_index:]` cắt đuôi, không tạo list mới.

Chạy tay trên ví dụ:
| `read_index` | Đơn đọc | Hành động            | `write_index` sau bước | Prefix hợp lệ      |
|--------------|---------|----------------------|------------------------|--------------------|
|            0 | GF1     | Ghi GF1 vào vị trí 0 |                      1 | GF1                |
|            1 | GF2     | Bỏ qua vì hủy        |                      1 | GF1                |
|            2 | GF3     | Bỏ qua vì hủy        |                      1 | GF1                |
|            3 | GF4     | Ghi GF4 vào vị trí 1 |                      2 | GF1, GF4           |
|            4 | GF5     | Ghi GF5 vào vị trí 2 |                      3 | GF1, GF4, GF5      |
|            5 | GF6     | Bỏ qua vì hủy        |                      3 | GF1, GF4, GF5      |
|            6 | GF7     | Ghi GF7 vào vị trí 3 |                      4 | GF1, GF4, GF5, GF7 |

Trước khi cắt đuôi, các vị trí từ 4 đến 6 không còn thuộc kết quả. Xóa đuôi làm list thành `[GF1, GF4, GF5, GF7]`; số bị xóa là `7 - 4 = 3`.

`keep_last` tính vị trí bắt đầu của `k` phần tử cuối rồi chép xuôi từ đó về đầu. Ở bước ghi chỉ số `i`, nguồn là `n - k + i`, luôn lớn hơn hoặc bằng đích `i`. Vì vậy thao tác không ghi đè lên phần tử nguồn chưa kịp đọc. Với ví dụ sau khi lọc, `n = 4`, `k = 3`: nguồn lần lượt là các chỉ số `1, 2, 3`, đích là `0, 1, 2`; sau đó cắt đuôi từ chỉ số 3, còn `[GF4, GF5, GF7]`.

## 4. Identity và cắt đuôi
Nếu viết `orders = [o for o in orders if not is_cancelled(o[1])]` bên trong hàm, phép gán chỉ làm biến cục bộ `orders` trỏ sang list mới. Alias của người gọi vẫn trỏ vào list cũ, nên `same is orders` ở phía người gọi vẫn là `True` nhưng list đó chưa được dọn; list mới cũng không được trả ra. Do đó cách này không đáp ứng yêu cầu tại chỗ. Cách triển khai dùng gán phần tử theo chỉ số và `del` trên chính list ban đầu, nên alias vẫn quan sát được kết quả.

Lệnh `del orders[write_index:]` bỏ `n - write_index` tham chiếu ở đuôi; vì xóa từ cuối list nên không cần dồn phần đuôi còn lại. Công việc của lệnh này là `O(n - write_index)` trong trường hợp xóa nhiều phần tử, tối đa `O(n)`. Nó không làm thay đổi Big-O tổng thể: lượt đọc/ghi đã là `O(n)`, và tổng độ dài đuôi bị bỏ cũng không quá `n`.

## 5. Bộ dữ liệu thử
Kết quả mong đợi được tính tay theo quy tắc lọc rồi giữ `k` cuối; kết quả thực tế dưới đây là đầu ra quan sát được khi chạy các trường hợp trên bài làm.

1. Đầu vào: `[GF1 DONE, GF2 CANCELLED, GF3 " cancelled ", GF4 DONE, GF5 PENDING, GF6 Cancelled, GF7 DONE]`; xóa đơn hủy rồi giữ 3 đơn cuối. Kết quả mong đợi: xóa 3 đơn hủy, bỏ 1 đơn cũ, còn `[GF4, GF5, GF7]`. Kết quả chạy thật: `(3, 1, [('GF4', 'DONE'), ('GF5', 'PENDING'), ('GF7', 'DONE')])`.

2. Đầu vào: `[('A', 'DONE')]`; gọi `remove_cancelled` sau khi lưu alias. Kết quả mong đợi: xóa 0 đơn, list không đổi và alias vẫn cùng list. Kết quả chạy thật: `(0, [('A', 'DONE')], True)`.

3. Đầu vào: `[('A', 'CANCELLED'), ('B', 'cancelled')]`; gọi `remove_cancelled` sau khi lưu alias. Kết quả mong đợi: xóa 2 đơn, list thành `[]` và alias vẫn cùng list. Kết quả chạy thật: `(2, [], True)`.

4. Đầu vào: ví dụ 7 đơn; lưu alias, xóa đơn hủy rồi gọi `keep_last(..., 2)`. Kết quả mong đợi: xóa 3 đơn hủy, bỏ 2 đơn cũ, còn `[GF5, GF7]` và alias vẫn cùng list. Kết quả chạy thật: `(2, [('GF5', 'PENDING'), ('GF7', 'DONE')], True)`.

5. Đầu vào: `[1, 2, 3]`; gọi `keep_last(..., 5)`. Kết quả mong đợi: bỏ 0 phần tử, list vẫn là `[1, 2, 3]`. Kết quả chạy thật: `(0, [1, 2, 3])`.

6. Đầu vào: `[1, 2, 3]`; gọi `keep_last(..., 0)`. Kết quả mong đợi: bỏ 3 phần tử, list thành `[]`. Kết quả chạy thật: `(3, [])`.

7. Đầu vào: `[1, 2]`; gọi `keep_last(..., -4)`. Kết quả mong đợi: bỏ 2 phần tử, list thành `[]`. Kết quả chạy thật: `(2, [])`.

8. Đầu vào: 200.000 đơn, trạng thái hủy khi `index % 3 == 0`, `k=1000`. Kết quả mong đợi: xóa 66667 đơn hủy, bỏ 132333 đơn cũ, còn 1000 đơn; mã đơn đầu là `GF198500`, mã cuối là `GF199999`. Kết quả chạy thật: `('Đã xóa 66667 đơn hủy, bỏ 132333 đơn cũ, còn 1000 đơn.', 'GF198500', 'GF199999', 1000)`.

## 6. Độ phức tạp
Với `n` là số đơn trước khi dọn:

Bản cũ (duyệt và gọi `remove` cho từng đơn hủy): thời gian xấu nhất `O(n²)`, vì mỗi lần xóa có thể tìm và dồn `O(n)` phần tử, lặp tối đa `n` lần. Bộ nhớ phụ là `O(1)`, ngoài các tham chiếu tạm thời của iterator.

Hàm `remove_cancelled`: thời gian `O(n)`, vì mỗi đơn được kiểm tra một lần và số phần tử cắt ở đuôi không quá `n`. Bộ nhớ phụ là `O(1)`, dùng các chỉ số và một tham chiếu phần tử tạm.

Hàm `keep_last`: thời gian `O(k + (n-k)) = O(n)` khi `0 <= k <= n`, vì chép `k` phần tử và bỏ tối đa `n-k` phần tử ở đuôi. Nếu `k >= n`, thời gian là `O(1)`; nếu `k <= 0`, việc cắt list tốn tối đa `O(n)`. Bộ nhớ phụ là `O(1)`, không tạo list mới.
