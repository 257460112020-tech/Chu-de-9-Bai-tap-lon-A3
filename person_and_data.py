import random


class Person:
    def __init__(self, person_id, name, birth_year, parent_id=None, generation=1,spouse_id=None, is_in_law=False):
        self.id = person_id  self.pid = person_id*
        self.name = name
        self.birth_year = birth_year
        self.parent_id = parent_id
        self.generation = generation
        self.spouse_id = spouse_id
        self.is_in_law = is_in_law
        self.children = []


class FamilyDataGenerator:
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
        root = Person(1, self._make_name(rng, "Nguyen", "M"), root_birth_year, parent_id=None, generation=1)
        people = [root]
        candidates = [root]
        pos = 0
        next_id = 2

        while next_id <= n:
            while pos < len(candidates) and len(candidates[pos].children) >= max_children:
                pos += 1

            if pos < len(candidates):
                end = min(len(candidates), pos + max(1, (len(candidates) - pos) // 2 + 1))
                pool = candidates[pos:end]
                parent = rng.choice(pool) if pool else candidates[pos]
            else:
                parent = people[rng.randrange(len(people))]

            gender = rng.choice(["M", "F"])
            child_birth = min(2025, parent.birth_year + rng.randint(18, 35))
            child = Person(
                next_id,
                self._make_name(rng, "Nguyen", gender),
                child_birth,
                parent_id=parent.pid,
                generation=parent.generation + 1,
            )
            parent.children.append(child)
            people.append(child)
            candidates.append(child)
            next_id += 1

            if with_in_laws and next_id <= n and rng.random() < 0.25:
                spouse_gender = "F" if gender == "M" else "M"
                if rng.random() < 0.2:
                    spouse_surname = "Nguyen"
                else:
                    spouse_surname = rng.choice(self.surnames[1:])
                spouse_birth = max(1920, min(2025, child_birth + rng.randint(-3, 4)))
                spouse = Person(
                    next_id,
                    self._make_name(rng, spouse_surname, spouse_gender),
                    spouse_birth,
                    parent_id=None,
                    generation=child.generation,
                )
                spouse.spouse_id = child.pid
                spouse.is_in_law = True
                child.spouse_id = spouse.pid
                people.append(spouse)
                next_id += 1

       tree = FamilyTree()
       tree.build_from_list(people)
       return tree, people


class BSTNode:
    def __init__(self, key, person):
        self.key = key
        self.person = person
        self.left = None
        self.right = None


class PersonBST:
    def __init__(self):
        self.root = None

    def insert(self, person):
        new_node = BSTNode(person.pid, person)
        if self.root is None:
            self.root = new_node
            return

        cur = self.root
        while cur is not None:
            if person.pid == cur.key:
                cur.person = person
                return
            if person.pid < cur.key:
                if cur.left is None:
                    cur.left = new_node
                    return
                cur = cur.left
            else:
                if cur.right is None:
                    cur.right = new_node
                    return
                cur = cur.right

    def search(self, person_id):
        cur = self.root
        while cur is not None:
            if person_id == cur.key:
                return cur.person
            if person_id < cur.key:
                cur = cur.left
            else:
                cur = cur.right
        return None


class FamilyTree:
    def __init__(self, root=None):
        self.root = root
        self.bst = PersonBST()
        self.people_map = {}
        if root is not None:
            self.people_map[root.pid] = root
            self.bst.insert(root)

    def build_from_list(self, people):
        for p in people:
            self.people_map[p.pid] = p
            self.bst.insert(p)
            if p.parent_id is None and not p.is_in_law and self.root is None:
                self.root = p

    def find_by_id(self, person_id):
        return self.bst.search(person_id)
    def find_person(self, pid):
        return self.find_by_id(pid)

    def is_ancestor(self, ancestor_id, person_id):
        if ancestor_id is None or person_id is None:
            return False
        if ancestor_id == person_id:
            return True

        visited = set()
        cur_id = person_id
        while cur_id is not None:
            if cur_id in visited:
                return True
            visited.add(cur_id)
            if cur_id == ancestor_id:
                return True
            person = self.people_map.get(cur_id)
            if person is None:
                break
            cur_id = person.parent_id
        return False

    def add_person(self, pid, name, birth_year, parent_id=None, generation=None, spouse_id=None, is_in_law=False):
    if pid in self.people_map:
        return False, "Ma nguoi da ton tai"
    person = Person(
        pid,
        name,
        birth_year,
        parent_id=parent_id,
        generation=generation if generation is not None else 1,
        spouse_id=spouse_id,
        is_in_law=is_in_law,
    )
    if parent_id is not None:
        if parent_id not in self.people_map:
            return False, "Khong tim thay cha/me"
        if self.is_ancestor(pid, parent_id):
            return False, "Chan thao tac: tao vong lap quan he"
        parent = self.people_map[parent_id]
        person.generation = parent.generation + 1
        if person not in parent.children:
            parent.children.append(person)
    elif self.root is None and not is_in_law:
        self.root = person

    self.people_map[pid] = person
    self.bst.insert(person)
    return True, "Them nguoi thanh cong"

    def add_child(self, parent_id, child_node):
        if parent_id not in self.people_map:
            return False, "Khong tim thay cha/me"
        parent_node = self.people_map[parent_id]
        if child_node.pid == parent_id or self.is_ancestor(child_node.pid, parent_id):
            return False, "Chan thao tac: khong the tao vong lap quan he"
        return self.add_person(
            child_node.pid,
            child_node.name,
            child_node.birth_year,
            parent_id=parent_id,
            spouse_id=child_node.spouse_id,
            is_in_law=child_node.is_in_law,
        )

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

    def print_tree(self, node=None, prefix="", is_last=True, max_depth=3):
        if self.root is None:
            print("Cay rong")
            return
        if node is None:
            node = self.root
        if node.generation > max_depth:
            return

        nhanh = "└── " if is_last else "├── "
        nhan_dau_re = " [Dau/Re]" if node.is_in_law else ""
        print(f"{prefix}{nhanh}[Doi {node.generation}] {node.name} (ID={node.id}, NS={node.birth_year}){nhan_dau_re}")

        new_prefix = prefix + ("    " if is_last else "│   ")
        tong = len(node.children)
        for i in range(tong):
            self.print_tree(node.children[i], new_prefix, i == tong - 1, max_depth)


if __name__ == "__main__":
    gen = FamilyDataGenerator(seed=202609)
    for quy_mo in [10**3, 10**4, 10**5]:
       tree, ds = gen.generate(quy_mo)
        p_mid = tree.find_person(quy_mo // 2)
        print(f"Quy mo {quy_mo:6d} | So nguoi: {len(ds):6d} | ID {quy_mo//2}: {p_mid.name}")

    tree_1k, ds_1k = gen.generate(1000)
    print("\nIn 3 doi dau cay 1000 nguoi:")
    tree_1k.print_tree(max_depth=3)

    if tree_1k.root and tree_1k.root.children:
        con_dau = tree_1k.children[0]
        print("Chan vong lap (gan goc lam con con_dau):", tree_1k.add_child(con_dau.pid, tree_1k.root))
