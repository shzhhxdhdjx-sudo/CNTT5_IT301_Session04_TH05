"""Nghiệp vụ lịch sử giao dịch ví ZaloPay của một người dùng.

Mỗi giao dịch là một list: [mã giao dịch, loại "NAP" hoặc "CHI", số tiền (đồng)]. Lịch sử xếp theo thời gian.
Số dư = tổng NAP - tổng CHI. Có hai cách cài: ĐỆ QUY (theo chỉ số, không cắt list) và VÒNG LẶP.
"""
import timeit
import sys

RECURSION_SAFE = 500           # lịch sử dài hơn mức này thì không dùng bản đệ quy
SAMPLE_TXS = [
    ["ZP001", "NAP", 500000], ["ZP002", "CHI", 45000], ["ZP003", "CHI", 120000],
    ["ZP004", "NAP", 200000], ["ZP005", "CHI", 89000], ["ZP006", "CHI", 35000],
]


def make_txs():
    """Có sẵn. Trả về bản sao lịch sử mẫu."""
    return [t[:] for t in SAMPLE_TXS]


def make_big_txs(n):
    """Có sẵn. Lịch sử giả lập n giao dịch."""
    return [[f"ZP{k}", "NAP" if k % 3 == 0 else "CHI", 1000 + k % 9 * 1000] for k in range(n)]


def money(amount):
    """Có sẵn. 411000 -> "411.000đ"."""
    return f"{amount:,}".replace(",", ".") + "đ"


def net_rec(txs, i=0):
    """Số dư của txs[i:]. Đệ quy theo chỉ số i (không cắt list), không vòng lặp.
    
    Trường hợp cơ sở: i >= len(txs) -> 0
    Bước đệ quy: (+số tiền nếu NAP, -số tiền nếu CHI) + net_rec(txs, i+1)
    """
    # Trường hợp cơ sở: đã hết giao dịch
    if i >= len(txs):
        return 0
    
    # Xử lý giao dịch tại vị trí i
    kind = txs[i][1]
    amount = txs[i][2]
    value = amount if kind == "NAP" else -amount
    
    # Bước đệ quy
    return value + net_rec(txs, i + 1)


def net_loop(txs):
    """Số dư, viết bằng vòng lặp."""
    total = 0
    for tx in txs:
        kind = tx[1]
        amount = tx[2]
        if kind == "NAP":
            total += amount
        elif kind == "CHI":
            total -= amount
    return total


def balance(txs):
    """Trả về bộ (số dư, "đệ quy" hoặc "vòng lặp"): dùng net_rec khi len(txs) <= RECURSION_SAFE, ngược lại dùng net_loop."""
    if len(txs) <= RECURSION_SAFE:
        return (net_rec(txs), "đệ quy")
    else:
        return (net_loop(txs), "vòng lặp")


def largest_spend(txs, i=0):
    """Khoản CHI lớn nhất trong txs[i:] (giao dịch, list) hoặc None; bằng nhau lấy khoản đứng trước.
    Đệ quy theo chỉ số, không vòng lặp, không max().
    
    Trường hợp cơ sở: i >= len(txs) -> None
    Bước đệ quy: so sánh giao dịch tại i (nếu là CHI) với kết quả của largest_spend(txs, i+1)
    """
    # Trường hợp cơ sở
    if i >= len(txs):
        return None
    
    # Lấy kết quả từ phần còn lại
    rest_result = largest_spend(txs, i + 1)
    
    # Xử lý giao dịch hiện tại
    current_tx = txs[i]
    current_kind = current_tx[1]
    current_amount = current_tx[2]
    
    # Nếu không phải CHI, trả về kết quả phần còn lại
    if current_kind != "CHI":
        return rest_result
    
    # Nếu phần còn lại không có CHI nào, trả về giao dịch hiện tại
    if rest_result is None:
        return current_tx
    
    # So sánh số tiền: bằng nhau lấy khoản đứng trước (current_tx)
    if current_amount >= rest_result[2]:
        return current_tx
    else:
        return rest_result


def add_tx(txs, kind_text, amount_text):
    """Ghi giao dịch vào cuối lịch sử, mã "ZP" + số thứ tự 3 chữ số; trả về giao dịch. Lỗi (lịch sử giữ nguyên):
    "Loại phải là NAP hoặc CHI", "Số tiền phải là số nguyên dương", "Số dư không đủ: còn <tiền>"."""
    # Chuẩn hóa loại
    kind = kind_text.strip().upper()
    if kind not in ("NAP", "CHI"):
        raise ValueError("Loại phải là NAP hoặc CHI")
    
    # Chuẩn hóa và kiểm tra số tiền
    amount_text = amount_text.strip()
    try:
        amount = int(amount_text)
    except ValueError:
        raise ValueError("Số tiền phải là số nguyên dương")
    
    if amount <= 0:
        raise ValueError("Số tiền phải là số nguyên dương")
    
    # Kiểm tra số dư nếu là CHI
    current_balance = net_loop(txs)  # Dùng vòng lặp để an toàn
    if kind == "CHI" and amount > current_balance:
        raise ValueError(f"Số dư không đủ: còn {money(current_balance)}")
    
    # Tạo mã giao dịch mới
    next_num = len(txs) + 1
    code = f"ZP{next_num:03d}"
    
    # Thêm vào lịch sử
    new_tx = [code, kind, amount]
    txs.append(new_tx)
    return new_tx


def benchmark(sizes, number=20):
    """Với từng n trong sizes, trên make_big_txs(n): đo bằng timeit một lần net_rec và net_loop (ms).
    Trả về list bộ (n, ms đệ quy, ms vòng lặp)."""
    results = []
    for n in sizes:
        txs = make_big_txs(n)
        
        # Đo net_rec
        rec_time = timeit.timeit(lambda: net_rec(txs), number=number) * 1000 / number
        
        # Đo net_loop
        loop_time = timeit.timeit(lambda: net_loop(txs), number=number) * 1000 / number
        
        results.append((n, round(rec_time, 3), round(loop_time, 3)))
    
    return results


def recursion_fails(n):
    """True nếu net_rec trên make_big_txs(n) gặp RecursionError, False nếu chạy được."""
    txs = make_big_txs(n)
    try:
        net_rec(txs)
        return False
    except RecursionError:
        return True
