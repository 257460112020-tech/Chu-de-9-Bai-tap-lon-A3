# Hệ Thống Quản Lý Cây Gia Phả Đa Thế Hệ — Chủ Đề 09 (BAM107)

Bài tập lớn học phần **Thuật toán và cấu trúc dữ liệu (BAM107)** — **Chủ đề 09: Cây gia phả đa thế hệ**. Chương trình được cài đặt bằng Python kết hợp giao diện **Tkinter**, hỗ trợ quản lý thành viên đa thế hệ, tra cứu theo mã hoặc năm sinh, chặn vòng lặp quan hệ tổ tiên, xác định quan hệ họ hàng, sinh dữ liệu quy mô lớn và đo thực nghiệm hiệu năng kèm biểu đồ trực quan.

---

## Mục lục

- [Tổng quan bài toán và chức năng](#tổng-quan-bài-toán-và-chức-năng)
- [Cấu trúc dữ liệu và thuật toán cốt lõi](#cấu-trúc-dữ-liệu-và-thuật-toán-cốt-lõi)
- [Cấu trúc thư mục dự án](#cấu-trúc-thư-mục-dự-án)
- [Cài đặt và chạy chương trình](#cài-đặt-và-chạy-chương-trình)
- [Kiểm thử và thực nghiệm hiệu năng](#kiểm-thử-và-thực-nghiệm-hiệu-năng)
- [Phân công nhóm và hồ sơ nộp bài](#phân-công-nhóm-và-hồ-sơ-nộp-bài)

---

## Tổng quan bài toán và chức năng

Mỗi thành viên trong cây gia phả gồm mã định danh (`pid`), họ tên (`name`), năm sinh (`birth_year`) và liên kết cha/mẹ (`parent_id`), phân tầng theo từng thế hệ (`Đời 1`, `Đời 2`, ...). Giao diện **Tkinter** tích hợp đầy đủ các chức năng chính của chủ đề:

1. **Vẽ / In cây gia phả:** Hiển thị cấu trúc cây dạng phân nhánh trên tab *Kết Quả & Cây Văn Bản* và vẽ sơ đồ phân tầng theo từng đời trên tab *Sơ Đồ Cây Trực Quan*.
2. **Tìm người (BST / Năm sinh):** Tra cứu thành viên theo mã thông qua cây tìm kiếm nhị phân (`PersonBST`) hoặc tìm người theo năm sinh trong một đời xác định.
3. **Thêm Thủy tổ / Thêm con:** Khởi tạo nút gốc hoặc thêm thành viên mới, sắp xếp danh sách con theo năm sinh tăng dần (trùng năm sinh xếp tăng dần theo mã).
4. **Kiểm tra chặn vòng lặp tổ tiên:** Kiểm tra tính hợp lệ trước khi gắn quan hệ cha/con nhằm ngăn tạo chu trình trong cây.
5. **In danh sách theo từng đời:** Duyệt theo chiều rộng (BFS) bằng hàng đợi tự cài đặt (`CustomQueue`) để liệt kê thành viên theo từng thế hệ.
6. **Tổ tiên, Hậu duệ & Anh chị em:** Liệt kê danh sách tổ tiên trực hệ, anh chị em và đếm số hậu duệ bằng đệ quy.
7. **Tổ tiên chung & Quan hệ 2 người:** Tìm tổ tiên chung gần nhất (`LCA`) bằng đệ quy và xác định quan hệ họ hàng giữa hai thành viên.
8. **Sinh dữ liệu lớn ($10^3 - 10^5$):** Sinh cây gia phả giả lập với `seed` cố định trong miền kích thước từ $10$ đến $100.000$ người.
9. **Chạy Thực nghiệm & 3 Biểu đồ:** Đo thời gian duyệt theo mức (BFS) và duyệt đệ quy (DFS) với $N$ tăng gấp đôi từ $1.000$ đến $100.000$ (mỗi mốc đo tối thiểu 5 lần, lấy giá trị nhỏ nhất), in bảng kết quả và lưu ảnh `bieu_do_thuc_nghiem.png` gồm 3 biểu đồ:
   - Hình cây gia phả theo từng đời
   - Biểu đồ cột số người mỗi đời ($N = 10.000$)
   - Biểu đồ so sánh thời gian duyệt theo mức và duyệt đệ quy theo số người $N$

---

## Cấu trúc dữ liệu và thuật toán cốt lõi

- **`PersonNode` và `FamilyTree`:** Tổ chức cây gia phả đa thế hệ theo mô hình liên kết cha (`parent`), con đầu (`first_child`) và anh/chị/em kế tiếp (`next_sibling`), kèm kiểm tra chặn vòng lặp quan hệ.
- **`CustomQueue`:** Hàng đợi tự cài đặt (`enqueue`, `dequeue`, `is_empty`) phục vụ thuật toán duyệt theo từng đời (BFS theo mức).
- **`PersonBST`:** Cây nhị phân tìm kiếm theo mã người (`pid`) hỗ trợ chèn và tìm kiếm thành viên.
- **Đệ quy:** Đếm hậu duệ (`count_descendants`), tính độ sâu cây (`get_tree_depth`), tìm tổ tiên chung gần nhất (`find_lca_recursive`) và in/duyệt cấu trúc cây (`render_tree_text`).
- **Sắp xếp và Tìm kiếm nhị phân:** Sắp xếp trộn (`merge_sort_persons`) theo `(birth_year, pid)` và tìm kiếm nhị phân (`binary_search_by_year`) theo năm sinh trong từng đời.

---

## Cấu trúc thư mục dự án

```text
GIA-PHA-DIEN-TU/
├── README.md                    # Tài liệu hướng dẫn dự án
├── gia_pha_chu_de_09.py         # Chương trình chính (Cấu trúc dữ liệu, thuật toán, GUI Tkinter, thực nghiệm)
├── bieu_do_thuc_nghiem.png      # Ảnh xuất ra từ chức năng 9 (khi chạy thực nghiệm)
└── frontend/                    # Các tài nguyên / giao diện khác của dự án (nếu có)
