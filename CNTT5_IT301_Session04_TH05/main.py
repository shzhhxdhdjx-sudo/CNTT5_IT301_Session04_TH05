"""Chương trình menu dòng lệnh lịch sử ví ZaloPay. Chạy: python main.py"""
from vi_dien_tu import make_txs, make_big_txs, money, balance, largest_spend, add_tx, benchmark, recursion_fails, net_loop

SIZES = (200, 400, 800)


def show_menu():
    """Có sẵn. In menu chính."""
    print()
    print("===== ZALOPAY - LỊCH SỬ VÍ =====")
    print("1. Xem số dư và khoản chi lớn nhất")
    print("2. Nạp hoặc chi")
    print("3. Nạp lịch sử dài (giả lập)")
    print("4. Đo đệ quy và vòng lặp")
    print("5. Thoát")


def summary(txs):
    """Chức năng 1: in "Số dư: <tiền> (tính bằng <cách>, <n> giao dịch)" và khoản chi lớn nhất."""
    bal, method = balance(txs)
    print(f"Số dư: {money(bal)} (tính bằng {method}, {len(txs)} giao dịch)")
    
    # Chỉ in khoản chi lớn nhất khi lịch sử không quá 500 giao dịch
    if len(txs) <= 500:
        largest = largest_spend(txs)
        if largest is not None:
            print(f"Khoản chi lớn nhất: {largest[0]} {money(largest[2])}")


def benchmark_menu():
    """Chức năng 4: bảng thời gian với n = 200, 400, 800 và kết quả thử đệ quy với 5.000 giao dịch."""
    rows = benchmark(SIZES)
    print("n | đệ quy (ms) | vòng lặp (ms)")
    for n, rec_ms, loop_ms in rows:
        print(f"{n} | {rec_ms:.3f} | {loop_ms:.3f}")
    
    # Kiểm tra RecursionError với 5000 giao dịch
    fails = recursion_fails(5000)
    if fails:
        print("Đệ quy với 5000 giao dịch: gặp RecursionError")
    else:
        print("Đệ quy với 5000 giao dịch: không gặp RecursionError")


def main():
    """Vòng lặp menu: đọc lựa chọn 1-5; lựa chọn sai in thông báo và hỏi lại."""
    txs = make_txs()
    
    while True:
        show_menu()
        choice = input("Chọn chức năng (1-5): ").strip()
        
        if choice == "1":
            summary(txs)
        elif choice == "2":
            # Nạp hoặc chi
            kind_input = input("Loại (NAP/CHI): ").strip()
            amount_input = input("Số tiền (đồng): ").strip()
            try:
                new_tx = add_tx(txs, kind_input, amount_input)
                bal = net_loop(txs)  # Dùng net_loop để an toàn
                print(f"Đã ghi {new_tx[0]}. Số dư: {money(bal)}")
            except ValueError as e:
                print(f"Lỗi: {e}")
        elif choice == "3":
            # Nạp lịch sử dài (giả lập) - tải lại lịch sử gốc + 20000 giao dịch giả lập
            txs.clear()
            txs.extend(make_txs())
            txs.extend(make_big_txs(20000))
            print(f"Đã nạp lịch sử {len(txs)} giao dịch.")
        elif choice == "4":
            benchmark_menu()
        elif choice == "5":
            print("Đã đăng xuất ví. Tạm biệt!")
            break
        else:
            print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.")


if __name__ == "__main__":
    main()
