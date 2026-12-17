import random
import time
import sys
import threading
import tkinter as tk
from tkinter import ttk, messagebox

sys.setrecursionlimit(500000)


class PersonNode:
    """Nút thành viên trong cây gia phả (Cn trưởng  - em kế)  đồng thời là nút trong BST theo mã (pid)"""
    
    def __init__(self, pid, name, birth_year, parent_id=None):
        self.pid = pid
        self.name = name
        self.birth_year = birth_year
        self.parent_id = parent_id
        self.parent = None
        self.first_child = None
        self.next_sibling = None
        self.bst_left = None
        self.bst_right = None


class CustomQueue:
    """Hàng đợi tự cài đặt  bằng danh sách liên kết đơn cho duyệt theo từng đời (BFS) """
    
    class _QNode:
        def __init__(self, data):
            self.data = data
            self.next = None

    def __init__(self):
        self.head = None
        self.tail = None
        self._size = 0

    def is_empty(self): #kiểm tra hàng đợi có rỗng không
        return self._size == 0 #trả về True nếu không có phần tử nào

    def enqueue(self, item): #euqueue: thêm người mới vào cuối hàng đợi 
        new_node = self._QNode(item)
        if self.tail:
            self.tail.next = new_node
        else:
            self.head = new_node
            self.tail = new_node
        self._size += 1 

    def dequeue(self): #dequeue: không có tham số item vì hàm dùng để rút người đầu hàng, không truyền dữ liệu vào
        if self.is_empty():
            return None
        val = self.head.data
        self.head = self.head.next
        
        #Trường hợp rút người cuối khiến hàng đợi trống
        if self.head is None:
            self.tail = None
        self._size -= 1
        return val


class PersonBST:
    """Cây nhị phân tìm kiếm (BST) tự cài đặt, khóa là mã thành viên (pid)"""
    def __init__(self):
        self.root = None

    def insert(self, node):
        if self.root is None:
            self.root = node
            return True
        curr = self.root
        while True:
            if node.pid == curr.pid:
                return False
            elif node.pid < curr.pid:
                if curr.bst_left is None:
                    curr.bst_left = node
                    return True
                curr = curr.bst_left
            else:
                if curr.bst_right is None:
                    curr.bst_right = node
                    return True
                curr = curr.bst_right

    def search(self, pid):
        curr = self.root
        while curr is not None:
            if pid == curr.pid:
                return curr
            elif pid < curr.pid:
                curr = curr.bst_left
            else:
                curr = curr.bst_right
        return None


def merge_sort_persons(arr):
    """Sắp xếp danh sách người tăng dần theo năm sinh(xét theo pid nếu trùng năm sinh) bằng sắp xếp trộn"""
    if len(arr) <= 1: #0 hoặc 1 người thì mặc định đã có thứ tự
        return arr
    #Cắt đôi mảng tại vị trí giữa
    mid = len(arr) // 2
    left = merge_sort_persons(arr[:mid])
    right = merge_sort_persons(arr[mid:])
    res = [] #danh sách chứa kết quả sau khi trộn
    i = j = 0 #hai con trỏ duyệt nửa trái (i) và nửa phải (j)
    while i < len(left) and j < len(right): #lặp khi cả hai nửa đều còn phần tử
        if (left[i].birth_year, left[i].pid) <= (right[j].birth_year, right[j].pid):
            res.append(left[i]) #thêm vào cuối danh sách
            i += 1 #tiến con trỏ nửa trái lên 1
        else:
            res.append(right[j]) 
            j += 1 #tiến con trỏ nửa phải lên 1
    res.extend(left[i:]) #nối nốt các phần tử còn dư vào cuối danh sách (nửa đã duyệt hết cho lát cắt rỗng)
    res.extend(right[j:])
    return res #trả về danh sách đã sắp xếp


def binary_search_by_year(sorted_arr, target_year):
    n = len(sorted_arr)
    low, high = 0, n - 1
    first_idx = -1
    while low <= high:
        mid = (low + high) // 2
        if sorted_arr[mid].birth_year == target_year:
            first_idx = mid
            high = mid - 1
        elif sorted_arr[mid].birth_year < target_year:
            low = mid + 1
        else:
            high = mid - 1
    if first_idx == -1:
        return []
    results = []
    idx = first_idx
    while idx < n and sorted_arr[idx].birth_year == target_year:
        results.append(sorted_arr[idx])
        idx += 1
    return results


class FamilyTree:
    """Cây gia phả đa thế hệ (con trưởng - em kế) + BST + thuật toán đệ quy, BFS. sắp xếp và tìm kiếm"""
    
    def __init__(self):
        self.root = None
        self.bst = PersonBST()
        self.total_nodes = 0

    def find_person(self, pid):
        return self.bst.search(pid)

    def is_ancestor(self, ancestor_node, target_node):
        curr = target_node
        while curr is not None:
            if curr == ancestor_node:
                return True
            curr = curr.parent
        return False

    def add_person(self, pid, name, birth_year, parent_id=None):
        if self.find_person(pid) is not None:
            return False, f"Lỗi: Mã {pid} đã tồn tại!"
        new_node = PersonNode(pid, name, birth_year, parent_id)
        if parent_id is None:
            if self.root is not None:
                return False, "Lỗi: Cây đã có Thủy tổ, vui lòng nhập mã Cha/Mẹ!"
            self.root = new_node
            self.bst.insert(new_node)
            self.total_nodes += 1
            return True, f"Đã thêm Thủy tổ: {name} (Mã {pid})."
        parent_node = self.find_person(parent_id)
        if parent_node is None:
            return False, f"Lỗi: Không tìm thấy Cha/Mẹ có mã {parent_id}!"
        if pid == parent_id or self.is_ancestor(new_node, parent_node):
            return False, "Lỗi: Phát hiện vòng lặp quan hệ huyết thống!"
        new_node.parent = parent_node
        self.bst.insert(new_node)
        self._insert_child_sorted(parent_node, new_node)
        self.total_nodes += 1
        return True, f"Đã thêm {name} (Mã {pid}) làm con của {parent_node.name}."

    def _insert_child_sorted(self, parent, new_child):
        key_new = (new_child.birth_year, new_child.pid)
        if parent.first_child is None:
            parent.first_child = new_child
            return
        first = parent.first_child
        if key_new < (first.birth_year, first.pid):
            new_child.next_sibling = first
            parent.first_child = new_child
            return
        curr = first
        while curr.next_sibling is not None and (curr.next_sibling.birth_year, curr.next_sibling.pid) < key_new:
            curr = curr.next_sibling
        new_child.next_sibling = curr.next_sibling
        curr.next_sibling = new_child

    def attach_existing_as_child(self, child_id, new_parent_id):
        child = self.find_person(child_id)
        new_parent = self.find_person(new_parent_id)
        if not child or not new_parent:
            return False, "Không tìm thấy người dùng."
        if child == new_parent or self.is_ancestor(child, new_parent):
            return False, f"CHẶN VÒNG LẶP: {child.name} đang là tổ tiên của {new_parent.name}!"
        return True, "Hợp lệ."

   
    def count_descendants(self, node):
         """Đếm số hậu duệ bằng đệ quy"""
        if node is None: #điều kiện dừng, nút rỗng thì không có hậu duệ
            return 0
        
        count = 0 #bộ đếm, là kết quả khi node không có con
        child = node.first_child #trỏ tới người con đầu tiên của node
        while child is not None: #duyệt qua tất cả các con của node
            count += 1 + self.count_descendants(child) #cộng 1(chính người con đó) và hậu duệ của người con đó
            child = child.next_sibling #chuyển sang người con kế tiếp
        return count #trả về tổng số hậu duệ của node

    def get_tree_depth(self, node):
        """tính độ sâu bằng đệ quy"""
        if node is None: #điều kiện dừng: nút rỗng có độ sâu bằng 0
            return 0
        
        max_child_depth = 0 #lưu độ sâu lớn nhất trong các nhánh con của node
        child = node.first_child #trỏ tới người con đầu tiên của node
        while child is not None: #duyệt qua tất cả các con của node
            d = self.get_tree_depth(child) #tính độ sâu của các nhánh con hiện tại bằng đệ quy
            if d > max_child_depth: #nếu nhánh con có độ sâu lớn hơn mức lớn nhất hiện tại
                max_child_depth = d #cập nhật lại độ sâu lớn nhất
            child = child.next_sibling #chuyển sang người con kế tiếp (cuối danh sách là None)
        return 1 + max_child_depth #cộng 1 (tính chính node hiện tại) với nhánh con sâu nhất

    def _get_node_level(self, node):
        if node.parent is None:
            return 1
        return 1 + self._get_node_level(node.parent)

    def find_lca_recursive(self, curr, u, v):
        """Tìm tổ tiên chung gần nhất (LCA) bằng đệ quy"""
        if curr is None or curr == u or curr == v:
            #diều kiện dừng: nhánh rỗng -> báo không tìm thấy; gặp u hoặc v -> trả về (LCA nếu nút kia ở bên dưới, hoặc báo lên cha)
            return curr
        
        found_count = 0 #bộ đếm, đếm số nhánh con tìm thấy u, v hoặc LCA
        temp_lca = None #biến phụ lưu kết quả khác None từ nhánh con (khi mới tìm thấy ở 1 nhánh)
        child = curr.first_child #trỏ tới người con đầu tiên của curr
        while child is not None: #duyệt qua tất cả các con của curr
            res = self.find_lca_recursive(child, u, v) #tìm u,v (hoặc LCA) trong nhánh con hiện tại
            if res is not None: #nếu nhánh con này có tìm thấy kết quả
                found_count += 1 #tăng số nhánh con tìm thấy lên 1
                temp_lca = res #ghi nhận kết quả để truyền ngược lên cha nếu cần
            child = child.next_sibling #chuyển sang người con kế tiếp (cuối danh sách là None)
        
        if found_count >= 2: #u và v nằm ở 2 nhánh con khác nhau -> curr = LCA
            return curr
        return temp_lca #trả về kết quả của nhánh duy nhất tìm thấy (hoặc None nếu không thấy)

    def render_tree_text(self, node=None, prefix="", is_last=True, lines=None):
        if lines is None:
            lines = []
            node = self.root
            if node is None:
                return "Cây gia phả trống."
        connector = "└── " if is_last else "├── "
        if node == self.root:
            lines.append(f"[Đời 1] {node.name} ({node.birth_year}) - Mã: {node.pid}")
        else:
            lines.append(f"{prefix}{connector}{node.name} ({node.birth_year}) - Mã: {node.pid}")
        new_prefix = prefix + ("    " if is_last else "│   ")
        child = node.first_child
        while child is not None:
            next_sib = child.next_sibling
            self.render_tree_text(child, new_prefix, next_sib is None, lines)
            child = next_sib
        return "\n".join(lines)

    def traverse_by_generations(self):
        """Thuật toán duyệt theo từng đời (BFS theo mức)"""
        if self.root is None:
            return []
        generations = []
        q = CustomQueue()
        q.enqueue((self.root, 0)) #đưa cụ tổ kèm theo chỉ số đời 0 vào queue
        while not q.is_empty(): #lặp chừng nào hàng đợi còn người
            curr, gen_idx = q.dequeue() lấy người ở đầu hàng kèm chỉ số đời ra
            if len(generations) <= gen_idx: #nếu chưa có list cho chỉ số đời cây
                generations.append([]) #tạo thêm list rỗng cho đời mới
            generations[gen_idx].append(curr) #thêm người đó vào list của đời tương ứng
            
            child = curr.first_child #trỏ tới người con đầu tiên của curr
            while child is not None: #duyệt qua tất cả các con của person
                q.enqueue((child, gen_idx + 1)) #đưa con kèm chỉ số đời tiếp theo vào cuối hàng đợi
                child = child.next_sibling #chuyển sang người con kế tiếp (người cuối trỏ tới None)
        return generations

    def search_in_generation_by_year(self, gen_number, target_year):
        #hàm cầu nối tự động gọi cả 3 bước gồm: lấy đời, sắp xếp, tìm kiếm nhị phân
        generations = self.traverse_by_generations()
        if gen_number < 1 or gen_number > len(generations):
            return []
        sorted_gen = merge_sort_persons(generations[gen_number - 1]) #merge_sort_persons ở line 100
        return binary_search_by_year(sorted_gen, target_year) #binary_search_by_year ở line 120

    def get_ancestors(self, pid):
        node = self.find_person(pid)
        res = []
        if not node:
            return res
        curr = node.parent
        while curr:
            res.append(curr)
            curr = curr.parent
        return res

    def get_siblings(self, pid):
        node = self.find_person(pid)
        if not node or not node.parent:
            return []
        res = []
        curr = node.parent.first_child
        while curr:
            if curr.pid != pid:
                res.append(curr)
            curr = curr.next_sibling
        return res

    def get_relationship(self, pid1, pid2):
        u = self.find_person(pid1)
        v = self.find_person(pid2)
        if not u or not v:
            return "Không tìm thấy một hoặc cả hai thành viên."
        if u == v:
            return "Hai mã này là cùng một người."
        lca = self.find_lca_recursive(self.root, u, v)
        gen_u = self._get_node_level(u)
        gen_v = self._get_node_level(v)
        gen_lca = self._get_node_level(lca)
        d1 = gen_u - gen_lca
        d2 = gen_v - gen_lca
        info = f"Tổ tiên chung gần nhất: {lca.name} (Đời {gen_lca}).\n"
        info += f"- {u.name} thuộc Đời {gen_u} (cách tổ tiên chung {d1} đời).\n"
        info += f"- {v.name} thuộc Đời {gen_v} (cách tổ tiên chung {d2} đời).\n"
        if d1 == 0:
            rel = (
                f"{u.name} là Cha/Mẹ của {v.name}."
                if d2 == 1
                else (
                    f"{u.name} là Ông/Bà của {v.name}."
                    if d2 == 2
                    else f"{u.name} là Tổ tiên trực hệ (cách {d2} đời) của {v.name}."
                )
            )
        elif d2 == 0:
            rel = (
                f"{u.name} là Con của {v.name}."
                if d1 == 1
                else (
                    f"{u.name} là Cháu của {v.name}."
                    if d1 == 2
                    else f"{u.name} là Hậu duệ trực hệ (cách {d1} đời) của {v.name}."
                )
            )
        elif d1 == 1 and d2 == 1:
            rel = f"{u.name} và {v.name} là Anh/Chị/Em ruột."
        elif d1 == 1 and d2 == 2:
            rel = f"{u.name} là Cô/Dì/Chú/Bác ruột của {v.name}."
        elif d1 == 2 and d2 == 1:
            rel = f"{u.name} là Cháu gọi {v.name} bằng Cô/Dì/Chú/Bác ruột."
        elif d1 == d2:
            rel = f"{u.name} và {v.name} là Anh/Chị/Em họ (cùng đời {gen_u})."
        else:
            rel = f"{u.name} và {v.name} có quan hệ họ hàng lệch {abs(d1 - d2)} đời."
        return info + "=> Kết luận: " + rel


HO = ["Nguyễn", "Trần", "Lê", "Phạm", "Hoàng", "Huỳnh", "Phan", "Vũ", "Đặng", "Bùi"]
DEM = ["Văn", "Thị", "Minh", "Quốc", "Thanh", "Ngọc", "Hữu", "Đức", "Gia", "Bảo"]
TEN = ["An", "Bình", "Cường", "Dũng", "Giang", "Hải", "Hùng", "Khánh", "Lan", "Linh", "Long", "Nam", "Phong", "Quân", "Trang"]


def generate_synthetic_tree(num_people, max_children=4, seed=None):
    rng = random.Random(seed) if seed is not None else random
    tree = FamilyTree()
    ref_dict = {}
    pids = list(range(1, num_people + 1))
    root_pid = pids[len(pids) // 2]
    remaining_pids = [p for p in pids if p != root_pid]
    rng.shuffle(remaining_pids)
    root_name = f"{rng.choice(HO)} {rng.choice(DEM)} {rng.choice(TEN)}"
    tree.add_person(root_pid, root_name, 1900, None)
    ref_dict[root_pid] = (root_name, 1900, None)
    available_parents = [(root_pid, 1900, 0)]
    idx = 0
    total = len(remaining_pids)
    while idx < total:
        parent_pid, p_year, c_count = available_parents[0]
        if c_count >= max_children:
            available_parents.pop(0)
            continue
        child_pid = remaining_pids[idx]
        idx += 1
        c_year = p_year + rng.randint(20, 35)
        c_name = f"{rng.choice(HO)} {rng.choice(DEM)} {rng.choice(TEN)}"
        tree.add_person(child_pid, c_name, c_year, parent_pid)
        ref_dict[child_pid] = (c_name, c_year, parent_pid)
        available_parents[0] = (parent_pid, p_year, c_count + 1)
        available_parents.append((child_pid, c_year, 0))
    return tree, ref_dict


def benchmark_sizes_doubling(start_n=1000, max_n=100000, repeats=5, seed=4209):
    sizes = []
    n = start_n
    while n <= max_n:
        sizes.append(n)
        n *= 2
    if sizes[-1] != max_n:
        sizes.append(max_n)

    bfs_min_ms = []
    dfs_min_ms = []
    sample_tree_10k = None

    for idx_s, sz in enumerate(sizes):
        tree, _ = generate_synthetic_tree(sz, max_children=4, seed=seed + idx_s)
        if sz == 10000:
            sample_tree_10k = tree

        bfs_runs = []
        dfs_runs = []
        for _ in range(max(5, repeats)):
            t0 = time.perf_counter()
            _ = tree.traverse_by_generations()
            bfs_runs.append((time.perf_counter() - t0) * 1000.0)

            t1 = time.perf_counter()
            _ = tree.count_descendants(tree.root)
            dfs_runs.append((time.perf_counter() - t1) * 1000.0)

        bfs_min_ms.append(min(bfs_runs))
        dfs_min_ms.append(min(dfs_runs))

    if sample_tree_10k is None:
        sample_tree_10k, _ = generate_synthetic_tree(10000, max_children=4, seed=seed + 99)

    return sizes, bfs_min_ms, dfs_min_ms, sample_tree_10k


def _lay_deu_nodes(nodes, max_per_gen):
    if len(nodes) <= max_per_gen:
        return nodes
    step = len(nodes) / max_per_gen
    return [nodes[int(i * step)] for i in range(max_per_gen)]


def _plot_tree_by_generation(ax, tree, max_per_gen=8):
    ax.set_title("1. Hình cây gia phả theo từng đời", fontsize=11, fontweight="bold", color="#1E3A5F")
    gens = tree.traverse_by_generations()
    if not gens:
        ax.text(0.5, 0.5, "Cây trống", ha="center", va="center")
        ax.axis("off")
        return

    num_gens = len(gens)
    coords = {}
    shown_gens = []
    for g_idx, nodes in enumerate(gens):
        shown = _lay_deu_nodes(nodes, max_per_gen)
        shown_gens.append(shown)
        y = 1.0 - (g_idx + 0.5) / num_gens
        step = 0.88 / (len(shown) + 1)
        for i, node in enumerate(shown):
            x = 0.10 + step * (i + 1)
            coords[node.pid] = (x, y)

    for shown in shown_gens:
        for node in shown:
            if node.parent and node.parent.pid in coords:
                px, py = coords[node.parent.pid]
                cx, cy = coords[node.pid]
                ax.plot([px, cx], [py - 0.025, cy + 0.025], color="#94A3B8", linewidth=1.2, zorder=1)

    palette = ["#2563EB", "#0D9488", "#D97706", "#7C3AED", "#DB2777", "#4F46E5"]
    for g_idx, shown in enumerate(shown_gens):
        color = palette[g_idx % len(palette)]
        y = 1.0 - (g_idx + 0.5) / num_gens
        ax.text(0.01, y, f"Đời {g_idx + 1}", va="center", ha="left", fontsize=8, fontweight="bold", color=color)
        for node in shown:
            x, ny = coords[node.pid]
            short_name = node.name.split()[-1]
            ax.scatter([x], [ny], s=260, color=color, edgecolors="#FFFFFF", linewidth=1.5, zorder=2)
            ax.text(x, ny, f"{short_name}\n({node.pid})", ha="center", va="center", fontsize=7, color="white", fontweight="bold", zorder=3)

    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")


def run_experiments_and_plot(parent_win=None, log_callback=None, output_png="bieu_do_thuc_nghiem.png"):
    try:
        import matplotlib.pyplot as plt
    except ImportError:
        msg = "Chưa cài matplotlib! Mở terminal gõ: & 'C:\\Users\\Administrator\\.local\\bin\\python3.14.exe' -m pip install matplotlib"
        if log_callback:
            log_callback(msg)
        if parent_win is not None:
            parent_win.after(0, lambda: messagebox.showerror("Thiếu thư viện", msg))
        return

    def _worker():
        try:
            seed = 4209
            sizes, bfs_ms, dfs_ms, tree_10k = benchmark_sizes_doubling(
                start_n=1000, max_n=100000, repeats=5, seed=seed
            )

            table_lines = [
                f"KẾT QUẢ THỰC NGHIỆM (seed={seed}, tăng gấp đôi trong 10^3 - 10^5, min của 5 lần đo/mốc):",
                f"{'Số người (N)':>14} | {'BFS Hàng đợi (ms)':>18} | {'DFS Đệ quy (ms)':>16}",
                "-" * 56,
            ]
            for n, b, d in zip(sizes, bfs_ms, dfs_ms):
                table_lines.append(f"{n:>14,} | {b:>18.4f} | {d:>16.4f}")
            table_text = "\n".join(table_lines)

            fig, axes = plt.subplots(1, 3, figsize=(17, 5.5))
            fig.patch.set_facecolor("#F8FAFC")

            _plot_tree_by_generation(axes[0], tree_10k, max_per_gen=8)

            gens_10k = tree_10k.traverse_by_generations()
            axes[1].bar(
                [f"Đời {i + 1}" for i in range(len(gens_10k))],
                [len(g) for g in gens_10k],
                color="#3B82F6",
                edgecolor="#1E293B",
                linewidth=0.6,
            )
            axes[1].set_title("2. Số người mỗi đời (N = 10.000)", fontsize=11, fontweight="bold", color="#1E3A5F")
            axes[1].set_xlabel("Thế hệ (Đời)")
            axes[1].set_ylabel("Số lượng thành viên (người)")
            axes[1].grid(axis="y", linestyle="--", alpha=0.45)

            axes[2].plot(sizes, bfs_ms, marker="o", linewidth=2.2, color="#EA580C", label="Duyệt theo mức (Queue / BFS)")
            axes[2].plot(sizes, dfs_ms, marker="s", linewidth=2.2, color="#16A34A", label="Duyệt đệ quy (Recursion / DFS)")
            axes[2].set_title("3. Thời gian duyệt theo số người", fontsize=11, fontweight="bold", color="#1E3A5F")
            axes[2].set_xlabel("Số người N (người)")
            axes[2].set_ylabel("Thời gian nhỏ nhất (ms)")
            axes[2].legend()
            axes[2].grid(True, linestyle="--", alpha=0.45)

            plt.tight_layout()
            fig.savefig(output_png, dpi=180)

            if log_callback and parent_win is not None:
                parent_win.after(0, lambda: log_callback(f"{table_text}\n\nĐã lưu: {output_png}"))
            plt.show()
        except Exception as exc:
            err_msg = f"Lỗi: {type(exc).__name__}: {exc}"
            if log_callback and parent_win is not None:
                parent_win.after(0, lambda m=err_msg: log_callback(m))

    if log_callback:
        log_callback("Đang chạy thực nghiệm từ N = 1,000 đến 100,000 (5 lần/mốc, lấy min)... Vui lòng đợi vài giây.")
    threading.Thread(target=_worker, daemon=True).start()


class FamilyTreeApp:
    BG_MAIN = "#F1F5F9"
    BG_CARD = "#FFFFFF"
    BG_SIDEBAR = "#E2E8F0"
    PRIMARY = "#1D4ED8"
    PRIMARY_HOVER = "#1E40AF"
    TEXT_DARK = "#0F172A"

    def __init__(self, root_win):
        self.win = root_win
        self.win.title("Hệ Thống Quản Lý Cây Gia Phả - Chủ Đề 09")
        self.win.geometry("1220x740")
        self.win.configure(bg=self.BG_MAIN)
        self.tree = FamilyTree()
        self._configure_styles()
        self._load_sample_data()
        self._build_ui()
        self.refresh_tree_view()

    def _configure_styles(self):
        style = ttk.Style()
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass
        style.configure("TFrame", background=self.BG_MAIN)
        style.configure("Sidebar.TLabelframe", background=self.BG_SIDEBAR, foreground=self.TEXT_DARK, font=("Segoe UI", 10, "bold"))
        style.configure("Sidebar.TLabelframe.Label", background=self.BG_SIDEBAR, foreground="#1E3A8A", font=("Segoe UI", 10, "bold"))
        style.configure("Action.TButton", font=("Segoe UI", 9, "bold"), padding=(8, 6), background="#FFFFFF", foreground=self.TEXT_DARK)
        style.map("Action.TButton", background=[("active", "#DBEAFE")], foreground=[("active", self.PRIMARY_HOVER)])
        style.configure("Primary.TButton", font=("Segoe UI", 9, "bold"), padding=(8, 6), background=self.PRIMARY, foreground="#FFFFFF")
        style.map("Primary.TButton", background=[("active", self.PRIMARY_HOVER)])
        style.configure("TNotebook", background=self.BG_MAIN, borderwidth=0)
        style.configure("TNotebook.Tab", font=("Segoe UI", 10, "bold"), padding=(14, 7))

    def _load_sample_data(self):
        sample = [
            (10, "Cụ Nguyễn Phúc Tổ", 1900, None),
            (5, "Ông Nguyễn Văn Trưởng", 1925, 10),
            (15, "Bà Nguyễn Thị Thứ", 1928, 10),
            (3, "Ông Nguyễn Văn An", 1950, 5),
            (7, "Ông Nguyễn Văn Bình", 1953, 5),
            (12, "Bà Trần Thị Cúc", 1955, 15),
            (18, "Ông Trần Văn Dũng", 1953, 15),
            (2, "Anh Nguyễn Minh Khang", 1980, 3),
            (4, "Chị Nguyễn Bảo Ngọc", 1983, 3),
            (6, "Anh Nguyễn Quốc Bảo", 1982, 7),
            (1, "Cháu Nguyễn Gia Huy", 2008, 2),
        ]
        for pid, name, year, p_id in sample:
            self.tree.add_person(pid, name, year, p_id)

    def _build_ui(self):
        banner = tk.Frame(self.win, bg="#1E3A8A", padx=16, pady=10)
        banner.pack(side=tk.TOP, fill=tk.X)
        tk.Label(
            banner,
            text="CÂY GIA PHẢ ĐA THẾ HỆ — GIAO DIỆN TRA CỨU & THỰC NGHIỆM",
            bg="#1E3A8A",
            fg="#FFFFFF",
            font=("Segoe UI", 13, "bold"),
        ).pack(side=tk.LEFT)
        self.lbl_stats = tk.Label(banner, text="", bg="#DBEAFE", fg="#1E3A8A", font=("Segoe UI", 9, "bold"), padx=10, pady=4)
        self.lbl_stats.pack(side=tk.RIGHT)

        quick_bar = tk.Frame(self.win, bg="#EFF6FF", padx=12, pady=8, highlightbackground="#BFDBFE", highlightthickness=1)
        quick_bar.pack(side=tk.TOP, fill=tk.X, padx=10, pady=(8, 0))

        tk.Label(quick_bar, text="Mã 1:", bg="#EFF6FF", fg=self.TEXT_DARK, font=("Segoe UI", 9, "bold")).pack(side=tk.LEFT)
        self.ent_id1 = tk.Entry(quick_bar, width=7, font=("Segoe UI", 9))
        self.ent_id1.pack(side=tk.LEFT, padx=(3, 10))
        self.ent_id1.insert(0, "1")

        tk.Label(quick_bar, text="Mã 2:", bg="#EFF6FF", fg=self.TEXT_DARK, font=("Segoe UI", 9, "bold")).pack(side=tk.LEFT)
        self.ent_id2 = tk.Entry(quick_bar, width=7, font=("Segoe UI", 9))
        self.ent_id2.pack(side=tk.LEFT, padx=(3, 10))
        self.ent_id2.insert(0, "6")

        tk.Label(quick_bar, text="Đời:", bg="#EFF6FF", fg=self.TEXT_DARK, font=("Segoe UI", 9, "bold")).pack(side=tk.LEFT)
        self.ent_gen = tk.Entry(quick_bar, width=6, font=("Segoe UI", 9))
        self.ent_gen.pack(side=tk.LEFT, padx=(3, 10))
        self.ent_gen.insert(0, "3")

        tk.Label(quick_bar, text="Năm sinh:", bg="#EFF6FF", fg=self.TEXT_DARK, font=("Segoe UI", 9, "bold")).pack(side=tk.LEFT)
        self.ent_year = tk.Entry(quick_bar, width=7, font=("Segoe UI", 9))
        self.ent_year.pack(side=tk.LEFT, padx=(3, 10))
        self.ent_year.insert(0, "1953")

        ttk.Button(quick_bar, text="Tra Mã 1", style="Primary.TButton", command=self.quick_find_id1).pack(side=tk.LEFT, padx=3)
        ttk.Button(quick_bar, text="Quan hệ (Mã 1 & 2)", style="Action.TButton", command=self.quick_relationship).pack(side=tk.LEFT, padx=3)
        ttk.Button(quick_bar, text="Tìm theo Năm trong Đời", style="Action.TButton", command=self.quick_find_year).pack(side=tk.LEFT, padx=3)

        main_body = ttk.Frame(self.win)
        main_body.pack(side=tk.TOP, fill=tk.BOTH, expand=True, padx=10, pady=10)

        left = ttk.LabelFrame(main_body, text="Bảng Chức Năng", style="Sidebar.TLabelframe", padding=10)
        left.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 10))
        buttons = [
            ("1. Vẽ / In cây gia phả", self.refresh_tree_view, "Primary.TButton"),
            ("2. Tìm người (BST / Năm sinh)", self.ui_find_person, "Action.TButton"),
            ("3. Thêm Thủy tổ / Thêm con", self.ui_add_person, "Action.TButton"),
            ("4. Kiểm tra chặn vòng lặp tổ tiên", self.ui_test_cycle, "Action.TButton"),
            ("5. In danh sách theo từng đời", self.ui_print_generations, "Action.TButton"),
            ("6. Tổ tiên, Hậu duệ & Anh chị em", self.ui_ancestors_descendants, "Action.TButton"),
            ("7. Tổ tiên chung & Quan hệ 2 người", self.ui_relationship, "Action.TButton"),
            ("8. Sinh dữ liệu lớn (10³ - 10⁵)", self.ui_generate_large, "Action.TButton"),
            ("9. Chạy Thực nghiệm & 3 Biểu đồ", lambda: run_experiments_and_plot(self.win, self._log), "Primary.TButton"),
        ]
        for text, cmd, stype in buttons:
            ttk.Button(left, text=text, command=cmd, style=stype, width=33).pack(pady=4)

        right = ttk.Frame(main_body)
        right.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        self.notebook = ttk.Notebook(right)
        self.notebook.pack(fill=tk.BOTH, expand=True)
        tab1, tab2 = ttk.Frame(self.notebook), ttk.Frame(self.notebook)
        self.notebook.add(tab1, text="  Kết Quả & Cây Văn Bản  ")
        self.notebook.add(tab2, text="  Sơ Đồ Cây Trực Quan  ")

        text_frame = tk.Frame(tab1, bg="#0F172A", padx=6, pady=6)
        text_frame.pack(fill=tk.BOTH, expand=True)
        self.output_text = tk.Text(
            text_frame,
            font=("Consolas", 11),
            wrap=tk.NONE,
            bg="#0F172A",
            fg="#E2E8F0",
            insertbackground="#38BDF8",
            relief=tk.FLAT,
            padx=10,
            pady=10,
        )
        y_scroll = ttk.Scrollbar(text_frame, orient=tk.VERTICAL, command=self.output_text.yview)
        x_scroll = ttk.Scrollbar(text_frame, orient=tk.HORIZONTAL, command=self.output_text.xview)
        self.output_text.configure(yscrollcommand=y_scroll.set, xscrollcommand=x_scroll.set)
        y_scroll.pack(side=tk.RIGHT, fill=tk.Y)
        x_scroll.pack(side=tk.BOTTOM, fill=tk.X)
        self.output_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        self.canvas = tk.Canvas(tab2, bg="#F8FAFC", highlightthickness=0)
        self.canvas.pack(fill=tk.BOTH, expand=True)

    def _update_stats_banner(self):
        depth = self.tree.get_tree_depth(self.tree.root)
        self.lbl_stats.config(text=f"Thành viên: {self.tree.total_nodes:,}  |  Số đời: {depth}")

    def _log(self, content):
        self.output_text.delete("1.0", tk.END)
        self.output_text.insert(tk.END, content)
        self.notebook.select(0)

    def _parse_int_entry(self, entry, label):
        raw = entry.get().strip()
        if not raw:
            messagebox.showwarning("Thiếu dữ liệu", f"Vui lòng nhập {label}.")
            return None
        try:
            return int(raw)
        except ValueError:
            messagebox.showerror("Sai định dạng", f"{label} phải là số nguyên.")
            return None

    def quick_find_id1(self):
        pid = self._parse_int_entry(self.ent_id1, "Mã 1")
        if pid is None:
            return
        p = self.tree.find_person(pid)
        if not p:
            self._log(f"Không tìm thấy thành viên có mã {pid}.")
            return
        anc = ", ".join([a.name for a in self.tree.get_ancestors(pid)]) or "Không có"
        sib = ", ".join([s.name for s in self.tree.get_siblings(pid)]) or "Không có"
        self._log(
            f"THÔNG TIN THÀNH VIÊN (BST)\n"
            f"Mã: {p.pid} | Tên: {p.name} | Năm sinh: {p.birth_year}\n"
            f"- Đời: {self.tree._get_node_level(p)}\n"
            f"- Số hậu duệ: {self.tree.count_descendants(p)}\n"
            f"- Tổ tiên: {anc}\n"
            f"- Anh chị em: {sib}"
        )

    def quick_relationship(self):
        id1 = self._parse_int_entry(self.ent_id1, "Mã 1")
        id2 = self._parse_int_entry(self.ent_id2, "Mã 2")
        if id1 is None or id2 is None:
            return
        self._log(self.tree.get_relationship(id1, id2))

    def quick_find_year(self):
        gen = self._parse_int_entry(self.ent_gen, "Số đời")
        year = self._parse_int_entry(self.ent_year, "Năm sinh")
        if gen is None or year is None:
            return
        res = self.tree.search_in_generation_by_year(gen, year)
        self._log("\n".join([f"- Mã {p.pid}: {p.name} ({p.birth_year})" for p in res]) or "Không tìm thấy.")

    def refresh_tree_view(self):
        self._update_stats_banner()
        depth = self.tree.get_tree_depth(self.tree.root)
        header = f"TỔNG QUAN | Số người: {self.tree.total_nodes:,} | Số thế hệ: {depth}\n" + "=" * 70 + "\n"
        if self.tree.total_nodes <= 500:
            tree_str = self.tree.render_tree_text()
            self._draw_visual_tree()
        else:
            tree_str = "(Cây > 500 người. Dùng chức năng '5. In danh sách theo từng đời' để xem.)"
            self.canvas.delete("all")
        self._log(header + tree_str)

    def _draw_visual_tree(self):
        self.canvas.delete("all")
        if not self.tree.root or self.tree.total_nodes > 100:
            return
        self.canvas.update_idletasks()
        w = max(self.canvas.winfo_width(), 780)
        gens = self.tree.traverse_by_generations()
        coords = {}
        gen_colors = [
            ("#DBEAFE", "#1D4ED8"),
            ("#CCFBF1", "#0F766E"),
            ("#FEF3C7", "#B45309"),
            ("#EDE9FE", "#6D28D9"),
            ("#FCE7F3", "#BE185D"),
        ]
        left_pad = 75
        usable_w = max(w - left_pad - 30, 400)
        for level, nodes in enumerate(gens):
            y = 55 + level * 115
            step = usable_w / (len(nodes) + 1)
            bg_c, bd_c = gen_colors[level % len(gen_colors)]
            self.canvas.create_text(14, y, text=f"Đời {level + 1}", anchor="w", font=("Segoe UI", 9, "bold"), fill=bd_c)
            for idx, node in enumerate(nodes):
                x = left_pad + step * (idx + 1)
                coords[node.pid] = (x, y, bg_c, bd_c)
        for nodes in gens:
            for node in nodes:
                if node.parent and node.parent.pid in coords:
                    px, py, _, _ = coords[node.parent.pid]
                    cx, cy, _, _ = coords[node.pid]
                    self.canvas.create_line(px, py + 22, cx, cy - 22, fill="#64748B", width=1.8)
        for pid, (x, y, bg_c, bd_c) in coords.items():
            node = self.tree.find_person(pid)
            self.canvas.create_rectangle(x - 54, y - 22, x + 54, y + 22, fill=bg_c, outline=bd_c, width=2)
            self.canvas.create_text(x, y - 7, text=node.name.split()[-1] + f" (#{pid})", font=("Segoe UI", 9, "bold"), fill="#0F172A")
            self.canvas.create_text(x, y + 9, text=f"NS: {node.birth_year}", font=("Segoe UI", 8), fill="#334155")

    def _open_form_dialog(self, title, fields):
        dlg = tk.Toplevel(self.win)
        dlg.title(title)
        dlg.configure(bg=self.BG_CARD, padx=16, pady=14)
        dlg.transient(self.win)
        dlg.grab_set()

        entries = {}
        for row_i, (key, label, hint) in enumerate(fields):
            tk.Label(dlg, text=label, bg=self.BG_CARD, fg=self.TEXT_DARK, font=("Segoe UI", 9, "bold")).grid(
                row=row_i, column=0, sticky="w", pady=5, padx=(0, 10)
            )
            ent = tk.Entry(dlg, width=28, font=("Segoe UI", 9))
            ent.grid(row=row_i, column=1, pady=5)
            if hint:
                ent.insert(0, hint)
            entries[key] = ent

        result = {"data": None}

        def on_ok():
            result["data"] = {k: e.get().strip() for k, e in entries.items()}
            dlg.destroy()

        btn_row = tk.Frame(dlg, bg=self.BG_CARD)
        btn_row.grid(row=len(fields), column=0, columnspan=2, pady=(12, 0))
        ttk.Button(btn_row, text="Xác nhận", style="Primary.TButton", command=on_ok).pack(side=tk.LEFT, padx=6)
        ttk.Button(btn_row, text="Hủy", style="Action.TButton", command=dlg.destroy).pack(side=tk.LEFT, padx=6)

        self.win.wait_window(dlg)
        return result["data"]

    def ui_find_person(self):
        data = self._open_form_dialog(
            "Tìm kiếm",
            [
                ("pid", "Mã thành viên (BST - để trống nếu tìm năm):", ""),
                ("gen", "Số đời (nếu tìm theo năm sinh):", "3"),
                ("year", "Năm sinh (nếu tìm theo năm sinh):", "1953"),
            ],
        )
        if not data:
            return
        if data["pid"]:
            try:
                pid = int(data["pid"])
            except ValueError:
                messagebox.showerror("Lỗi", "Mã phải là số nguyên.")
                return
            self.ent_id1.delete(0, tk.END)
            self.ent_id1.insert(0, str(pid))
            self.quick_find_id1()
        elif data["gen"] and data["year"]:
            try:
                gen = int(data["gen"])
                year = int(data["year"])
            except ValueError:
                messagebox.showerror("Lỗi", "Đời và năm sinh phải là số nguyên.")
                return
            self.ent_gen.delete(0, tk.END)
            self.ent_gen.insert(0, str(gen))
            self.ent_year.delete(0, tk.END)
            self.ent_year.insert(0, str(year))
            self.quick_find_year()

    def ui_add_person(self):
        data = self._open_form_dialog(
            "Thêm Thủy tổ / Thêm con",
            [
                ("pid", "Mã mới:", ""),
                ("name", "Họ và tên:", ""),
                ("year", "Năm sinh:", "1995"),
                ("parent_id", "Mã Cha/Mẹ (để trống nếu Thủy tổ):", ""),
            ],
        )
        if not data:
            return
        try:
            pid = int(data["pid"])
            year = int(data["year"])
            parent_id = int(data["parent_id"]) if data["parent_id"] else None
        except ValueError:
            messagebox.showerror("Lỗi", "Mã, năm sinh, mã Cha/Mẹ phải là số nguyên.")
            return
        if not data["name"]:
            messagebox.showerror("Lỗi", "Họ tên không được trống.")
            return
        ok, msg = self.tree.add_person(pid, data["name"], year, parent_id)
        messagebox.showinfo("Kết quả", msg)
        if ok:
            self.refresh_tree_view()

    def ui_test_cycle(self):
        data = self._open_form_dialog(
            "Kiểm tra vòng lặp",
            [
                ("c_id", "Mã CON:", "10"),
                ("p_id", "Mã CHA/MẸ:", "1"),
            ],
        )
        if not data:
            return
        try:
            c_id = int(data["c_id"])
            p_id = int(data["p_id"])
        except ValueError:
            messagebox.showerror("Lỗi", "Mã phải là số nguyên.")
            return
        _, msg = self.tree.attach_existing_as_child(c_id, p_id)
        self._log(msg)
        messagebox.showwarning("Kết quả", msg)

    def ui_print_generations(self):
        gens = self.tree.traverse_by_generations()
        lines = [
            f"Đời {i + 1} ({len(g)} người): " + ", ".join([f"{p.name} [{p.pid}-{p.birth_year}]" for p in g[:25]])
            for i, g in enumerate(gens)
        ]
        self._log("\n\n".join(lines))

    def ui_ancestors_descendants(self):
        data = self._open_form_dialog("Tra cứu", [("pid", "Nhập mã thành viên:", "2")])
        if not data:
            return
        try:
            pid = int(data["pid"])
        except ValueError:
            messagebox.showerror("Lỗi", "Mã phải là số nguyên.")
            return
        p = self.tree.find_person(pid)
        if p:
            anc = ", ".join([a.name for a in self.tree.get_ancestors(pid)]) or "Không có"
            sib = ", ".join([s.name for s in self.tree.get_siblings(pid)]) or "Không có"
            self._log(f"{p.name}\n- Số hậu duệ: {self.tree.count_descendants(p)}\n- Tổ tiên: {anc}\n- Anh chị em: {sib}")
        else:
            messagebox.showwarning("Không tìm thấy", f"Không có thành viên mã {pid}.")

    def ui_relationship(self):
        data = self._open_form_dialog(
            "Quan hệ 2 người",
            [("id1", "Mã người 1:", "1"), ("id2", "Mã người 2:", "6")],
        )
        if not data:
            return
        try:
            id1 = int(data["id1"])
            id2 = int(data["id2"])
        except ValueError:
            messagebox.showerror("Lỗi", "Mã phải là số nguyên.")
            return
        self.ent_id1.delete(0, tk.END)
        self.ent_id1.insert(0, str(id1))
        self.ent_id2.delete(0, tk.END)
        self.ent_id2.insert(0, str(id2))
        self._log(self.tree.get_relationship(id1, id2))

    def ui_generate_large(self):
        data = self._open_form_dialog(
            "Sinh dữ liệu lớn",
            [("n", "Số người (10 - 100000):", "10000"), ("seed", "Seed cố định:", "4209")],
        )
        if not data:
            return
        try:
            n = int(data["n"])
            seed = int(data["seed"]) if data["seed"] else None
        except ValueError:
            messagebox.showerror("Lỗi", "Số lượng và seed phải là số nguyên.")
            return
        if not (10 <= n <= 100000):
            messagebox.showerror("Lỗi", "Số người phải từ 10 đến 100000.")
            return
        self.tree, _ = generate_synthetic_tree(n, max_children=4, seed=seed)
        messagebox.showinfo("Xong", f"Đã sinh {n:,} người!")
        self.refresh_tree_view()


if __name__ == "__main__":
    root = tk.Tk()
    app = FamilyTreeApp(root)
    root.mainloop()
