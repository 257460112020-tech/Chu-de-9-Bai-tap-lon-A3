

"""Cài đặt hàng đợi"""
class CustomQueue:
    class QNode:
        """Tạo nút """
        def __init__(self,data):
            self.data = data
            self.next = None
    """Tạo queue chưa có người nào trước"""
    def __init__(self,data=None):
        self.head = self.tail = None
        self.size = 0

    """Kiểm tra xem hàng đợi có rỗng không"""
    def is_empty(self):
        if self.size == 0:
            return True
        else:
            return False

    """Kích thước của queue"""
    def get_size(self):
        return self.size

    """First in - First out"""
    #enqueue: thêm người mới vào cuối hàng đợi
    def enqueue(self, item): #đưa dữ liệu từ ngoài vào trong nên không cần return data
        new_node = self.QNode(item)
        if self.tail is None:
            self.head = self.tail = new_node
        else:
            self.tail.next = new_node #nối A->B
            self.tail = new_node #tail từ A chuyển sang B
        self.size +=1

    #dequeue: rút người đứng đầu hàng (head) ra ngoài
    def dequeue(self): #không có tham số item vì hàm dùng để rút người đứng đầu hàng, không truyền dữ liệu vào
        if self.is_empty():
            return
        else:
            data = self.head.data
            self.head = self.head.next

        #Trường hợp rút người cuối khiến hàng đợi = 0
        if self.head is None:
            self.tail = None
        self.size -=1
        return data 

"""Thuật toán duyệt theo từng đời (BFS theo mức)"""
def traverse_by_generations(self):
    if self.root is None:
        return []
    generations = []
    queue = CustomQueue()
    queue.enqueue((self.root, 0)) # đưa cụ tổ kèm chỉ số đời 0 vào queue

    while not queue.is_empty(): #lặp chừng nào queue còn người
        person, gen_idx = queue.dequeue() #lấy người đầu hàng cùng chỉ số đời ra
        if len(generations) <= gen_idx: #nếu độ dài của danh sách các đời <= số đời
            generations.append([]) #tạo thêm list con của đời tương ứng
        generations[gen_idx].append(person) #thêm người đó vào list đời tương ứng
        
        child = person.first_child # Trỏ tới người con cả của person
        while child is not None: #duyệt ngang tất cả các anh chị em ruột
            queue.enqueue((child, gen_idx +1)) #đưa từng con kèm số đời +1 vào queue
            child = child.next_sibling #chuyển sang người em kế tiếp cho đến khi người cuối -> None = None is not True => thoát vòng lặp
    return generations

"""Đếm số hậu duệ bằng đệ quy <=>count_descentdants"""
def count_descendants(self,person):
    #điều kiện dừng:
    if person is None:
        return 0

    #đệ quy
    total = 0 #bộ đếm, là kết quả khi person không có con
    child = person.first_child
    while child is not None:
        total += 1 + self.count_descendants(child)
        child = child.next_sibling
    return total

"""Tính độ sâu bằng đệ quy <=> get_tree_depth""" #class FamilyTree
def depth(self, person):
    #điều kiện dừng:
    if person is None:
        return 0

    #đệ quy
    d_max = 0 #bộ đếm
    child= person.first_child
    while child is not None:
        child_depth = self.depth(child)
        if child_depth > d_max:
            d_max = child_depth
        child = child.next_sibling
    return 1 + d_max

"""Tìm tổ tiên chung gần nhất (LCA) bằng đệ quy <=> find_LCA_recursive""" #class FamilyTree
def find_LCA(self, person, u,v): #u và v là 2 đối tượng cần tìm tổ tiên chung gần nhất
    #điều kiện dừng:
    if person is None or person == u or person == v:
        return person

    #đệ quy:
    found_count = 0 #bộ đếm
    temp_LCA = None 
    child = person.first_child

    while child is not None:
        result =self.find_LCA(child,u,v)

        if result is not None:
            found_count += 1
            temp_LCA = result
        child = child.next_sibling

    if found_count >=2:
            return person
    return temp_LCA

"""Duyệt và in cấu trúc bằng đệ quy""" #class FamilyTree
#Trình bày theo dạng phân cấp để thể hiện rõ ràng hơn cây gia phả
def print_tree(self):
    if self.root is None:
        print("Cây gia phả trống!")
        return
        
    self.print_tree_dequy(self.root,0) #in ra cụ tổ,kích hoạt luôn hàm dưới
    
def print_tree_dequy(self, person, gen):
    #điều kiện dừng:
    if person is None:
        return

    #thụt lề và tạo nhánh cây
    thut_le = "   " * gen
    if gen > 0:
        nhanh_cay = "|--"
    else:
        nhanh_cay = ""

    print(f"{thut_le}{nhanh_cay} [Đời {gen+1}] {person.name} ({person.birth_year}) - Mã: {person.pid}")

    #đệ quy:
    child = person.first_child
    while child is not None:
        self.print_tree_dequy(child,gen+1)
        child = child.next_sibling

"""Thuật toán sắp xếp danh sách cùng đời theo năm sinh tăng dần"""
def before(self,u,v):
    if u.birth_year < v.birth_year:
        return True
    elif u.birth_year > v.birth_year:
        return False
    else:
        if u.pid < v.pid:
            return True
        else:
            return False

def sort_gen_by_birthyear(self,gen_list):
    if len(gen_list) <=1:
        return list(gen_list)

    #Cắt đôi danh sách tại vị trí giữa (merge sort)
    mid = len(gen_list) //2
    left_half = self.sort_gen_by_birthyear(gen_list[:mid])
    right_half = self.sort_gen_by_birthyear(gen_list[mid:])

    #Ghép 2 nửa đã xếp xong thành 1 danh sách hoàn chỉnh
    return self.merge(left_half,right_half)

def merge(self,left_half,right_half):
    merged_list = []
    i = 0 #con trỏ chạy trên danh sách left
    j = 0 #con trỏ chạy trên danh sách right

    while i < len(left_half) and j < len(right_half):
        if self.before(left_half[i], right_half[j]):
            merged_list.append(left_half[i])
            i+=1
        else:
            merged_list.append(right_half[j])
            j+=1
    while i < len(left_half):
        merged_list.append(left_half[i])
        i+=1

    while j < len(right_half):
        merged_list.append(right_half[j])
        j+=1

    return merged_list

def search_in_gen(self, gen_num, target_year):
    #hàm cầu nối tự động gọi cả 3 bước gồm: lấy đời, sắp xếp, tìm nhị phân
    generations = self.traverse_by_generations()
    if gen_num <1 or gen_num > len(generations): #số đời phải 1<= gen_num <= độ dài thế hệ
        return []

    sorted_gen = self.sort_gen_by_birthyear(generations[gen_num-1])
    return self.binary_search_birthyear(sorted_gen,target_year)

"""Tìm kiếm nhị phân"""
def binary_search_birthyear(self, sorted_gen, target_year): #sorted_gen: danh sách thành viên cùng 1 đời
    left = 0
    right = len(sorted_gen) -1
    found_idx = -1 #cờ đánh dấu, mặc định là -1 (biến phụ kiểm tra trạng thái

    #bắt đầu kiếm nhị phân
    while left <= right:
        mid = (left + right) // 2
        if sorted_gen[mid].birth_year == target_year:
            found_idx = mid #ghi nhớ vị trí vừa tìm được
            break
        elif sorted_gen[mid].birth_year < target_year:
            left=mid+1
        else:
            right=mid-1
    if found_idx ==-1: #cờ chạy hết while loop vẫn =-1 => không tìm thấy ai trong danh sách sorted_gen
        return []

    results = []
    i = found_idx
    while i >= 0 and sorted_gen[i].birth_year == target_year:
        results.insert(0, sorted_gen[i])
        i-=1

    j = found_idx + 1
    while j < len(sorted_gen) and sorted_gen[j].birth_year == target_year:
        results.append(sorted_gen[j])
        j+=1

    return results