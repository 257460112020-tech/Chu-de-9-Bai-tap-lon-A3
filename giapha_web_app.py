import json
import math
import random
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse


class PersonNode:
    """Nút thành viên trong cây gia phả (Con trưởng - Em kế) đồng thời là nút trong BST theo mã (pid)."""

    def __init__(self, pid, name, birth_year, parent_id=None, generation=1, spouse_id=None, is_in_law=False):
        self.pid = int(pid)
        self.name = str(name)
        self.birth_year = int(birth_year)
        self.parent_id = int(parent_id) if parent_id is not None else None
        self.generation = int(generation)
        self.spouse_id = int(spouse_id) if spouse_id is not None else None
        self.is_in_law = bool(is_in_law)

        self.parent = None
        self.first_child = None
        self.next_sibling = None

        self.bst_left = None
        self.bst_right = None

    def to_dict(self):
        return {
            "pid": self.pid,
            "name": self.name,
            "birth_year": self.birth_year,
            "parent_id": self.parent_id,
            "generation": self.generation,
            "spouse_id": self.spouse_id,
            "is_in_law": self.is_in_law,
        }


class CustomQueue:
    """Hàng đợi tự cài đặt bằng danh sách liên kết đơn cho duyệt theo từng đời (BFS)."""

    class QNode:
        def __init__(self, data):
            self.data = data
            self.next = None

    def __init__(self):
        self.head = None
        self.tail = None
        self.size = 0

    def is_empty(self):
        return self.size == 0

    def enqueue(self, item):
        node = self.QNode(item)
        if self.tail is None:
            self.head = self.tail = node
        else:
            self.tail.next = node
            self.tail = node
        self.size += 1

    def dequeue(self):
        if self.is_empty():
            return None
        val = self.head.data
        self.head = self.head.next
        if self.head is None:
            self.tail = None
        self.size -= 1
        return val


class PersonBST:
    """Cây nhị phân tìm kiếm (BST) tự cài đặt, khóa là mã thành viên (pid)."""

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
            if node.pid < curr.pid:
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
        target = int(pid)
        curr = self.root
        while curr is not None:
            if target == curr.pid:
                return curr
            if target < curr.pid:
                curr = curr.bst_left
            else:
                curr = curr.bst_right
        return None


class FamilyTree:
    """Cây gia phả đa thế hệ (Con trưởng - Em kế) + BST + thuật toán đệ quy, BFS, sắp xếp & tìm kiếm."""

    def __init__(self):
        self.root = None
        self.bst = PersonBST()
        self.ref_dict = {}  # Chỉ dùng để đối chứng khi kiểm thử/benchmark
        self.total_nodes = 0

    def find_person(self, pid):
        try:
            key = int(pid)
        except (TypeError, ValueError):
            return None
        return self.bst.search(key)

    def is_ancestor(self, ancestor_node, target_node):
        """Kiểm tra ancestor_node có phải là tổ tiên của target_node hay không."""
        if ancestor_node is None or target_node is None:
            return False
        if ancestor_node.pid == target_node.pid:
            return True
        visited = set()
        curr = target_node
        while curr is not None:
            if curr.pid in visited:
                return True
            visited.add(curr.pid)
            if curr.pid == ancestor_node.pid:
                return True
            curr = curr.parent
        return False

    def _insert_child_sorted(self, parent, new_child):
        """Chèn con vào danh sách em kế sao cho tăng dần theo năm sinh, trùng năm sinh thì tăng dần theo mã."""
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

    def add_person(self, pid, name, birth_year, parent_id=None, generation=None, spouse_id=None, is_in_law=False):
        pid_int = int(pid)
        year_int = int(birth_year)
        parent_int = int(parent_id) if parent_id not in (None, "", "None") else None

        if self.find_person(pid_int) is not None:
            return False, f"Mã {pid_int} đã tồn tại trên cây."

        if parent_int is None:
            if self.root is not None and not is_in_law:
                return False, "Cây đã có Thủy tổ (Đời 1). Vui lòng nhập mã Cha/Mẹ để thêm thành viên."
            gen_val = generation if generation is not None else 1
            new_node = PersonNode(pid_int, name, year_int, parent_id=None, generation=gen_val, spouse_id=spouse_id, is_in_law=is_in_law)
            if self.root is None and not is_in_law:
                self.root = new_node
            self.bst.insert(new_node)
            self.ref_dict[pid_int] = (new_node.name, new_node.birth_year, new_node.parent_id)
            self.total_nodes += 1
            return True, f"Đã thêm thành công {new_node.name} (Mã {pid_int})."

        parent_node = self.find_person(parent_int)
        if parent_node is None:
            return False, f"Không tìm thấy Cha/Mẹ có mã {parent_int}."

        if pid_int == parent_int:
            return False, "Chặn vòng lặp quan hệ: Một người không thể là cha/mẹ của chính mình."

        new_node = PersonNode(pid_int, name, year_int, parent_id=parent_int, generation=parent_node.generation + 1, spouse_id=spouse_id, is_in_law=is_in_law)
        new_node.parent = parent_node

        if self.is_ancestor(new_node, parent_node):
            return False, f"Chặn vòng lặp quan hệ: Mã {pid_int} không thể là tổ tiên của mã {parent_int}."

        self.bst.insert(new_node)
        self.ref_dict[pid_int] = (new_node.name, new_node.birth_year, new_node.parent_id)
        self._insert_child_sorted(parent_node, new_node)
        self.total_nodes += 1
        return True, f"Đã thêm con {new_node.name} (Mã {pid_int}) cho {parent_node.name} (Mã {parent_int})."

    def check_cycle_before_link(self, child_id, new_parent_id):
        """Kiểm tra trước khi nối quan hệ (child_id làm con của new_parent_id) có tạo vòng lặp không."""
        child = self.find_person(child_id)
        parent = self.find_person(new_parent_id)
        if not child or not parent:
            return False, "Không tìm thấy một hoặc cả hai mã thành viên."
        if child.pid == parent.pid:
            return True, f"CHẶN VÒNG LẶP: Mã {child.pid} không thể là cha/mẹ của chính mình."
        if self.is_ancestor(child, parent):
            return True, f"CHẶN VÒNG LẶP: {child.name} (#{child.pid}) là tổ tiên của {parent.name} (#{parent.pid})."
        return False, f"Hợp lệ: Nối {child.name} (#{child.pid}) làm con của {parent.name} (#{parent.pid}) không tạo vòng lặp."

    def traverse_by_generations(self):
        """Duyệt cây theo từng đời (BFS theo mức) sử dụng hàng đợi tự cài đặt CustomQueue."""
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
        """Đệ quy đếm tổng số hậu duệ của person."""
        if person is None:
            return 0
        total = 0
        child = person.first_child
        while child is not None:
            total += 1 + self.count_descendants(child)
            child = child.next_sibling
        return total

    def depth(self, person):
        """Đệ quy tính chiều cao/độ sâu của cây con tính từ person (nút lá có độ sâu 1)."""
        if person is None:
            return 0
        max_child_depth = 0
        child = person.first_child
        while child is not None:
            d = self.depth(child)
            if d > max_child_depth:
                max_child_depth = d
            child = child.next_sibling
        return 1 + max_child_depth

    def get_node_level(self, node):
        """Đệ quy tính đời (mức tính từ Thủy tổ = 1) của nút."""
        if node is None:
            return 0
        if node.parent is None:
            return 1
        return 1 + self.get_node_level(node.parent)

    def find_lca(self, curr, u, v):
        """Đệ quy tìm tổ tiên chung gần nhất (LCA) của u và v trên cây tổng quát."""
        if curr is None or curr.pid == u.pid or curr.pid == v.pid:
            return curr
        found_count = 0
        candidate = None
        child = curr.first_child
        while child is not None:
            res = self.find_lca(child, u, v)
            if res is not None:
                found_count += 1
                candidate = res
            child = child.next_sibling
        if found_count >= 2:
            return curr
        return candidate

    def render_tree_text(self, node=None, prefix="", is_last=True, gen_idx=0):
        """Đệ quy dựng chuỗi cây gia phả dạng nhánh ASCII."""
        target = self.root if node is None else node
        if target is None:
            return "Cây gia phả trống."
        lines = []

        def _walk(curr, pfx, last, g):
            if curr is None:
                return
            if curr.pid == self.root.pid and g == 0:
                lines.append(f"[Đời 1] {curr.name} ({curr.birth_year}) • Mã: {curr.pid}")
            else:
                conn = "└── " if last else "├── "
                lines.append(f"{pfx}{conn}[Đời {g + 1}] {curr.name} ({curr.birth_year}) • Mã: {curr.pid}")
            new_pfx = pfx + ("    " if last else "│   ")
            child = curr.first_child
            while child is not None:
                nxt = child.next_sibling
                _walk(child, new_pfx, nxt is None, g + 1)
                child = nxt

        _walk(target, prefix, is_last, gen_idx)
        return "\n".join(lines)

    def _before(self, a, b):
        if a.birth_year != b.birth_year:
            return a.birth_year < b.birth_year
        return a.pid < b.pid

    def _merge(self, left, right):
        merged = []
        i = j = 0
        while i < len(left) and j < len(right):
            if self._before(left[i], right[j]):
                merged.append(left[i])
                i += 1
            else:
                merged.append(right[j])
                j += 1
        while i < len(left):
            merged.append(left[i])
            i += 1
        while j < len(right):
            merged.append(right[j])
            j += 1
        return merged

    def merge_sort_people(self, items):
        """Sắp xếp trộn (Merge Sort) tự cài đặt theo (birth_year tăng dần, pid tăng dần)."""
        if len(items) <= 1:
            return list(items)
        mid = len(items) // 2
        return self._merge(self.merge_sort_people(items[:mid]), self.merge_sort_people(items[mid:]))

    def binary_search_birthyear(self, sorted_people, target_year):
        """Tìm kiếm nhị phân tự cài đặt trên danh sách đã sắp xếp theo năm sinh tăng dần."""
        target = int(target_year)
        lo, hi = 0, len(sorted_people) - 1
        hit = -1
        while lo <= hi:
            mid = (lo + hi) // 2
            y = sorted_people[mid].birth_year
            if y == target:
                hit = mid
                break
            if y < target:
                lo = mid + 1
            else:
                hi = mid - 1
        if hit == -1:
            return []
        left_idx = hit
        while left_idx - 1 >= 0 and sorted_people[left_idx - 1].birth_year == target:
            left_idx -= 1
        right_idx = hit
        while right_idx + 1 < len(sorted_people) and sorted_people[right_idx + 1].birth_year == target:
            right_idx += 1
        return sorted_people[left_idx : right_idx + 1]

    def search_in_generation_by_year(self, gen_num, target_year):
        gens = self.traverse_by_generations()
        idx = int(gen_num) - 1
        if idx < 0 or idx >= len(gens):
            return [], []
        sorted_gen = self.merge_sort_people(gens[idx])
        matches = self.binary_search_birthyear(sorted_gen, target_year)
        return matches, sorted_gen

    def get_ancestors(self, pid):
        node = self.find_person(pid)
        if not node:
            return []
        res = []
        visited = set()
        curr = node.parent
        while curr is not None and curr.pid not in visited:
            visited.add(curr.pid)
            res.append(curr)
            curr = curr.parent
        return res

    def get_siblings(self, pid):
        node = self.find_person(pid)
        if not node or not node.parent:
            return []
        sibs = []
        curr = node.parent.first_child
        while curr is not None:
            if curr.pid != node.pid:
                sibs.append(curr)
            curr = curr.next_sibling
        return sibs

    def get_children(self, pid):
        node = self.find_person(pid)
        if not node:
            return []
        kids = []
        curr = node.first_child
        while curr is not None:
            kids.append(curr)
            curr = curr.next_sibling
        return kids

    def get_relationship(self, pid1, pid2):
        u = self.find_person(pid1)
        v = self.find_person(pid2)
        if not u or not v:
            return {"error": "Không tìm thấy một hoặc cả hai thành viên theo mã."}
        if u.pid == v.pid:
            return {
                "summary": f"{u.name} (#{u.pid}) và #{v.pid} là cùng một người.",
                "lca": u.to_dict(),
                "level_u": self.get_node_level(u),
                "level_v": self.get_node_level(v),
                "dist_u": 0,
                "dist_v": 0,
            }

        anc_u = self.get_ancestors(u.pid)
        anc_v = self.get_ancestors(v.pid)
        ids_u = [a.pid for a in anc_u]
        ids_v = [a.pid for a in anc_v]

        lca = self.find_lca(self.root, u, v)
        lvl_u = self.get_node_level(u)
        lvl_v = self.get_node_level(v)
        lvl_lca = self.get_node_level(lca) if lca else 1
        d_u = lvl_u - lvl_lca
        d_v = lvl_v - lvl_lca

        if u.spouse_id == v.pid or v.spouse_id == u.pid:
            summary = f"{u.name} và {v.name} là vợ/chồng."
        elif v.pid in ids_u:
            bac = ids_u.index(v.pid) + 1
            summary = f"{v.name} là tổ tiên trực hệ (cách {bac} đời) của {u.name}."
        elif u.pid in ids_v:
            bac = ids_v.index(u.pid) + 1
            summary = f"{u.name} là tổ tiên trực hệ (cách {bac} đời) của {v.name}."
        elif u.parent_id is not None and u.parent_id == v.parent_id:
            summary = f"{u.name} và {v.name} là anh/chị/em ruột (cùng cha/mẹ #{u.parent_id})."
        else:
            lca_name = lca.name if lca else "Không xác định"
            same_gen = "cùng đời" if lvl_u == lvl_v else "khác đời"
            summary = f"{u.name} và {v.name} ({same_gen}), tổ tiên chung gần nhất: {lca_name} (Đời {lvl_lca})."

        return {
            "summary": summary,
            "lca": lca.to_dict() if lca else None,
            "level_u": lvl_u,
            "level_v": lvl_v,
            "dist_u": d_u,
            "dist_v": d_v,
        }


class FamilyDataGenerator:
    """Bộ sinh dữ liệu hư cấu đa thế hệ (10^3 - 10^5 người)."""

    SURNAMES = ["Nguyễn", "Trần", "Lê", "Phạm", "Hoàng", "Huỳnh", "Phan", "Vũ", "Đặng", "Bùi", "Đỗ", "Ngô"]
    MALE_MIDS = ["Văn", "Minh", "Quang", "Đức", "Hoàng", "Gia", "Thanh", "Tuấn", "Hữu", "Xuân", "Minh Đức", "Quang Huy"]
    FEMALE_MIDS = ["Thị", "Thu", "Ngọc", "Phương", "Khánh", "Diễm", "Bích", "Mỹ", "Thảo", "Kim", "Ngọc Anh", "Thu Hà"]
    MALE_GIVEN = ["An", "Bảo", "Bình", "Cường", "Đạt", "Dũng", "Duy", "Hải", "Hào", "Hiếu", "Hưng", "Khang", "Khoa", "Khôi", "Kiên", "Lâm", "Long", "Minh", "Nam", "Nghĩa", "Nhật", "Phong", "Phúc", "Quân", "Sơn", "Tài", "Thắng", "Thịnh", "Trung", "Tuấn", "Tùng", "Việt", "Vinh"]
    FEMALE_GIVEN = ["Anh", "Bích", "Chi", "Châu", "Diễm", "Dung", "Duyên", "Giang", "Hà", "Hải", "Hạnh", "Hiền", "Hoa", "Hồng", "Huệ", "Hương", "Huyền", "Khánh", "Kim", "Lan", "Linh", "Loan", "Ly", "Mai", "My", "Nga", "Ngân", "Ngọc", "Nhi", "Nhung", "Oanh", "Phương", "Quỳnh", "Thảo", "Thi", "Thùy", "Trang", "Trinh", "Uyên", "Vân", "Vy", "Xuân", "Yến"]

    def __init__(self, seed=202609):
        self.seed = int(seed)

    def _random_name(self, rng, surname, gender):
        if gender == "M":
            return f"{surname} {rng.choice(self.MALE_MIDS)} {rng.choice(self.MALE_GIVEN)}"
        return f"{surname} {rng.choice(self.FEMALE_MIDS)} {rng.choice(self.FEMALE_GIVEN)}"

    def generate(self, n, root_birth_year=1895, max_children=4):
        rng = random.Random(self.seed)
        tree = FamilyTree()
        root_name = self._random_name(rng, "Nguyễn", "M")
        tree.add_person(1, root_name, root_birth_year, parent_id=None, generation=1)
        root = tree.find_person(1)

        candidates = [root]
        child_counts = {1: 0}
        pos = 0
        next_id = 2

        while next_id <= n:
            while pos < len(candidates) and child_counts.get(candidates[pos].pid, 0) >= max_children:
                pos += 1
            if pos < len(candidates):
                end = min(len(candidates), pos + max(1, (len(candidates) - pos) // 2 + 1))
                parent = rng.choice(candidates[pos:end])
            else:
                parent = candidates[rng.randrange(len(candidates))]

            gender = rng.choice(["M", "F"])
            birth = min(2025, parent.birth_year + rng.randint(19, 34))
            ok, _ = tree.add_person(next_id, self._random_name(rng, "Nguyễn", gender), birth, parent_id=parent.pid)
            if ok:
                child = tree.find_person(next_id)
                child_counts[parent.pid] = child_counts.get(parent.pid, 0) + 1
                child_counts[next_id] = 0
                candidates.append(child)
                next_id += 1

        return tree


def build_sample_tree():
    tree = FamilyTree()
    sample_rows = [
        (10, "Cụ Nguyễn Phúc Tổ", 1895, None),
        (5, "Ông Nguyễn Văn Trưởng", 1922, 10),
        (15, "Bà Nguyễn Thị Thứ", 1925, 10),
        (3, "Ông Nguyễn Văn An", 1948, 5),
        (7, "Ông Nguyễn Văn Bình", 1951, 5),
        (12, "Bà Trần Thị Cúc", 1953, 15),
        (18, "Ông Trần Văn Dũng", 1951, 15),
        (2, "Anh Nguyễn Minh Khang", 1978, 3),
        (4, "Chị Nguyễn Bảo Ngọc", 1981, 3),
        (6, "Anh Nguyễn Quốc Bảo", 1980, 7),
        (1, "Cháu Nguyễn Gia Huy", 2006, 2),
    ]
    for pid, name, year, p_id in sample_rows:
        tree.add_person(pid, name, year, p_id)
    return tree


def run_benchmark(max_n=100000, repeats=3, seed=4209):
    sizes = [1000, 2000, 4000, 8000, 16000, 32000, 64000, 100000]
    sizes = [s for s in sizes if s <= max_n]
    if not sizes or sizes[-1] != max_n:
        sizes.append(max_n)

    bfs_ms = []
    dfs_ms = []
    tree_10k = None

    for idx, sz in enumerate(sizes):
        gen = FamilyDataGenerator(seed=seed + idx)
        t_obj = gen.generate(sz)
        if sz == 10000:
            tree_10k = t_obj

        b_runs = []
        d_runs = []
        for _ in range(max(2, repeats)):
            t0 = time.perf_counter()
            _ = t_obj.traverse_by_generations()
            b_runs.append((time.perf_counter() - t0) * 1000.0)

            t1 = time.perf_counter()
            _ = t_obj.count_descendants(t_obj.root)
            d_runs.append((time.perf_counter() - t1) * 1000.0)

        bfs_ms.append(round(min(b_runs), 4))
        dfs_ms.append(round(min(d_runs), 4))

    if tree_10k is None:
        tree_10k = FamilyDataGenerator(seed=seed + 99).generate(min(10000, max_n))

    gens_10k = tree_10k.traverse_by_generations()
    gen_counts_10k = [{"generation": i + 1, "count": len(g)} for i, g in enumerate(gens_10k)]

    return {
        "sizes": sizes,
        "bfs_ms": bfs_ms,
        "dfs_ms": dfs_ms,
        "gen_counts_10k": gen_counts_10k,
    }


def serialize_tree_graph(tree, max_nodes=250):
    if not tree.root:
        return {"nodes": [], "edges": [], "truncated": False}
    gens = tree.traverse_by_generations()
    nodes = []
    edges = []
    seen = set()
    truncated = False

    for g_idx, group in enumerate(gens):
        for p in group:
            if len(nodes) >= max_nodes:
                truncated = True
                break
            seen.add(p.pid)
            nodes.append({
                "pid": p.pid,
                "name": p.name,
                "birth_year": p.birth_year,
                "parent_id": p.parent_id,
                "generation": g_idx + 1,
                "descendants": tree.count_descendants(p) if tree.total_nodes <= 1500 else 0,
            })
        if truncated:
            break

    for n in nodes:
        if n["parent_id"] in seen:
            edges.append({"source": n["parent_id"], "target": n["pid"]})

    return {"nodes": nodes, "edges": edges, "truncated": truncated}


HTML_PAGE = r"""<!DOCTYPE html>
<html lang="vi">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>GiaPha-OS Python • Chủ đề 09: Cây gia phả</title>
<style>
  :root {
    --bg: #f6f8fc;
    --card: #ffffff;
    --ink: #0f172a;
    --muted: #64748b;
    --line: #e2e8f0;
    --brand: #1d4ed8;
    --brand-soft: #eff6ff;
    --teal: #0f766e;
    --amber: #b45309;
    --rose: #be123c;
  }
  * { box-sizing: border-box; }
  body {
    margin: 0;
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
    background: var(--bg);
    color: var(--ink);
    display: flex;
    flex-direction: column;
    min-height: 100vh;
  }
  header {
    background: var(--card);
    border-bottom: 1px solid var(--line);
    padding: 12px 20px;
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    justify-content: space-between;
    gap: 12px;
  }
  .brand-wrap { display: flex; align-items: center; gap: 10px; }
  .badge {
    background: var(--brand);
    color: #fff;
    font-weight: 700;
    font-size: 12px;
    padding: 4px 10px;
    border-radius: 999px;
  }
  h1 { margin: 0; font-size: 17px; font-weight: 700; }
  .sub { font-size: 12px; color: var(--muted); }
  .stats-pill {
    display: flex;
    gap: 12px;
    font-size: 12px;
    font-weight: 600;
    background: var(--brand-soft);
    color: var(--brand);
    padding: 6px 12px;
    border-radius: 10px;
    border: 1px solid #bfdbfe;
  }
  .layout {
    display: grid;
    grid-template-columns: 350px 1fr;
    gap: 14px;
    padding: 14px;
    flex: 1;
  }
  @media (max-width: 980px) {
    .layout { grid-template-columns: 1fr; }
  }
  .panel {
    background: var(--card);
    border: 1px solid var(--line);
    border-radius: 14px;
    padding: 14px;
    box-shadow: 0 1px 2px rgba(15, 23, 42, 0.04);
  }
  .sec-title {
    font-size: 12px;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.04em;
    color: var(--muted);
    margin: 12px 0 6px;
  }
  .sec-title:first-child { margin-top: 0; }
  .row { display: flex; gap: 8px; margin-bottom: 8px; }
  input, select {
    width: 100%;
    padding: 7px 9px;
    border: 1px solid #cbd5e1;
    border-radius: 8px;
    font-size: 13px;
    background: #fff;
  }
  button {
    border: 1px solid #cbd5e1;
    background: #fff;
    color: var(--ink);
    padding: 7px 11px;
    border-radius: 8px;
    font-size: 13px;
    font-weight: 600;
    cursor: pointer;
    transition: all 0.15s ease;
  }
  button:hover { background: #f1f5f9; }
  button.primary {
    background: var(--brand);
    color: #fff;
    border-color: var(--brand);
  }
  button.primary:hover { background: #1e40af; }
  button.warn {
    background: #fff1f2;
    color: var(--rose);
    border-color: #fecdd3;
  }
  .tabs { display: flex; gap: 6px; margin-bottom: 12px; flex-wrap: wrap; }
  .tab-btn.active {
    background: var(--brand);
    color: #fff;
    border-color: var(--brand);
  }
  #mindmap-wrap {
    position: relative;
    height: 540px;
    border: 1px solid var(--line);
    border-radius: 12px;
    background: #f8fafc;
    overflow: hidden;
  }
  svg#mindmap { width: 100%; height: 100%; display: block; }
  .tree-ascii {
    font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
    font-size: 12.5px;
    line-height: 1.5;
    background: #0f172a;
    color: #e2e8f0;
    padding: 12px;
    border-radius: 10px;
    max-height: 260px;
    overflow: auto;
    white-space: pre;
    margin-top: 10px;
  }
  .result-box {
    background: #f8fafc;
    border: 1px solid var(--line);
    border-radius: 10px;
    padding: 10px 12px;
    font-size: 13px;
    line-height: 1.5;
    margin-top: 8px;
    white-space: pre-wrap;
  }
  table { width: 100%; border-collapse: collapse; font-size: 12.5px; margin-top: 8px; }
  th, td { border: 1px solid var(--line); padding: 7px 9px; text-align: left; }
  th { background: #f1f5f9; font-weight: 700; }
  .chart-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(280px, 1fr));
    gap: 12px;
    margin-top: 10px;
  }
  .chart-card {
    border: 1px solid var(--line);
    border-radius: 12px;
    padding: 10px;
    background: #fff;
  }
  canvas { width: 100%; height: 240px; display: block; }
</style>
</head>
<body>
<header>
  <div class="brand-wrap">
    <span class="badge">PYTHON BACKEND</span>
    <div>
      <h1>GiaPha-OS • Chủ đề 09: Cây gia phả</h1>
      <div class="sub">Con trưởng – Em kế • BST tự cài đặt • Hàng đợi BFS • Đệ quy LCA/Đếm hậu duệ • Merge Sort & Binary Search</div>
    </div>
  </div>
  <div class="stats-pill" id="stats-pill">Đang tải...</div>
</header>

<div class="layout">
  <aside class="panel">
    <div class="sec-title">1. Tra cứu & Quan hệ</div>
    <div class="row">
      <input id="q-pid" type="number" placeholder="Mã người (BST)" value="1" />
      <button class="primary" onclick="lookupPerson()">Tra BST</button>
    </div>
    <div class="row">
      <input id="r-id1" type="number" placeholder="Mã 1" value="1" />
      <input id="r-id2" type="number" placeholder="Mã 2" value="6" />
      <button onclick="checkRelation()">Quan hệ / LCA</button>
    </div>

    <div class="sec-title">2. Thêm người / Thêm con & Chặn vòng lặp</div>
    <div class="row">
      <input id="a-pid" type="number" placeholder="Mã mới" />
      <input id="a-year" type="number" placeholder="Năm sinh" value="1998" />
    </div>
    <div class="row">
      <input id="a-name" type="text" placeholder="Họ và tên" />
      <input id="a-parent" type="number" placeholder="Mã Cha/Mẹ" />
    </div>
    <div class="row">
      <button class="primary" style="flex:1" onclick="addPerson()">Thêm thành viên</button>
      <button class="warn" onclick="testCycle()">Test vòng lặp</button>
    </div>

    <div class="sec-title">3. Tìm theo đời & Năm sinh (Merge Sort + BinSearch)</div>
    <div class="row">
      <input id="s-gen" type="number" placeholder="Đời (1..k)" value="3" />
      <input id="s-year" type="number" placeholder="Năm sinh" value="1951" />
      <button onclick="searchByYear()">Tìm</button>
    </div>

    <div class="sec-title">4. Sinh dữ liệu hư cấu (10³ – 10⁵)</div>
    <div class="row">
      <select id="gen-n">
        <option value="11">Mẫu nhỏ (11 người)</option>
        <option value="1000">1,000 người (10³)</option>
        <option value="5000">5,000 người</option>
        <option value="10000">10,000 người (10⁴)</option>
        <option value="50000">50,000 người</option>
        <option value="100000">100,000 người (10⁵)</option>
      </select>
      <button class="primary" onclick="generateDataset()">Sinh cây</button>
    </div>

    <div class="result-box" id="action-log">Sẵn sàng thao tác với Python backend.</div>
  </aside>

  <main class="panel">
    <div class="tabs">
      <button class="tab-btn active" id="tab-mindmap" onclick="switchTab('mindmap')">Mindmap & Cây gia phả</button>
      <button class="tab-btn" id="tab-generations" onclick="switchTab('generations')">Duyệt theo đời (BFS)</button>
      <button class="tab-btn" id="tab-complexity" onclick="switchTab('complexity')">Độ phức tạp thuật toán</button>
      <button class="tab-btn" id="tab-benchmark" onclick="switchTab('benchmark')">Thực nghiệm & Biểu đồ (10³–10⁵)</button>
    </div>

    <section id="view-mindmap">
      <div class="row" style="align-items:center; justify-content:space-between;">
        <div class="sub" id="mindmap-caption">Sơ đồ phân cấp các thế hệ (kéo thả nút, click nút để chọn mã 1).</div>
        <button onclick="refreshAll()">Làm mới sơ đồ</button>
      </div>
      <div id="mindmap-wrap">
        <svg id="mindmap"></svg>
      </div>
      <div class="tree-ascii" id="ascii-tree"></div>
    </section>

    <section id="view-generations" style="display:none;">
      <button class="primary" onclick="loadGenerations()">Tải danh sách theo từng đời (Hàng đợi tự cài đặt)</button>
      <div id="gen-output" class="result-box">Nhấn nút để duyệt theo từng đời.</div>
    </section>

    <section id="view-complexity" style="display:none;">
      <h3>Phân tích độ phức tạp (theo số người N, chiều cao cây H, số thành viên cùng đời M)</h3>
      <table>
        <thead>
          <tr>
            <th>Chức năng / Thuật toán</th>
            <th>Cấu trúc / Cách cài đặt</th>
            <th>Thời gian (Time)</th>
            <th>Không gian (Space)</th>
          </tr>
        </thead>
        <tbody>
          <tr>
            <td>Tra cứu người theo mã (pid)</td>
            <td>BST khóa pid tự cài đặt</td>
            <td>O(log N) trung bình, O(N) lệch</td>
            <td>O(1) lặp / O(H) đệ quy</td>
          </tr>
          <tr>
            <td>Duyệt theo từng đời (BFS)</td>
            <td>Hàng đợi liên kết đơn CustomQueue</td>
            <td>O(N)</td>
            <td>O(W) — độ rộng đời lớn nhất</td>
          </tr>
          <tr>
            <td>Đếm hậu duệ &amp; Tính độ sâu</td>
            <td>Đệ quy trên cây Con trưởng – Em kế</td>
            <td>O(N)</td>
            <td>O(H) ngăn xếp đệ quy</td>
          </tr>
          <tr>
            <td>Tìm tổ tiên chung gần nhất (LCA)</td>
            <td>Đệ quy hậu thứ tự / duyệt cha</td>
            <td>O(N) trường hợp xấu</td>
            <td>O(H)</td>
          </tr>
          <tr>
            <td>Sắp xếp con / cùng đời &amp; Tìm năm sinh</td>
            <td>Merge Sort + Binary Search tự cài đặt</td>
            <td>O(M log M) xếp + O(log M) tìm</td>
            <td>O(M)</td>
          </tr>
          <tr>
            <td>Kiểm tra chặn vòng lặp tổ tiên</td>
            <td>Duyệt ngược lên parent kèm tập thăm</td>
            <td>O(H)</td>
            <td>O(H)</td>
          </tr>
        </tbody>
      </table>
    </section>

    <section id="view-benchmark" style="display:none;">
      <div class="row">
        <button class="primary" onclick="runBenchmarkUI()">Chạy thực nghiệm (10³ → 10⁵ người)</button>
      </div>
      <div class="chart-grid">
        <div class="chart-card">
          <div class="sub" style="font-weight:700; margin-bottom:6px;">Số người mỗi đời (mẫu N = 10,000)</div>
          <canvas id="chart-gens" width="420" height="240"></canvas>
        </div>
        <div class="chart-card">
          <div class="sub" style="font-weight:700; margin-bottom:6px;">Thời gian BFS vs Đệ quy (ms) theo N</div>
          <canvas id="chart-time" width="420" height="240"></canvas>
        </div>
      </div>
      <div id="bench-table" class="result-box">Chưa chạy thực nghiệm.</div>
    </section>
  </main>
</div>

<script>
let CURRENT_GRAPH = { nodes: [], edges: [], truncated: false };
let NODE_POS = {};
let DRAG_PID = null;

function setLog(msg) {
  document.getElementById("action-log").textContent = msg;
}

function switchTab(name) {
  ["mindmap", "generations", "complexity", "benchmark"].forEach(t => {
    document.getElementById("view-" + t).style.display = (t === name) ? "block" : "none";
    document.getElementById("tab-" + t).classList.toggle("active", t === name);
  });
  if (name === "generations") loadGenerations();
}

async function apiPost(path, payload = {}) {
  const res = await fetch(path, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  return res.json();
}

async function refreshAll() {
  const res = await fetch("/api/state");
  const data = await res.json();
  document.getElementById("stats-pill").textContent =
    `Thành viên: ${data.total_nodes.toLocaleString("vi-VN")} | Số đời: ${data.depth}`;
  document.getElementById("ascii-tree").textContent = data.ascii_tree;
  CURRENT_GRAPH = data.graph;
  document.getElementById("mindmap-caption").textContent = data.graph.truncated
    ? `Hiển thị tối đa ${data.graph.nodes.length} nút đầu tiên (cây lớn ${data.total_nodes.toLocaleString("vi-VN")} người).`
    : `Sơ đồ phân cấp ${data.graph.nodes.length} nút (kéo thả nút tự do, click nút để chọn Mã 1).`;
  layoutMindmap();
  renderMindmap();
}

function layoutMindmap() {
  NODE_POS = {};
  const wrap = document.getElementById("mindmap-wrap");
  const width = Math.max(wrap.clientWidth || 760, 520);
  const byGen = {};
  CURRENT_GRAPH.nodes.forEach(n => {
    if (!byGen[n.generation]) byGen[n.generation] = [];
    byGen[n.generation].push(n);
  });
  const gens = Object.keys(byGen).map(Number).sort((a, b) => a - b);
  gens.forEach((g, idx) => {
    const list = byGen[g];
    const y = 65 + idx * 105;
    const step = (width - 120) / (list.length + 1);
    list.forEach((node, i) => {
      NODE_POS[node.pid] = { x: 60 + step * (i + 1), y, node };
    });
  });
}

function renderMindmap() {
  const svg = document.getElementById("mindmap");
  svg.innerHTML = "";
  const ns = "http://www.w3.org/2000/svg";

  CURRENT_GRAPH.edges.forEach(e => {
    const a = NODE_POS[e.source];
    const b = NODE_POS[e.target];
    if (!a || !b) return;
    const path = document.createElementNS(ns, "path");
    const midY = (a.y + b.y) / 2;
    path.setAttribute("d", `M ${a.x} ${a.y + 20} C ${a.x} ${midY}, ${b.x} ${midY}, ${b.x} ${b.y - 20}`);
    path.setAttribute("fill", "none");
    path.setAttribute("stroke", "#94a3b8");
    path.setAttribute("stroke-width", "1.8");
    svg.appendChild(path);
  });

  Object.values(NODE_POS).forEach(({ x, y, node }) => {
    const g = document.createElementNS(ns, "g");
    g.style.cursor = "grab";

    const rect = document.createElementNS(ns, "rect");
    rect.setAttribute("x", x - 62);
    rect.setAttribute("y", y - 20);
    rect.setAttribute("width", 124);
    rect.setAttribute("height", 40);
    rect.setAttribute("rx", 10);
    rect.setAttribute("fill", "#ffffff");
    rect.setAttribute("stroke", "#1d4ed8");
    rect.setAttribute("stroke-width", "1.6");

    const t1 = document.createElementNS(ns, "text");
    t1.setAttribute("x", x);
    t1.setAttribute("y", y - 3);
    t1.setAttribute("text-anchor", "middle");
    t1.setAttribute("font-size", "11.5");
    t1.setAttribute("font-weight", "700");
    t1.setAttribute("fill", "#0f172a");
    const shortName = node.name.split(" ").slice(-2).join(" ");
    t1.textContent = `${shortName} (#${node.pid})`;

    const t2 = document.createElementNS(ns, "text");
    t2.setAttribute("x", x);
    t2.setAttribute("y", y + 12);
    t2.setAttribute("text-anchor", "middle");
    t2.setAttribute("font-size", "10.5");
    t2.setAttribute("fill", "#64748b");
    t2.textContent = `Đời ${node.generation} • NS ${node.birth_year}`;

    g.appendChild(rect);
    g.appendChild(t1);
    g.appendChild(t2);

    g.addEventListener("mousedown", ev => {
      DRAG_PID = node.pid;
      document.getElementById("q-pid").value = node.pid;
      document.getElementById("r-id1").value = node.pid;
      ev.stopPropagation();
    });

    svg.appendChild(g);
  });
}

window.addEventListener("mousemove", ev => {
  if (DRAG_PID === null || !NODE_POS[DRAG_PID]) return;
  const rect = document.getElementById("mindmap").getBoundingClientRect();
  NODE_POS[DRAG_PID].x = ev.clientX - rect.left;
  NODE_POS[DRAG_PID].y = ev.clientY - rect.top;
  renderMindmap();
});

window.addEventListener("mouseup", () => {
  DRAG_PID = null;
});

async function lookupPerson() {
  const pid = document.getElementById("q-pid").value;
  const data = await apiPost("/api/find", { pid });
  if (!data.found) return setLog(data.message);
  setLog(
    `[BST] Mã #${data.person.pid} — ${data.person.name} (${data.person.birth_year})\n` +
    `• Đời: ${data.level} | Hậu duệ (đệ quy): ${data.descendants}\n` +
    `• Tổ tiên: ${data.ancestors.map(a => `${a.name} (#${a.pid})`).join(" -> ") || "Không có"}\n` +
    `• Anh chị em: ${data.siblings.map(s => `${s.name} (#${s.pid})`).join(", ") || "Không có"}`
  );
}

async function checkRelation() {
  const id1 = document.getElementById("r-id1").value;
  const id2 = document.getElementById("r-id2").value;
  const data = await apiPost("/api/relation", { id1, id2 });
  if (data.error) return setLog(data.error);
  setLog(`${data.summary}\n• Khoảng cách từ LCA: Người 1 cách ${data.dist_u} đời, Người 2 cách ${data.dist_v} đời.`);
}

async function addPerson() {
  const pid = document.getElementById("a-pid").value;
  const name = document.getElementById("a-name").value;
  const birth_year = document.getElementById("a-year").value;
  const parent_id = document.getElementById("a-parent").value;
  const res = await apiPost("/api/add", { pid, name, birth_year, parent_id });
  setLog(res.message);
  if (res.ok) refreshAll();
}

async function testCycle() {
  const child_id = document.getElementById("r-id2").value || "10";
  const new_parent_id = document.getElementById("r-id1").value || "1";
  const res = await apiPost("/api/check_cycle", { child_id, new_parent_id });
  setLog(res.message);
}

async function searchByYear() {
  const gen = document.getElementById("s-gen").value;
  const year = document.getElementById("s-year").value;
  const res = await apiPost("/api/search_year", { gen, year });
  if (!res.matches || !res.matches.length) {
    return setLog(`Đời ${gen}: Không tìm thấy thành viên sinh năm ${year} (đã xếp tăng dần & tìm kiếm nhị phân).`);
  }
  setLog(
    `Đời ${gen} — Tìm thấy ${res.matches.length} người sinh năm ${year}:\n` +
    res.matches.map(m => `- ${m.name} (#${m.pid}, NS ${m.birth_year})`).join("\n")
  );
}

async function generateDataset() {
  const n = Number(document.getElementById("gen-n").value);
  setLog(`Đang sinh ${n.toLocaleString("vi-VN")} thành viên trên Python...`);
  const res = await apiPost("/api/generate", { n });
  setLog(res.message);
  refreshAll();
}

async function loadGenerations() {
  const res = await fetch("/api/generations");
  const data = await res.json();
  const box = document.getElementById("gen-output");
  box.textContent = data.generations.map(g =>
    `Đời ${g.generation} (${g.count} người): ` + g.sample.map(p => `${p.name} [#${p.pid}, ${p.birth_year}]`).join(", ")
  ).join("\n\n");
}

function drawBarChart(canvasId, labels, values, color) {
  const c = document.getElementById(canvasId);
  const ctx = c.getContext("2d");
  ctx.clearRect(0, 0, c.width, c.height);
  const maxV = Math.max(...values, 1);
  const padL = 42, padB = 30, padT = 16, padR = 12;
  const plotW = c.width - padL - padR;
  const plotH = c.height - padT - padB;
  const barW = Math.max(8, plotW / Math.max(labels.length, 1) - 6);

  ctx.strokeStyle = "#cbd5e1";
  ctx.beginPath();
  ctx.moveTo(padL, padT);
  ctx.lineTo(padL, padT + plotH);
  ctx.lineTo(padL + plotW, padT + plotH);
  ctx.stroke();

  values.forEach((v, i) => {
    const h = (v / maxV) * (plotH - 10);
    const x = padL + i * (plotW / labels.length) + 3;
    const y = padT + plotH - h;
    ctx.fillStyle = color;
    ctx.fillRect(x, y, barW, h);
    ctx.fillStyle = "#475569";
    ctx.font = "10px sans-serif";
    ctx.fillText(labels[i], x, padT + plotH + 14);
  });
}

function drawLineChart(canvasId, sizes, bfsMs, dfsMs) {
  const c = document.getElementById(canvasId);
  const ctx = c.getContext("2d");
  ctx.clearRect(0, 0, c.width, c.height);
  const maxY = Math.max(...bfsMs, ...dfsMs, 1);
  const padL = 46, padB = 30, padT = 16, padR = 12;
  const plotW = c.width - padL - padR;
  const plotH = c.height - padT - padB;

  ctx.strokeStyle = "#cbd5e1";
  ctx.beginPath();
  ctx.moveTo(padL, padT);
  ctx.lineTo(padL, padT + plotH);
  ctx.lineTo(padL + plotW, padT + plotH);
  ctx.stroke();

  function plotSeries(arr, color) {
    ctx.strokeStyle = color;
    ctx.lineWidth = 2;
    ctx.beginPath();
    arr.forEach((val, idx) => {
      const x = padL + (idx / Math.max(arr.length - 1, 1)) * plotW;
      const y = padT + plotH - (val / maxY) * (plotH - 12);
      if (idx === 0) ctx.moveTo(x, y);
      else ctx.lineTo(x, y);
    });
    ctx.stroke();
  }

  plotSeries(bfsMs, "#ea580c");
  plotSeries(dfsMs, "#16a34a");
  ctx.fillStyle = "#ea580c";
  ctx.font = "11px sans-serif";
  ctx.fillText("BFS (Hàng đợi)", padL + 8, padT + 12);
  ctx.fillStyle = "#16a34a";
  ctx.fillText("Đệ quy (DFS)", padL + 110, padT + 12);
}

async function runBenchmarkUI() {
  document.getElementById("bench-table").textContent = "Đang chạy thực nghiệm từ 1,000 đến 100,000 người...";
  const data = await apiPost("/api/benchmark", { max_n: 100000 });
  drawBarChart(
    "chart-gens",
    data.gen_counts_10k.map(g => "Đ" + g.generation),
    data.gen_counts_10k.map(g => g.count),
    "#2563eb"
  );
  drawLineChart("chart-time", data.sizes, data.bfs_ms, data.dfs_ms);

  const lines = ["N (người) | BFS Hàng đợi (ms) | Đệ quy (ms)", "--------------------------------------------"];
  data.sizes.forEach((n, i) => {
    lines.push(`${String(n).padStart(9, " ")} | ${String(data.bfs_ms[i]).padStart(17, " ")} | ${String(data.dfs_ms[i]).padStart(13, " ")}`);
  });
  document.getElementById("bench-table").textContent = lines.join("\n");
}

refreshAll();
</script>
</body>
</html>
"""


class AppState:
    def __init__(self):
        self.tree = build_sample_tree()


STATE = AppState()


class FamilyWebHandler(BaseHTTPRequestHandler):
    def _send_json(self, payload, status=200):
        raw = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def _read_json(self):
        length = int(self.headers.get("Content-Length", "0"))
        if length <= 0:
            return {}
        raw = self.rfile.read(length).decode("utf-8")
        return json.loads(raw)

    def do_GET(self):
        parsed = urlparse(self.path)
        if parsed.path == "/":
            raw = HTML_PAGE.encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(raw)))
            self.end_headers()
            self.wfile.write(raw)
        elif parsed.path == "/api/state":
            t = STATE.tree
            self._send_json({
                "total_nodes": t.total_nodes,
                "depth": t.depth(t.root),
                "ascii_tree": t.render_tree_text() if t.total_nodes <= 400 else "(Cây > 400 người; hãy xem tab Duyệt theo đời hoặc Thực nghiệm.)",
                "graph": serialize_tree_graph(t),
            })
        elif parsed.path == "/api/generations":
            gens = STATE.tree.traverse_by_generations()
            out = []
            for idx, group in enumerate(gens):
                out.append({
                    "generation": idx + 1,
                    "count": len(group),
                    "sample": [p.to_dict() for p in group[:30]],
                })
            self._send_json({"generations": out})
        else:
            self._send_json({"error": "Not found"}, status=404)

    def do_POST(self):
        parsed = urlparse(self.path)
        data = self._read_json()

        if parsed.path == "/api/find":
            pid = data.get("pid")
            p = STATE.tree.find_person(pid)
            if not p:
                return self._send_json({"found": False, "message": f"Không tìm thấy thành viên có mã {pid} trên BST."})
            return self._send_json({
                "found": True,
                "person": p.to_dict(),
                "level": STATE.tree.get_node_level(p),
                "descendants": STATE.tree.count_descendants(p),
                "ancestors": [a.to_dict() for a in STATE.tree.get_ancestors(p.pid)],
                "siblings": [s.to_dict() for s in STATE.tree.get_siblings(p.pid)],
            })

        if parsed.path == "/api/relation":
            res = STATE.tree.get_relationship(data.get("id1"), data.get("id2"))
            return self._send_json(res)

        if parsed.path == "/api/add":
            try:
                pid = int(data.get("pid"))
                year = int(data.get("birth_year"))
                name = str(data.get("name", "")).strip()
                p_raw = data.get("parent_id")
                parent_id = int(p_raw) if p_raw not in (None, "", "None") else None
                if not name:
                    return self._send_json({"ok": False, "message": "Họ tên không được để trống."})
                ok, msg = STATE.tree.add_person(pid, name, year, parent_id=parent_id)
                return self._send_json({"ok": ok, "message": msg})
            except (TypeError, ValueError):
                return self._send_json({"ok": False, "message": "Mã thành viên, năm sinh và mã cha/mẹ phải là số nguyên."})

        if parsed.path == "/api/check_cycle":
            try:
                c_id = int(data.get("child_id"))
                p_id = int(data.get("new_parent_id"))
                has_cycle, msg = STATE.tree.check_cycle_before_link(c_id, p_id)
                return self._send_json({"cycle": has_cycle, "message": msg})
            except (TypeError, ValueError):
                return self._send_json({"cycle": False, "message": "Vui lòng nhập mã số nguyên hợp lệ."})

        if parsed.path == "/api/search_year":
            try:
                gen_num = int(data.get("gen"))
                year = int(data.get("year"))
                matches, _ = STATE.tree.search_in_generation_by_year(gen_num, year)
                return self._send_json({"matches": [m.to_dict() for m in matches]})
            except (TypeError, ValueError):
                return self._send_json({"matches": []})

        if parsed.path == "/api/generate":
            try:
                n = int(data.get("n", 11))
                if n <= 11:
                    STATE.tree = build_sample_tree()
                    return self._send_json({"message": "Đã nạp cây gia phả mẫu (11 thành viên)."})
                n = max(1000, min(100000, n))
                STATE.tree = FamilyDataGenerator(seed=202609).generate(n)
                return self._send_json({"message": f"Đã sinh cây gia phả hư cấu gồm {n:,} thành viên bằng Python."})
            except (TypeError, ValueError):
                return self._send_json({"message": "Số lượng thành viên không hợp lệ."})

        if parsed.path == "/api/benchmark":
            max_n = int(data.get("max_n", 100000))
            max_n = max(1000, min(100000, max_n))
            bench = run_benchmark(max_n=max_n, repeats=2)
            return self._send_json(bench)

        self._send_json({"error": "Unknown endpoint"}, status=404)

    def log_message(self, format, *args):
        return


def run_server(host="127.0.0.1", port=8000):
    server = ThreadingHTTPServer((host, port), FamilyWebHandler)
    print(f"GiaPha-OS Python Web đang chạy tại: http://{host}:{port}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nĐã dừng máy chủ.")
    finally:
        server.server_close()


if __name__ == "__main__":
    run_server()
