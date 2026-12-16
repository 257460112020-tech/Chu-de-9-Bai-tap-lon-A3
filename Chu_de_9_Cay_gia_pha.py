import random
import time
import sys
import threading
import tkinter as tk
from tkinter import ttk, messagebox

sys.setrecursionlimit(500000)


class PersonNode:
    def __init__(self, pid, name, birth_year, parent_id=None, generation=1, spouse_id=None, is_in_law=False):
        self.pid = pid
        self.name = name
        self.birth_year = birth_year
        self.parent_id = parent_id
        self.generation = generation
        self.spouse_id = spouse_id
        self.is_in_law = is_in_law
        self.parent = None
        self.first_child = None
        self.next_sibling = None
        self.bst_left = None
        self.bst_right = None


class CustomQueue:
    """Cài đặt hàng đợi (từ test.py)"""

    class QNode:
        def __init__(self, data):
            self.data = data
            self.next = None

    def __init__(self, data=None):
        self.head = self.tail = None
        self.size = 0

    def is_empty(self):
        return self.size == 0

    def get_size(self):
        return self.size

    def enqueue(self, item):
        new_node = self.QNode(item)
        if self.tail is None:
            self.head = self.tail = new_node
        else:
            self.tail.next = new_node
            self.tail = new_node
        self.size += 1

    def dequeue(self):
        if self.is_empty():
            return None
        data = self.head.data
        self.head = self.head.next
        if self.head is None:
            self.tail = None
        self.size -= 1
        return data


class PersonBST:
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


class FamilyTree:
    def __init__(self, root=None):
        self.root = None
        self.bst = PersonBST()
        self.people_map = {}
        self.total_nodes = 0
        if root is not None:
            self.add_person(
                root.pid,
                root.name,
                root.birth_year,
                root.parent_id,
                generation=root.generation,
                spouse_id=root.spouse_id,
                is_in_law=root.is_in_law,
            )

    def find_person(self, pid):
        if pid in self.people_map:
            return self.people_map[pid]
        return self.bst.search(pid)

    def find_by_id(self, person_id):
        return self.find_person(person_id)

    def is_ancestor(self, ancestor_node, target_node):
        if ancestor_node is None or target_node is None:
            return False
        if ancestor_node == target_node:
            return True
        visited = set()
        curr = target_node
        while curr is not None:
            if id(curr) in visited:
                return True
            visited.add(id(curr))
            if curr == ancestor_node:
                return True
            curr = curr.parent
        return False

    def add_person(self, pid, name, birth_year, parent_id=None, generation=None, spouse_id=None, is_in_law=False):
        if self.find_person(pid) is not None:
            return False, "Ma nguoi da ton tai"
        new_node = PersonNode(
            pid,
            name,
            birth_year,
            parent_id=parent_id,
            generation=generation if generation is not None else 1,
            spouse_id=spouse_id,
            is_in_law=is_in_law,
        )
        if parent_id is None:
            if self.root is not None and not is_in_law:
                return False, "Lỗi: Cây đã có Thủy tổ, vui lòng nhập mã Cha/Mẹ!"
            if self.root is None and not is_in_law:
                self.root = new_node
                new_node.generation = generation if generation is not None else 1
            self.bst.insert(new_node)
            self.people_map[pid] = new_node
            self.total_nodes += 1
            return True, "Them nguoi thanh cong"

        parent_node = self.find_person(parent_id)
        if parent_node is None:
            return False, "Khong tim thay cha/me"
        if pid == parent_id or self.is_ancestor(new_node, parent_node):
            return False, "Chan thao tac: tao vong lap quan he"

        new_node.parent = parent_node
        new_node.generation = parent_node.generation + 1
        self.bst.insert(new_node)
        self.people_map[pid] = new_node
        self._insert_child_sorted(parent_node, new_node)
        self.total_nodes += 1
        return True, "Them nguoi thanh cong"

    def add_child(self, parent_id, child_node):
        if parent_id not in self.people_map:
            return False, "Khong tim thay cha/me"
        if child_node.pid == parent_id or self.is_ancestor(child_node, self.people_map[parent_id]):
            return False, "Chan thao tac: khong the tao vong lap quan he"
        return self.add_person(
            child_node.pid,
            child_node.name,
            child_node.birth_year,
            parent_id=parent_id,
            spouse_id=child_node.spouse_id,
            is_in_law=child_node.is_in_law,
        )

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

    # --- Các hàm từ test.py ---
    def traverse_by_generations(self):
        """Thuật toán duyệt theo từng đời (BFS theo mức)"""
        if self.root is None:
            return []
        generations = []
        queue = CustomQueue()
        queue.enqueue((self.root, 0))

        while not queue.is_empty():
            person, gen_idx = queue.dequeue()
            if len(generations) <= gen_idx:
                generations.append([])
            generations[gen_idx].append(person)

            child = person.first_child
            while child is not None:
                queue.enqueue((child, gen_idx + 1))
                child = child.next_sibling
        return generations

    def count_descendants(self, person):
        """Đếm số hậu duệ bằng đệ quy"""
        if person is None:
            return 0
        total = 0
        child = person.first_child
        while child is not None:
            total += 1 + self.count_descendants(child)
            child = child.next_sibling
        return total

    def depth(self, person):
        """Tính độ sâu bằng đệ quy"""
        if person is None:
            return 0
        d_max = 0
        child = person.first_child
        while child is not None:
            child_depth = self.depth(child)
            if child_depth > d_max:
                d_max = child_depth
            child = child.next_sibling
        return 1 + d_max

    def get_tree_depth(self, node):
        return self.depth(node)

    def _get_node_level(self, node):
        if node.parent is None:
            return 1
        return 1 + self._get_node_level(node.parent)

    def find_LCA(self, person, u, v):
        """Tìm tổ tiên chung gần nhất (LCA) bằng đệ quy"""
        if person is None or person == u or person == v:
            return person

        found_count = 0
        temp_LCA = None
        child = person.first_child

        while child is not None:
            result = self.find_LCA(child, u, v)
            if result is not None:
                found_count += 1
                temp_LCA = result
            child = child.next_sibling

        if found_count >= 2:
            return person
        return temp_LCA

    def find_lca_recursive(self, curr, u, v):
        return self.find_LCA(curr, u, v)

    def print_tree_dequy(self, person, gen, prefix="", is_last=True, lines=None, use_branch_chars=True):
        if person is None:
            return
        if lines is not None:
            if use_branch_chars:
                connector = "└── " if is_last else "├── "
                if person == self.root:
                    lines.append(f"[Đời 1] {person.name} ({person.birth_year}) - Mã: {person.pid}")
                else:
                    lines.append(f"{prefix}{connector}{person.name} ({person.birth_year}) - Mã: {person.pid}")
                new_prefix = prefix + ("    " if is_last else "│   ")
            else:
                thut_le = "   " * gen
                nhanh_cay = "|--" if gen > 0 else ""
                lines.append(f"{thut_le}{nhanh_cay} [Đời {gen + 1}] {person.name} ({person.birth_year}) - Mã: {person.pid}")
                new_prefix = ""
        else:
            thut_le = "   " * gen
            nhanh_cay = "|--" if gen > 0 else ""
            print(f"{thut_le}{nhanh_cay} [Đời {gen + 1}] {person.name} ({person.birth_year}) - Mã: {person.pid}")

        child = person.first_child
        while child is not None:
            next_sib = child.next_sibling
            self.print_tree_dequy(child, gen + 1, new_prefix, next_sib is None, lines, use_branch_chars)
            child = next_sib

    def render_tree_text(self, node=None, prefix="", is_last=True, lines=None):
        if self.root is None:
            return "Cây gia phả trống."
        if lines is None:
            lines = []
        self.print_tree_dequy(node or self.root, 0, prefix, is_last, lines, use_branch_chars=True)
        return "\n".join(lines)

    def before(self, u, v):
        if u.birth_year < v.birth_year:
            return True
        elif u.birth_year > v.birth_year:
            return False
        else:
            return u.pid < v.pid

    def merge(self, left_half, right_half):
        merged_list = []
        i = 0
        j = 0
        while i < len(left_half) and j < len(right_half):
            if self.before(left_half[i], right_half[j]):
                merged_list.append(left_half[i])
                i += 1
            else:
                merged_list.append(right_half[j])
                j += 1
        while i < len(left_half):
            merged_list.append(left_half[i])
            i += 1
        while j < len(right_half):
            merged_list.append(right_half[j])
            j += 1
        return merged_list

    def sort_gen_by_birthyear(self, gen_list):
        if len(gen_list) <= 1:
            return list(gen_list)
        mid = len(gen_list) // 2
        left_half = self.sort_gen_by_birthyear(gen_list[:mid])
        right_half = self.sort_gen_by_birthyear(gen_list[mid:])
        return self.merge(left_half, right_half)

    def binary_search_birthyear(self, sorted_gen, target_year):
        left = 0
        right = len(sorted_gen) - 1
        found_idx = -1
        while left <= right:
            mid = (left + right) // 2
            if sorted_gen[mid].birth_year == target_year:
                found_idx = mid
                break
            elif sorted_gen[mid].birth_year < target_year:
                left = mid + 1
            else:
                right = mid - 1
        if found_idx == -1:
            return []

        results = []
        i = found_idx
        while i >= 0 and sorted_gen[i].birth_year == target_year:
            results.insert(0, sorted_gen[i])
            i -= 1

        j = found_idx + 1
        while j < len(sorted_gen) and sorted_gen[j].birth_year == target_year:
            results.append(sorted_gen[j])
            j += 1
        return results

    def search_in_gen(self, gen_num, target_year):
        generations = self.traverse_by_generations()
        if gen_num < 1 or gen_num > len(generations):
            return []
        sorted_gen = self.sort_gen_by_birthyear(generations[gen_num - 1])
        return self.binary_search_birthyear(sorted_gen, target_year)

    def search_in_generation_by_year(self, gen_number, target_year):
        return self.search_in_gen(gen_number, target_year)

    def ancestors_list(self, person_id):
        res = []
        visited = set()
        cur = self.people_map.get(person_id)
        while cur is not None and cur.parent_id is not None:
            if cur.parent_id in visited:
                break
            visited.add(cur.parent_id)
            res.append(cur.parent_id)
            cur = self.people_map.get(cur.parent_id)
        return res

    def get_ancestors(self, pid):
        return [self.people_map[aid] for aid in self.ancestors_list(pid) if aid in self.people_map]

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

    def relation_between(self, id_a, id_b):
        a = self.find_by_id(id_a)
        b = self.find_by_id(id_b)
        if a is None or b is None:
            return "Khong du du lieu hai nguoi"
        if id_a == id_b:
            return "Cung mot nguoi"
        if a.spouse_id == id_b or b.spouse_id == id_a:
            return f"{a.name} va {b.name} la vo/chong"

        anc_a = self.ancestors_list(id_a)
        anc_b = self.ancestors_list(id_b)

        if id_b in anc_a:
            bac = anc_a.index(id_b) + 1
            return f"{b.name} la to tien tren {bac} bac cua {a.name}"
        if id_a in anc_b:
            bac = anc_b.index(id_a) + 1
            return f"{a.name} la to tien tren {bac} bac cua {b.name}"
        if a.parent_id is not None and a.parent_id == b.parent_id:
            return f"{a.name} va {b.name} la anh/chi/em"

        set_b = set(anc_b)
        for anc in anc_a:
            if anc in set_b:
                common = self.people_map.get(anc)
                ten_chung = common.name if common else str(anc)
                if a.generation == b.generation:
                    return f"{a.name} va {b.name} cung doi, to tien chung gan nhat: {ten_chung}"
                return f"{a.name} va {b.name} khac doi, to tien chung gan nhat: {ten_chung}"

        return f"{a.name} va {b.name} khong co quan he truc tiep tren cay"

    def get_relationship(self, pid1, pid2):
        u = self.find_person(pid1)
        v = self.find_person(pid2)
        if not u or not v:
            return "Không tìm thấy một hoặc cả hai thành viên."
        if u == v:
            return "Hai mã này là cùng một người."
        lca = self.find_LCA(self.root, u, v)
        gen_u = self._get_node_level(u)
        gen_v = self._get_node_level(v)
        gen_lca = self._get_node_level(lca) if lca else 1
        d1 = gen_u - gen_lca
        d2 = gen_v - gen_lca
        lca_name = lca.name if lca else "Không rõ"
        info = f"Tổ tiên chung gần nhất: {lca_name} (Đời {gen_lca}).\n"
        info += f"- {u.name} thuộc Đời {gen_u} (cách tổ tiên chung {d1} đời).\n"
        info += f"- {v.name} thuộc Đời {gen_v} (cách tổ tiên chung {d2} đời).\n"
        rel_summary = self.relation_between(pid1, pid2)
        return info + "=> Kết luận: " + rel_summary


class FamilyDataGenerator:
    """Bộ sinh dữ liệu giả lập (từ person_and_data.py)"""

    def __init__(self, seed=202609):
        self.seed = seed
        self.surnames = [
            "Nguyen", "Tran", "Le", "Pham", "Hoang", "Huynh", "Phan", "Vu",
            "Dang", "Bui", "Do", "Ho", "Ngo", "Duong", "Ly", "Trinh"
        ]
        self.male_middles = [
            "Van", "Minh", "Quang", "Duc", "Hoang", "Gia", "Thanh", "Tuan",
            "Huu", "Xuan", "Trong", "Dinh", "Khac", "Sy", "Cong", "Phi",
            "Van Minh", "Minh Duc", "Hoang Nam", "Quang Huy", "Gia Bao", "Thanh Tung"
        ]
        self.female_middles = [
            "Thi", "Thu", "Ngoc", "Phuong", "Khanh", "Diem", "Hai", "Bich",
            "My", "Thao", "Kim", "Tuyet", "Nhat", "Anh", "Huong", "Kieu",
            "Ngoc Anh", "Thu Ha", "Phuong Linh", "Khanh Vy", "Kim Ngan", "Thao Nhi"
        ]
        self.male_given = [
            "An", "Anh", "Bach", "Bao", "Binh", "Canh", "Chien", "Chinh", "Cuong", "Dat",
            "Danh", "Dien", "Doan", "Dong", "Duc", "Dung", "Duy", "Giang", "Hai", "Hao",
            "Hieu", "Hien", "Hoa", "Hoai", "Hoang", "Hung", "Huy", "Khai", "Khang", "Khoa",
            "Khoi", "Kien", "Kiet", "Lam", "Long", "Luan", "Luc", "Manh", "Minh", "Nam",
            "Nghia", "Nhat", "Phi", "Phong", "Phuc", "Phuong", "Quan", "Quang", "Quoc", "Quy",
            "Sang", "Son", "Tai", "Tam", "Tan", "Thang", "Thanh", "Thao", "Thien", "Thinh",
            "Thong", "Tien", "Tin", "Toan", "Tri", "Trieu", "Trung", "Tuan", "Tung", "Viet", "Vinh", "Vu"
        ]
        self.female_given = [
            "Ai", "An", "Anh", "Bach", "Ban", "Bich", "Binh", "Cam", "Chi", "Chau",
            "Cuc", "Dao", "Diep", "Dieu", "Diem", "Doan", "Duong", "Duyen", "Giang", "Ha",
            "Hai", "Hanh", "Hao", "Hien", "Hoa", "Hoai", "Hong", "Hue", "Huong", "Huyen",
            "Khanh", "Khue", "Kim", "Kieu", "Lan", "Le", "Lien", "Linh", "Loan", "Ly",
            "Mai", "Men", "Mi", "Minh", "Mo", "My", "Nga", "Ngan", "Ngoc", "Nguyet",
            "Nha", "Nham", "Nhi", "Nhung", "Nhu", "Oanh", "Phuong", "Quyen", "Quynh", "Sa",
            "Tam", "Thanh", "Thao", "Thi", "Thien", "Thoa", "Thom", "Thong", "Thu", "Thuy",
            "Tien", "Tinh", "Trang", "Trinh", "Truc", "Tu", "Uyen", "Van", "Vy", "Xuan", "Yen"
        ]

    def _make_name(self, rng, surname, gender):
        if gender == "M":
            return surname + " " + rng.choice(self.male_middles) + " " + rng.choice(self.male_given)
        return surname + " " + rng.choice(self.female_middles) + " " + rng.choice(self.female_given)

    def generate(self, n, root_birth_year=1900, max_children=4, with_in_laws=True):
        if n <= 0:
            return None, []

        rng = random.Random(self.seed)
        tree = FamilyTree()
        root_name = self._make_name(rng, "Nguyen", "M")
        tree.add_person(1, root_name, root_birth_year, parent_id=None, generation=1)
        root = tree.find_person(1)

        people = [root]
        candidates = [root]
        children_count = {1: 0}
        pos = 0
        next_id = 2

        while next_id <= n:
            while pos < len(candidates) and children_count.get(candidates[pos].pid, 0) >= max_children:
                pos += 1

            if pos < len(candidates):
                end = min(len(candidates), pos + max(1, (len(candidates) - pos) // 2 + 1))
                pool = candidates[pos:end]
                parent = rng.choice(pool) if pool else candidates[pos]
            else:
                parent = people[rng.randrange(len(people))]

            gender = rng.choice(["M", "F"])
            child_birth = min(2025, parent.birth_year + rng.randint(18, 35))
            ok, _ = tree.add_person(
                next_id,
                self._make_name(rng, "Nguyen", gender),
                child_birth,
                parent_id=parent.pid,
                generation=parent.generation + 1,
            )
            if ok:
                child = tree.find_person(next_id)
                children_count[parent.pid] = children_count.get(parent.pid, 0) + 1
                children_count[next_id] = 0
                people.append(child)
                candidates.append(child)
                next_id += 1

            if with_in_laws and next_id <= n and rng.random() < 0.25:
                spouse_gender = "F" if gender == "M" else "M"
                spouse_surname = "Nguyen" if rng.random() < 0.2 else rng.choice(self.surnames[1:])
                spouse_birth = max(1920, min(2025, child_birth + rng.randint(-3, 4)))
                ok_s, _ = tree.add_person(
                    next_id,
                    self._make_name(rng, spouse_surname, spouse_gender),
                    spouse_birth,
                    parent_id=None,
                    generation=child.generation,
                    spouse_id=child.pid,
                    is_in_law=True,
                )
                if ok_s:
                    spouse = tree.find_person(next_id)
                    child.spouse_id = spouse.pid
                    people.append(spouse)
                    next_id += 1

        return tree, people


def generate_synthetic_tree(num_people, max_children=4, seed=None):
    gen = FamilyDataGenerator(seed=seed if seed is not None else 202609)
    tree, people = gen.generate(num_people, root_birth_year=1900, max_children=max_children, with_in_laws=False)
    ref_dict = {p.pid: (p.name, p.birth_year, p.parent_id) for p in people}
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