# OS_VME_13 — Mô phỏng thay thế trang

Nhóm so sánh bốn thuật toán trên cùng chuỗi tham chiếu. Mỗi bước hiển thị các frame, Hit hoặc Fault và trang bị thay nếu có.

| Thành viên | Nhánh | Thuật toán | Tệp phụ trách | Issues |
|---|---|---|---|---|
| Sang | sang-fifo | FIFO | fifo.js, input.js, test-fifo.js, index.html | #10 #11 #12 |
| Huy | huy-lru | LRU | lru.js, frames.js, test-lru.js | #1 #2 #3 |
| Dũng | dung-opt | OPT | opt.js, stats.js, test-opt.js | #4 #5 #6 |
| Tài | tai-second-chance | Second-Chance | second-chance.js, comparison.js, test-clock.js | #7 #8 #9 |

## Quy trình

1. Dùng tài khoản của mình. Chạy git fetch origin và git switch tên-nhánh tương ứng.
2. Chỉ dùng git add với tệp đã làm. Kiểm tra git diff --cached trước khi commit. Ghi mã Issue trong commit và push lên nhánh của mình.
3. Cập nhật Pull Request về main với kết quả kiểm thử. Nếu đã có PR đang mở, các commit mới trên cùng nhánh tự được thêm vào PR đó.
4. Rà soát thay đổi và kiểm thử trước khi gộp. Giữ nhánh để dùng cho lần tiếp theo.

## Kiểm thử chung

Chuỗi 7 0 1 2 0 3 0 4 2 3 0 3 2 với 3 frame trống cho số lỗi dự kiến FIFO 10, LRU 9, OPT 7, Second-Chance 9. Trang bị thay để trống khi Hit hoặc nạp vào frame trống.

Các tệp mã nguồn trong bảng là kế hoạch phân công. Mỗi người tự commit phần đã thực hiện.
