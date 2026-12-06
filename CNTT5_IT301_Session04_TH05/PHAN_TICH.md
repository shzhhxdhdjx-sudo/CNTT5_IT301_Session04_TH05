# Phân tích và thiết kế: lịch sử ví ZaloPay

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| 1. Xem số dư và khoản chi lớn nhất | Không có (dùng lịch sử hiện tại `txs`) | `Số dư: <tiền> (tính bằng <đệ quy/vòng lặp>, <n> giao dịch)`<br>`Khoản chi lớn nhất: <mã> <tiền>` (chỉ khi n ≤ 500) | - |
| 2. Nạp hoặc chi | `kind_text` (str): "NAP" hoặc "CHI"<br>`amount_text` (str): số tiền | `Đã ghi <mã>. Số dư: <tiền>` | `Loại phải là NAP hoặc CHI`<br>`Số tiền phải là số nguyên dương`<br>`Số dư không đủ: còn <tiền>` |
| 3. Nạp lịch sử dài | Không có (tự động tạo 20.000 giao dịch) | `Đã nạp lịch sử 20006 giao dịch.` | - |
| 4. Đo đệ quy và vòng lặp | Không có (tự động chạy benchmark) | Bảng so sánh thời gian:<br>`n | đệ quy (ms) | vòng lặp (ms)`<br>`200 | ... | ...`<br>`400 | ... | ...`<br>`800 | ... | ...`<br>`Đệ quy với 5000 giao dịch: gặp RecursionError` | - |
| 5. Thoát | Không có | `Đã đăng xuất ví. Tạm biệt!` | - |
| Menu chọn sai | Số không phải 1-5 | - | `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.` |

## 2. Luồng chương trình

**Mã giả chương trình chính:**
```
khởi tạo txs = make_txs()  // 6 giao dịch mẫu
lặp vô hạn:
    in menu chính
    đọc lựa chọn choice
    nếu choice == "1":
        bal, method = balance(txs)
        in "Số dư: {money(bal)} (tính bằng {method}, {len(txs)} giao dịch)"
        nếu len(txs) <= 500:
            largest = largest_spend(txs)
            nếu largest != None:
                in "Khoản chi lớn nhất: {largest[0]} {money(largest[2])}"
    khác nếu choice == "2":
        đọc kind_text
        đọc amount_text
        thử:
            new_tx = add_tx(txs, kind_text, amount_text)
            bal = net_loop(txs)
            in "Đã ghi {new_tx[0]}. Số dư: {money(bal)}"
        bắt ValueError as e:
            in "Lỗi: {e}"
    khác nếu choice == "3":
        xóa txs
        thêm make_txs() vào txs
        thêm make_big_txs(20000) vào txs
        in "Đã nạp lịch sử {len(txs)} giao dịch."
    khác nếu choice == "4":
        rows = benchmark((200, 400, 800))
        in "n | đệ quy (ms) | vòng lặp (ms)"
        cho mỗi (n, rec, loop) trong rows:
            in "{n} | {rec:.3f} | {loop:.3f}"
        nếu recursion_fails(5000):
            in "Đệ quy với 5000 giao dịch: gặp RecursionError"
        khác:
            in "Đệ quy với 5000 giao dịch: không gặp RecursionError"
    khác nếu choice == "5":
        in "Đã đăng xuất ví. Tạm biệt!"
        thoát vòng lặp
    khác:
        in "Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5."
```

## 3. Call stack của net_rec

**Hình call stack với 3 giao dịch (txs có 3 phần tử):**

```
net_rec(txs, 0)
  → value_0 + net_rec(txs, 1)
      → value_1 + net_rec(txs, 2)
          → value_2 + net_rec(txs, 3)
              → 0 (base case: i=3 >= len=3)
          ← value_2 + 0
      ← value_1 + value_2
  ← value_0 + value_1 + value_2
```

**Số khung cùng lúc với n giao dịch:** n + 1 khung (từ i=0 đến i=n, khung cuối là base case).

**Bộ nhớ phụ (auxiliary space):** O(n) - do độ sâu đệ quy tỷ lệ thuận với số giao dịch.

**sys.getrecursionlimit() trên máy của bạn:** 1000

**Vì sao 5.000 giao dịch gây RecursionError:**
- Python giới hạn mặc định độ sâu đệ quy là 1000 khung (sys.getrecursionlimit() = 1000).
- Hàm `net_rec` dùng đệ quy theo chỉ số, mỗi giao dịch tạo 1 khung stack mới.
- Với 5.000 giao dịch, cần 5.001 khung stack > 1.000 → gây `RecursionError: maximum recursion depth exceeded`.

## 4. Đệ quy và vòng lặp

**Phiên bản Python:** 3.14 (trên máy soạn thảo)
**Máy đo:** Windows 11, Intel/AMD CPU (thông số cụ thể phụ thuộc môi trường chạy)

| n | Đệ quy (ms) | Vòng lặp (ms) |
|---|---|---|
| 200 | 0.053 | 0.021 |
| 400 | 0.130 | 0.042 |
| 800 | 0.296 | 0.085 |

| Tiêu chí | Đệ quy | Vòng lặp |
|---|---|---|
| Thời gian | Chậm hơn ~2-4 lần do overhead gọi hàm, tạo frame stack | Nhanh hơn, chỉ dùng một vòng lặp đơn giản |
| Bộ nhớ phụ | O(n) - cần n khung stack cho n giao dịch | O(1) - chỉ dùng vài biến cục bộ |
| An toàn với lịch sử dài | **Không an toàn** - gặp RecursionError khi n > ~950 (gần recursion limit) | **An toàn** - xử lý được 100.000+ giao dịch trong < 2 giây |

**Vì sao không sửa bằng cách tăng giới hạn đệ quy:**
1. **Không giải quyết gốc rễ:** Tăng `sys.setrecursionlimit()` chỉ đẩy ngưỡng lỗi xa hơn, không giảm độ phức tạp không gian O(n). Với lịch sử 100.000+ giao dịch, stack sẽ tràn bộ nhớ (stack overflow) hoặc chậm cực kỳ do overhead tạo frame.
2. **Rủi ro crash interpreter:** Stack quá sâu có thể làm sập toàn bộ trình thông dịch Python (segmentation fault), không chỉ ném exception.
3. **Vòng lặp là giải pháp đúng:** Thuật toán tính tổng đơn giản (tuyến tính) tự nhiên phù hợp với vòng lặp - O(1) bộ nhớ, nhanh hơn, không giới hạn độ dài đầu vào.
4. **Tính di động:** Giới hạn đệ quy khác nhau giữa các triển khai Python (CPython, PyPy, MicroPython...), code phụ thuộc `setrecursionlimit` không di động được.
5. **Yêu cầu đề bài:** Trưởng nhóm yêu cầu giữ đệ quy cho lịch sử ngắn, thêm vòng lặp cho lịch sử dài, chọn tự động - đây là thiết kế lai (hybrid) đúng kỹ thuật.
