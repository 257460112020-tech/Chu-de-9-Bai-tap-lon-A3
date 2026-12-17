import random
import time
import sys
import threading
import tkinter as tk
from tkinter import ttk, messagebox

sys.setrecursionlimit(500000)


class NutNguoi:
    def __init__(self, ma_nguoi, ho_ten, nam_sinh, ma_cha_me=None, doi=1, ma_vo_chong=None, la_dau_re=False):
        self.pid = ma_nguoi
        self.name = ho_ten
        self.birth_year = nam_sinh
        self.parent_id = ma_cha_me
        self.generation = doi
        self.spouse_id = ma_vo_chong
        self.is_in_law = la_dau_re
        self.parent = None
        self.first_child = None
        self.next_sibling = None
        self.bst_left = None
        self.bst_right = None


class HangDoiTuyChinh:
    """Cài đặt hàng đợi (từ test.py)"""

    class NutHangDoi:
        def __init__(self, du_lieu):
            self.data = du_lieu
            self.next = None

    def __init__(self, du_lieu=None):
        self.head = self.tail = None
        self.size = 0

    def kiem_tra_rong(self):
        return self.size == 0

    def lay_kich_thuoc(self):
        return self.size

    def day_vao(self, phan_tu):
        nut_moi = self.NutHangDoi(phan_tu)
        if self.tail is None:
            self.head = self.tail = nut_moi
        else:
            self.tail.next = nut_moi
            self.tail = nut_moi
        self.size += 1

    def lay_ra(self):
        if self.kiem_tra_rong():
            return None
        du_lieu = self.head.data
        self.head = self.head.next
        if self.head is None:
            self.tail = None
        self.size -= 1
        return du_lieu


class CayNhiPhanNguoi:
    def __init__(self):
        self.root = None

    def chen(self, nut):
        if self.root is None:
            self.root = nut
            return True
        hien_tai = self.root
        while True:
            if nut.pid == hien_tai.pid:
                return False
            elif nut.pid < hien_tai.pid:
                if hien_tai.bst_left is None:
                    hien_tai.bst_left = nut
                    return True
                hien_tai = hien_tai.bst_left
            else:
                if hien_tai.bst_right is None:
                    hien_tai.bst_right = nut
                    return True
                hien_tai = hien_tai.bst_right

    def tim_kiem(self, ma_nguoi):
        hien_tai = self.root
        while hien_tai is not None:
            if ma_nguoi == hien_tai.pid:
                return hien_tai
            elif ma_nguoi < hien_tai.pid:
                hien_tai = hien_tai.bst_left
            else:
                hien_tai = hien_tai.bst_right
        return None


class CayGiaPha:
    def __init__(self, nut_goc=None):
        self.root = None
        self.bst = CayNhiPhanNguoi()
        self.people_map = {}
        self.total_nodes = 0
        if nut_goc is not None:
            self.them_nguoi(
                nut_goc.pid,
                nut_goc.name,
                nut_goc.birth_year,
                nut_goc.parent_id,
                doi=nut_goc.generation,
                ma_vo_chong=nut_goc.spouse_id,
                la_dau_re=nut_goc.is_in_law,
            )

    def tim_nguoi(self, ma_nguoi):
        if ma_nguoi in self.people_map:
            return self.people_map[ma_nguoi]
        return self.bst.tim_kiem(ma_nguoi)

    def tim_theo_ma(self, ma_nguoi):
        return self.tim_nguoi(ma_nguoi)

    def la_to_tien(self, nut_to_tien, nut_dich):
        if nut_to_tien is None or nut_dich is None:
            return False
        if nut_to_tien == nut_dich:
            return True
        da_tham = set()
        hien_tai = nut_dich
        while hien_tai is not None:
            if id(hien_tai) in da_tham:
                return True
            da_tham.add(id(hien_tai))
            if hien_tai == nut_to_tien:
                return True
            hien_tai = hien_tai.parent
        return False

    def them_nguoi(self, ma_nguoi, ho_ten, nam_sinh, ma_cha_me=None, doi=None, ma_vo_chong=None, la_dau_re=False):
        if self.tim_nguoi(ma_nguoi) is not None:
            return False, "Ma nguoi da ton tai"
        nut_moi = NutNguoi(
            ma_nguoi,
            ho_ten,
            nam_sinh,
            ma_cha_me=ma_cha_me,
            doi=doi if doi is not None else 1,
            ma_vo_chong=ma_vo_chong,
            la_dau_re=la_dau_re,
        )
        if ma_cha_me is None:
            if self.root is not None and not la_dau_re:
                return False, "Lỗi: Cây đã có Thủy tổ, vui lòng nhập mã Cha/Mẹ!"
            if self.root is None and not la_dau_re:
                self.root = nut_moi
                nut_moi.generation = doi if doi is not None else 1
            self.bst.chen(nut_moi)
            self.people_map[ma_nguoi] = nut_moi
            self.total_nodes += 1
            return True, "Them nguoi thanh cong"

        nut_cha = self.tim_nguoi(ma_cha_me)
        if nut_cha is None:
            return False, "Khong tim thay cha/me"
        if ma_nguoi == ma_cha_me or self.la_to_tien(nut_moi, nut_cha):
            return False, "Chan thao tac: tao vong lap quan he"

        nut_moi.parent = nut_cha
        nut_moi.generation = nut_cha.generation + 1
        self.bst.chen(nut_moi)
        self.people_map[ma_nguoi] = nut_moi
        self._chen_con_co_thu_tu(nut_cha, nut_moi)
        self.total_nodes += 1
        return True, "Them nguoi thanh cong"

    def them_con(self, ma_cha_me, nut_con):
        if ma_cha_me not in self.people_map:
            return False, "Khong tim thay cha/me"
        if nut_con.pid == ma_cha_me or self.la_to_tien(nut_con, self.people_map[ma_cha_me]):
            return False, "Chan thao tac: khong the tao vong lap quan he"
        return self.them_nguoi(
            nut_con.pid,
            nut_con.name,
            nut_con.birth_year,
            ma_cha_me=ma_cha_me,
            ma_vo_chong=nut_con.spouse_id,
            la_dau_re=nut_con.is_in_law,
        )

    def _chen_con_co_thu_tu(self, cha, con_moi):
        khoa_moi = (con_moi.birth_year, con_moi.pid)
        if cha.first_child is None:
            cha.first_child = con_moi
            return
        con_dau = cha.first_child
        if khoa_moi < (con_dau.birth_year, con_dau.pid):
            con_moi.next_sibling = con_dau
            cha.first_child = con_moi
            return
        hien_tai = con_dau
        while hien_tai.next_sibling is not None and (hien_tai.next_sibling.birth_year, hien_tai.next_sibling.pid) < khoa_moi:
            hien_tai = hien_tai.next_sibling
        con_moi.next_sibling = hien_tai.next_sibling
        hien_tai.next_sibling = con_moi

    def gan_con_chan_vong_lap(self, ma_con, ma_cha_moi):
        con = self.tim_nguoi(ma_con)
        cha_moi = self.tim_nguoi(ma_cha_moi)
        if not con or not cha_moi:
            return False, "Không tìm thấy người dùng."
        if con == cha_moi or self.la_to_tien(con, cha_moi):
            return False, f"CHẶN VÒNG LẶP: {con.name} đang là tổ tiên của {cha_moi.name}!"
        return True, "Hợp lệ."

    # --- Các hàm từ test.py ---
    def duyet_theo_tung_doi(self):
        """Thuật toán duyệt theo từng đời (BFS theo mức)"""
        if self.root is None:
            return []
        cac_doi = []
        hang_doi = HangDoiTuyChinh()
        hang_doi.day_vao((self.root, 0))

        while not hang_doi.kiem_tra_rong():
            nguoi, chi_so_doi = hang_doi.lay_ra()
            if len(cac_doi) <= chi_so_doi:
                cac_doi.append([])
            cac_doi[chi_so_doi].append(nguoi)

            con = nguoi.first_child
            while con is not None:
                hang_doi.day_vao((con, chi_so_doi + 1))
                con = con.next_sibling
        return cac_doi

    def dem_hau_due(self, nguoi):
        """Đếm số hậu duệ bằng đệ quy"""
        if nguoi is None:
            return 0
        tong = 0
        con = nguoi.first_child
        while con is not None:
            tong += 1 + self.dem_hau_due(con)
            con = con.next_sibling
        return tong

    def do_sau(self, nguoi):
        """Tính độ sâu bằng đệ quy"""
        if nguoi is None:
            return 0
        do_sau_lon_nhat = 0
        con = nguoi.first_child
        while con is not None:
            do_sau_con = self.do_sau(con)
            if do_sau_con > do_sau_lon_nhat:
                do_sau_lon_nhat = do_sau_con
            con = con.next_sibling
        return 1 + do_sau_lon_nhat

    def lay_do_sau_cay(self, nut):
        return self.do_sau(nut)

    def _lay_cap_doi(self, nut):
        if nut.parent is None:
            return 1
        return 1 + self._lay_cap_doi(nut.parent)

    def tim_to_tien_chung(self, nguoi, u, v):
        """Tìm tổ tiên chung gần nhất (LCA) bằng đệ quy"""
        if nguoi is None or nguoi == u or nguoi == v:
            return nguoi

        so_nhanh_khop = 0
        to_tien_tam = None
        con = nguoi.first_child

        while con is not None:
            ket_qua = self.tim_to_tien_chung(con, u, v)
            if ket_qua is not None:
                so_nhanh_khop += 1
                to_tien_tam = ket_qua
            con = con.next_sibling

        if so_nhanh_khop >= 2:
            return nguoi
        return to_tien_tam

    def in_cay_de_quy(self, nguoi, doi, tien_to="", la_cuoi=True, cac_dong=None, dung_ky_tu_nhanh=True):
        if nguoi is None:
            return
        if cac_dong is not None:
            if dung_ky_tu_nhanh:
                dau_noi = "└── " if la_cuoi else "├── "
                if nguoi == self.root:
                    cac_dong.append(f"[Đời 1] {nguoi.name} ({nguoi.birth_year}) - Mã: {nguoi.pid}")
                else:
                    cac_dong.append(f"{tien_to}{dau_noi}{nguoi.name} ({nguoi.birth_year}) - Mã: {nguoi.pid}")
                tien_to_moi = tien_to + ("    " if la_cuoi else "│   ")
            else:
                thut_le = "   " * doi
                nhanh_cay = "|--" if doi > 0 else ""
                cac_dong.append(f"{thut_le}{nhanh_cay} [Đời {doi + 1}] {nguoi.name} ({nguoi.birth_year}) - Mã: {nguoi.pid}")
                tien_to_moi = ""
        else:
            thut_le = "   " * doi
            nhanh_cay = "|--" if doi > 0 else ""
            print(f"{thut_le}{nhanh_cay} [Đời {doi + 1}] {nguoi.name} ({nguoi.birth_year}) - Mã: {nguoi.pid}")

        con = nguoi.first_child
        while con is not None:
            anh_em_ke = con.next_sibling
            self.in_cay_de_quy(con, doi + 1, tien_to_moi, anh_em_ke is None, cac_dong, dung_ky_tu_nhanh)
            con = anh_em_ke

    def xuat_cay_van_ban(self, nut=None, tien_to="", la_cuoi=True, cac_dong=None):
        if self.root is None:
            return "Cây gia phả trống."
        if cac_dong is None:
            cac_dong = []
        self.in_cay_de_quy(nut or self.root, 0, tien_to, la_cuoi, cac_dong, dung_ky_tu_nhanh=True)
        return "\n".join(cac_dong)

    def xep_truoc(self, u, v):
        if u.birth_year < v.birth_year:
            return True
        elif u.birth_year > v.birth_year:
            return False
        else:
            return u.pid < v.pid

    def tron(self, nua_trai, nua_phai):
        danh_sach_tron = []
        i = 0
        j = 0
        while i < len(nua_trai) and j < len(nua_phai):
            if self.xep_truoc(nua_trai[i], nua_phai[j]):
                danh_sach_tron.append(nua_trai[i])
                i += 1
            else:
                danh_sach_tron.append(nua_phai[j])
                j += 1
        while i < len(nua_trai):
            danh_sach_tron.append(nua_trai[i])
            i += 1
        while j < len(nua_phai):
            danh_sach_tron.append(nua_phai[j])
            j += 1
        return danh_sach_tron

    def sap_xep_doi_theo_nam_sinh(self, danh_sach_doi):
        if len(danh_sach_doi) <= 1:
            return list(danh_sach_doi)
        giua = len(danh_sach_doi) // 2
        nua_trai = self.sap_xep_doi_theo_nam_sinh(danh_sach_doi[:giua])
        nua_phai = self.sap_xep_doi_theo_nam_sinh(danh_sach_doi[giua:])
        return self.tron(nua_trai, nua_phai)

    def tim_nhi_phan_nam_sinh(self, doi_da_sap_xep, nam_muc_tieu):
        trai = 0
        phai = len(doi_da_sap_xep) - 1
        vi_tri_tim_thay = -1
        while trai <= phai:
            giua = (trai + phai) // 2
            if doi_da_sap_xep[giua].birth_year == nam_muc_tieu:
                vi_tri_tim_thay = giua
                break
            elif doi_da_sap_xep[giua].birth_year < nam_muc_tieu:
                trai = giua + 1
            else:
                phai = giua - 1
        if vi_tri_tim_thay == -1:
            return []

        ket_qua = []
        i = vi_tri_tim_thay
        while i >= 0 and doi_da_sap_xep[i].birth_year == nam_muc_tieu:
            ket_qua.insert(0, doi_da_sap_xep[i])
            i -= 1

        j = vi_tri_tim_thay + 1
        while j < len(doi_da_sap_xep) and doi_da_sap_xep[j].birth_year == nam_muc_tieu:
            ket_qua.append(doi_da_sap_xep[j])
            j += 1
        return ket_qua

    def tim_trong_doi(self, so_doi, nam_muc_tieu):
        cac_doi = self.duyet_theo_tung_doi()
        if so_doi < 1 or so_doi > len(cac_doi):
            return []
        doi_da_sap_xep = self.sap_xep_doi_theo_nam_sinh(cac_doi[so_doi - 1])
        return self.tim_nhi_phan_nam_sinh(doi_da_sap_xep, nam_muc_tieu)

    def danh_sach_to_tien(self, ma_nguoi):
        ket_qua = []
        da_tham = set()
        hien_tai = self.people_map.get(ma_nguoi)
        while hien_tai is not None and hien_tai.parent_id is not None:
            if hien_tai.parent_id in da_tham:
                break
            da_tham.add(hien_tai.parent_id)
            ket_qua.append(hien_tai.parent_id)
            hien_tai = self.people_map.get(hien_tai.parent_id)
        return ket_qua

    def lay_to_tien(self, ma_nguoi):
        return [self.people_map[ma_tt] for ma_tt in self.danh_sach_to_tien(ma_nguoi) if ma_tt in self.people_map]

    def lay_anh_chi_em(self, ma_nguoi):
        nut = self.tim_nguoi(ma_nguoi)
        if not nut or not nut.parent:
            return []
        ket_qua = []
        hien_tai = nut.parent.first_child
        while hien_tai:
            if hien_tai.pid != ma_nguoi:
                ket_qua.append(hien_tai)
            hien_tai = hien_tai.next_sibling
        return ket_qua

    def quan_he_giua_hai_nguoi(self, ma_a, ma_b):
        a = self.tim_theo_ma(ma_a)
        b = self.tim_theo_ma(ma_b)
        if a is None or b is None:
            return "Khong du du lieu hai nguoi"
        if ma_a == ma_b:
            return "Cung mot nguoi"
        if a.spouse_id == ma_b or b.spouse_id == ma_a:
            return f"{a.name} va {b.name} la vo/chong"

        to_tien_a = self.danh_sach_to_tien(ma_a)
        to_tien_b = self.danh_sach_to_tien(ma_b)

        if ma_b in to_tien_a:
            bac = to_tien_a.index(ma_b) + 1
            return f"{b.name} la to tien tren {bac} bac cua {a.name}"
        if ma_a in to_tien_b:
            bac = to_tien_b.index(ma_a) + 1
            return f"{a.name} la to tien tren {bac} bac cua {b.name}"
        if a.parent_id is not None and a.parent_id == b.parent_id:
            return f"{a.name} va {b.name} la anh/chi/em"

        tap_b = set(to_tien_b)
        for tt in to_tien_a:
            if tt in tap_b:
                chung = self.people_map.get(tt)
                ten_chung = chung.name if chung else str(tt)
                if a.generation == b.generation:
                    return f"{a.name} va {b.name} cung doi, to tien chung gan nhat: {ten_chung}"
                return f"{a.name} va {b.name} khac doi, to tien chung gan nhat: {ten_chung}"

        return f"{a.name} va {b.name} khong co quan he truc tiep tren cay"

    def lay_quan_he(self, ma_1, ma_2):
        u = self.tim_nguoi(ma_1)
        v = self.tim_nguoi(ma_2)
        if not u or not v:
            return "Không tìm thấy một hoặc cả hai thành viên."
        if u == v:
            return "Hai mã này là cùng một người."
        to_tien_chung = self.tim_to_tien_chung(self.root, u, v)
        doi_u = self._lay_cap_doi(u)
        doi_v = self._lay_cap_doi(v)
        doi_chung = self._lay_cap_doi(to_tien_chung) if to_tien_chung else 1
        kc_1 = doi_u - doi_chung
        kc_2 = doi_v - doi_chung
        ten_chung = to_tien_chung.name if to_tien_chung else "Không rõ"
        thong_tin = f"Tổ tiên chung gần nhất: {ten_chung} (Đời {doi_chung}).\n"
        thong_tin += f"- {u.name} thuộc Đời {doi_u} (cách tổ tiên chung {kc_1} đời).\n"
        thong_tin += f"- {v.name} thuộc Đời {doi_v} (cách tổ tiên chung {kc_2} đời).\n"
        tom_tat = self.quan_he_giua_hai_nguoi(ma_1, ma_2)
        return thong_tin + "=> Kết luận: " + tom_tat


class BoSinhDuLieuGiaLap:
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

    def _tao_ten(self, rng, ho, gioi_tinh):
        if gioi_tinh == "M":
            return ho + " " + rng.choice(self.male_middles) + " " + rng.choice(self.male_given)
        return ho + " " + rng.choice(self.female_middles) + " " + rng.choice(self.female_given)

    def sinh_du_lieu(self, n, nam_sinh_goc=1900, so_con_toi_da=4, co_dau_re=True):
        if n <= 0:
            return None, []

        rng = random.Random(self.seed)
        cay = CayGiaPha()
        ten_goc = self._tao_ten(rng, "Nguyen", "M")
        cay.them_nguoi(1, ten_goc, nam_sinh_goc, ma_cha_me=None, doi=1)
        goc = cay.tim_nguoi(1)

        danh_sach_nguoi = [goc]
        ung_vien = [goc]
        dem_con = {1: 0}
        vi_tri = 0
        ma_tiep_theo = 2

        while ma_tiep_theo <= n:
            while vi_tri < len(ung_vien) and dem_con.get(ung_vien[vi_tri].pid, 0) >= so_con_toi_da:
                vi_tri += 1

            if vi_tri < len(ung_vien):
                cuoi = min(len(ung_vien), vi_tri + max(1, (len(ung_vien) - vi_tri) // 2 + 1))
                nhom = ung_vien[vi_tri:cuoi]
                cha = rng.choice(nhom) if nhom else ung_vien[vi_tri]
            else:
                cha = danh_sach_nguoi[rng.randrange(len(danh_sach_nguoi))]

            gioi_tinh = rng.choice(["M", "F"])
            nam_sinh_con = min(2025, cha.birth_year + rng.randint(18, 35))
            ok, _ = cay.them_nguoi(
                ma_tiep_theo,
                self._tao_ten(rng, "Nguyen", gioi_tinh),
                nam_sinh_con,
                ma_cha_me=cha.pid,
                doi=cha.generation + 1,
            )
            if ok:
                con = cay.tim_nguoi(ma_tiep_theo)
                dem_con[cha.pid] = dem_con.get(cha.pid, 0) + 1
                dem_con[ma_tiep_theo] = 0
                danh_sach_nguoi.append(con)
                ung_vien.append(con)
                ma_tiep_theo += 1

            if co_dau_re and ma_tiep_theo <= n and rng.random() < 0.25:
                gioi_tinh_vo_chong = "F" if gioi_tinh == "M" else "M"
                ho_vo_chong = "Nguyen" if rng.random() < 0.2 else rng.choice(self.surnames[1:])
                nam_sinh_vo_chong = max(1920, min(2025, nam_sinh_con + rng.randint(-3, 4)))
                ok_s, _ = cay.them_nguoi(
                    ma_tiep_theo,
                    self._tao_ten(rng, ho_vo_chong, gioi_tinh_vo_chong),
                    nam_sinh_vo_chong,
                    ma_cha_me=None,
                    doi=con.generation,
                    ma_vo_chong=con.pid,
                    la_dau_re=True,
                )
                if ok_s:
                    vo_chong = cay.tim_nguoi(ma_tiep_theo)
                    con.spouse_id = vo_chong.pid
                    danh_sach_nguoi.append(vo_chong)
                    ma_tiep_theo += 1

        return cay, danh_sach_nguoi


def sinh_cay_tong_hop(so_nguoi, so_con_toi_da=4, seed=None):
    bo_sinh = BoSinhDuLieuGiaLap(seed=seed if seed is not None else 202609)
    cay, danh_sach_nguoi = bo_sinh.sinh_du_lieu(so_nguoi, nam_sinh_goc=1900, so_con_toi_da=so_con_toi_da, co_dau_re=False)
    tu_dien_tham_chieu = {p.pid: (p.name, p.birth_year, p.parent_id) for p in danh_sach_nguoi}
    return cay, tu_dien_tham_chieu


def do_thuc_nghiem_tang_gap_doi(n_bat_dau=1000, n_toi_da=100000, so_lan_lap=5, seed=4209):
    cac_moc = []
    n = n_bat_dau
    while n <= n_toi_da:
        cac_moc.append(n)
        n *= 2
    if cac_moc[-1] != n_toi_da:
        cac_moc.append(n_toi_da)

    bfs_nho_nhat_ms = []
    dfs_nho_nhat_ms = []
    cay_mau_10k = None

    for chi_so_moc, sz in enumerate(cac_moc):
        cay, _ = sinh_cay_tong_hop(sz, so_con_toi_da=4, seed=seed + chi_so_moc)
        if sz == 10000:
            cay_mau_10k = cay

        lan_chay_bfs = []
        lan_chay_dfs = []
        for _ in range(max(5, so_lan_lap)):
            t0 = time.perf_counter()
            _ = cay.duyet_theo_tung_doi()
            lan_chay_bfs.append((time.perf_counter() - t0) * 1000.0)

            t1 = time.perf_counter()
            _ = cay.dem_hau_due(cay.root)
            lan_chay_dfs.append((time.perf_counter() - t1) * 1000.0)

        bfs_nho_nhat_ms.append(min(lan_chay_bfs))
        dfs_nho_nhat_ms.append(min(lan_chay_dfs))

    if cay_mau_10k is None:
        cay_mau_10k, _ = sinh_cay_tong_hop(10000, so_con_toi_da=4, seed=seed + 99)

    return cac_moc, bfs_nho_nhat_ms, dfs_nho_nhat_ms, cay_mau_10k


def _lay_deu_nut(cac_nut, toi_da_moi_doi):
    if len(cac_nut) <= toi_da_moi_doi:
        return cac_nut
    buoc = len(cac_nut) / toi_da_moi_doi
    return [cac_nut[int(i * buoc)] for i in range(toi_da_moi_doi)]


def _ve_cay_theo_tung_doi(ax, cay, toi_da_moi_doi=8):
    ax.set_title("1. Hình cây gia phả theo từng đời", fontsize=11, fontweight="bold", color="#1E3A5F")
    cac_doi = cay.duyet_theo_tung_doi()
    if not cac_doi:
        ax.text(0.5, 0.5, "Cây trống", ha="center", va="center")
        ax.axis("off")
        return

    so_doi = len(cac_doi)
    toa_do = {}
    cac_doi_hien_thi = []
    for g_idx, cac_nut in enumerate(cac_doi):
        hien_thi = _lay_deu_nut(cac_nut, toi_da_moi_doi)
        cac_doi_hien_thi.append(hien_thi)
        y = 1.0 - (g_idx + 0.5) / so_doi
        buoc = 0.88 / (len(hien_thi) + 1)
        for i, nut in enumerate(hien_thi):
            x = 0.10 + buoc * (i + 1)
            toa_do[nut.pid] = (x, y)

    for hien_thi in cac_doi_hien_thi:
        for nut in hien_thi:
            if nut.parent and nut.parent.pid in toa_do:
                px, py = toa_do[nut.parent.pid]
                cx, cy = toa_do[nut.pid]
                ax.plot([px, cx], [py - 0.025, cy + 0.025], color="#94A3B8", linewidth=1.2, zorder=1)

    bang_mau = ["#2563EB", "#0D9488", "#D97706", "#7C3AED", "#DB2777", "#4F46E5"]
    for g_idx, hien_thi in enumerate(cac_doi_hien_thi):
        mau = bang_mau[g_idx % len(bang_mau)]
        y = 1.0 - (g_idx + 0.5) / so_doi
        ax.text(0.01, y, f"Đời {g_idx + 1}", va="center", ha="left", fontsize=8, fontweight="bold", color=mau)
        for nut in hien_thi:
            x, ny = toa_do[nut.pid]
            ten_ngan = nut.name.split()[-1]
            ax.scatter([x], [ny], s=260, color=mau, edgecolors="#FFFFFF", linewidth=1.5, zorder=2)
            ax.text(x, ny, f"{ten_ngan}\n({nut.pid})", ha="center", va="center", fontsize=7, color="white", fontweight="bold", zorder=3)

    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")


def chay_thuc_nghiem_va_ve_bieu_do(cua_so_cha=None, ham_ghi_log=None, anh_xuat="bieu_do_thuc_nghiem.png"):
    try:
        import matplotlib.pyplot as plt
    except ImportError:
        thong_bao = "Chưa cài matplotlib! Mở terminal gõ: & 'C:\\Users\\Administrator\\.local\\bin\\python3.14.exe' -m pip install matplotlib"
        if ham_ghi_log:
            ham_ghi_log(thong_bao)
        if cua_so_cha is not None:
            cua_so_cha.after(0, lambda: messagebox.showerror("Thiếu thư viện", thong_bao))
        return

    def _luong_chay():
        try:
            seed = 4209
            cac_moc, bfs_ms, dfs_ms, cay_10k = do_thuc_nghiem_tang_gap_doi(
                n_bat_dau=1000, n_toi_da=100000, so_lan_lap=5, seed=seed
            )

            cac_dong_bang = [
                f"KẾT QUẢ THỰC NGHIỆM (seed={seed}, tăng gấp đôi trong 10^3 - 10^5, min của 5 lần đo/mốc):",
                f"{'Số người (N)':>14} | {'BFS Hàng đợi (ms)':>18} | {'DFS Đệ quy (ms)':>16}",
                "-" * 56,
            ]
            for n, b, d in zip(cac_moc, bfs_ms, dfs_ms):
                cac_dong_bang.append(f"{n:>14,} | {b:>18.4f} | {d:>16.4f}")
            van_ban_bang = "\n".join(cac_dong_bang)

            fig, axes = plt.subplots(1, 3, figsize=(17, 5.5))
            fig.patch.set_facecolor("#F8FAFC")

            _ve_cay_theo_tung_doi(axes[0], cay_10k, toi_da_moi_doi=8)

            cac_doi_10k = cay_10k.duyet_theo_tung_doi()
            axes[1].bar(
                [f"Đời {i + 1}" for i in range(len(cac_doi_10k))],
                [len(g) for g in cac_doi_10k],
                color="#3B82F6",
                edgecolor="#1E293B",
                linewidth=0.6,
            )
            axes[1].set_title("2. Số người mỗi đời (N = 10.000)", fontsize=11, fontweight="bold", color="#1E3A5F")
            axes[1].set_xlabel("Thế hệ (Đời)")
            axes[1].set_ylabel("Số lượng thành viên (người)")
            axes[1].grid(axis="y", linestyle="--", alpha=0.45)

            axes[2].plot(cac_moc, bfs_ms, marker="o", linewidth=2.2, color="#EA580C", label="Duyệt theo mức (Queue / BFS)")
            axes[2].plot(cac_moc, dfs_ms, marker="s", linewidth=2.2, color="#16A34A", label="Duyệt đệ quy (Recursion / DFS)")
            axes[2].set_title("3. Thời gian duyệt theo số người", fontsize=11, fontweight="bold", color="#1E3A5F")
            axes[2].set_xlabel("Số người N (người)")
            axes[2].set_ylabel("Thời gian nhỏ nhất (ms)")
            axes[2].legend()
            axes[2].grid(True, linestyle="--", alpha=0.45)

            plt.tight_layout()
            fig.savefig(anh_xuat, dpi=180)

            if ham_ghi_log and cua_so_cha is not None:
                cua_so_cha.after(0, lambda: ham_ghi_log(f"{van_ban_bang}\n\nĐã lưu: {anh_xuat}"))
            plt.show()
        except Exception as loi:
            thong_bao_loi = f"Lỗi: {type(loi).__name__}: {loi}"
            if ham_ghi_log and cua_so_cha is not None:
                cua_so_cha.after(0, lambda m=thong_bao_loi: ham_ghi_log(m))

    if ham_ghi_log:
        ham_ghi_log("Đang chạy thực nghiệm từ N = 1,000 đến 100,000 (5 lần/mốc, lấy min)... Vui lòng đợi vài giây.")
    threading.Thread(target=_luong_chay, daemon=True).start()


class UngDungCayGiaPha:
    BG_MAIN = "#F1F5F9"
    BG_CARD = "#FFFFFF"
    BG_SIDEBAR = "#E2E8F0"
    PRIMARY = "#1D4ED8"
    PRIMARY_HOVER = "#1E40AF"
    TEXT_DARK = "#0F172A"

    def __init__(self, cua_so_goc):
        self.win = cua_so_goc
        self.win.title("Hệ Thống Quản Lý Cây Gia Phả - Chủ Đề 09")
        self.win.geometry("1220x740")
        self.win.configure(bg=self.BG_MAIN)
        self.tree = CayGiaPha()
        self._cau_hinh_kieu()
        self._nap_du_lieu_mau()
        self._dung_giao_dien()
        self.lam_moi_khung_cay()

    def _cau_hinh_kieu(self):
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

    def _nap_du_lieu_mau(self):
        du_lieu_mau = [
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
        for pid, name, year, p_id in du_lieu_mau:
            self.tree.them_nguoi(pid, name, year, p_id)

    def _dung_giao_dien(self):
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

        ttk.Button(quick_bar, text="Tra Mã 1", style="Primary.TButton", command=self.tra_nhanh_ma_1).pack(side=tk.LEFT, padx=3)
        ttk.Button(quick_bar, text="Quan hệ (Mã 1 & 2)", style="Action.TButton", command=self.quan_he_nhanh).pack(side=tk.LEFT, padx=3)
        ttk.Button(quick_bar, text="Tìm theo Năm trong Đời", style="Action.TButton", command=self.tim_nam_sinh_nhanh).pack(side=tk.LEFT, padx=3)

        main_body = ttk.Frame(self.win)
        main_body.pack(side=tk.TOP, fill=tk.BOTH, expand=True, padx=10, pady=10)

        left = ttk.LabelFrame(main_body, text="Bảng Chức Năng", style="Sidebar.TLabelframe", padding=10)
        left.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 10))
        buttons = [
            ("1. Vẽ / In cây gia phả", self.lam_moi_khung_cay, "Primary.TButton"),
            ("2. Tìm người (BST / Năm sinh)", self.gd_tim_nguoi, "Action.TButton"),
            ("3. Thêm Thủy tổ / Thêm con", self.gd_them_nguoi, "Action.TButton"),
            ("4. Kiểm tra chặn vòng lặp tổ tiên", self.gd_kiem_tra_vong_lap, "Action.TButton"),
            ("5. In danh sách theo từng đời", self.gd_in_theo_tung_doi, "Action.TButton"),
            ("6. Tổ tiên, Hậu duệ & Anh chị em", self.gd_to_tien_hau_due_anh_chi_em, "Action.TButton"),
            ("7. Tổ tiên chung & Quan hệ 2 người", self.gd_quan_he_hai_nguoi, "Action.TButton"),
            ("8. Sinh dữ liệu lớn (10³ - 10⁵)", self.gd_sinh_du_lieu_lon, "Action.TButton"),
            ("9. Chạy Thực nghiệm & 3 Biểu đồ", lambda: chay_thuc_nghiem_va_ve_bieu_do(self.win, self._ghi_log), "Primary.TButton"),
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

    def _cap_nhat_thong_ke(self):
        depth = self.tree.lay_do_sau_cay(self.tree.root)
        self.lbl_stats.config(text=f"Thành viên: {self.tree.total_nodes:,}  |  Số đời: {depth}")

    def _ghi_log(self, noi_dung):
        self.output_text.delete("1.0", tk.END)
        self.output_text.insert(tk.END, noi_dung)
        self.notebook.select(0)

    def _doc_so_nguyen(self, o_nhap, nhan):
        raw = o_nhap.get().strip()
        if not raw:
            messagebox.showwarning("Thiếu dữ liệu", f"Vui lòng nhập {nhan}.")
            return None
        try:
            return int(raw)
        except ValueError:
            messagebox.showerror("Sai định dạng", f"{nhan} phải là số nguyên.")
            return None

    def tra_nhanh_ma_1(self):
        pid = self._doc_so_nguyen(self.ent_id1, "Mã 1")
        if pid is None:
            return
        p = self.tree.tim_nguoi(pid)
        if not p:
            self._ghi_log(f"Không tìm thấy thành viên có mã {pid}.")
            return
        anc = ", ".join([a.name for a in self.tree.lay_to_tien(pid)]) or "Không có"
        sib = ", ".join([s.name for s in self.tree.lay_anh_chi_em(pid)]) or "Không có"
        self._ghi_log(
            f"THÔNG TIN THÀNH VIÊN (BST)\n"
            f"Mã: {p.pid} | Tên: {p.name} | Năm sinh: {p.birth_year}\n"
            f"- Đời: {self.tree._lay_cap_doi(p)}\n"
            f"- Số hậu duệ: {self.tree.dem_hau_due(p)}\n"
            f"- Tổ tiên: {anc}\n"
            f"- Anh chị em: {sib}"
        )

    def quan_he_nhanh(self):
        id1 = self._doc_so_nguyen(self.ent_id1, "Mã 1")
        id2 = self._doc_so_nguyen(self.ent_id2, "Mã 2")
        if id1 is None or id2 is None:
            return
        self._ghi_log(self.tree.lay_quan_he(id1, id2))

    def tim_nam_sinh_nhanh(self):
        gen = self._doc_so_nguyen(self.ent_gen, "Số đời")
        year = self._doc_so_nguyen(self.ent_year, "Năm sinh")
        if gen is None or year is None:
            return
        res = self.tree.tim_trong_doi(gen, year)
        self._ghi_log("\n".join([f"- Mã {p.pid}: {p.name} ({p.birth_year})" for p in res]) or "Không tìm thấy.")

    def lam_moi_khung_cay(self):
        self._cap_nhat_thong_ke()
        depth = self.tree.lay_do_sau_cay(self.tree.root)
        header = f"TỔNG QUAN | Số người: {self.tree.total_nodes:,} | Số thế hệ: {depth}\n" + "=" * 70 + "\n"
        if self.tree.total_nodes <= 500:
            tree_str = self.tree.xuat_cay_van_ban()
            self._ve_cay_truc_quan()
        else:
            tree_str = "(Cây > 500 người. Dùng chức năng '5. In danh sách theo từng đời' để xem.)"
            self.canvas.delete("all")
        self._ghi_log(header + tree_str)

    def _ve_cay_truc_quan(self):
        self.canvas.delete("all")
        if not self.tree.root or self.tree.total_nodes > 100:
            return
        self.canvas.update_idletasks()
        w = max(self.canvas.winfo_width(), 780)
        gens = self.tree.duyet_theo_tung_doi()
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
            node = self.tree.tim_nguoi(pid)
            self.canvas.create_rectangle(x - 54, y - 22, x + 54, y + 22, fill=bg_c, outline=bd_c, width=2)
            self.canvas.create_text(x, y - 7, text=node.name.split()[-1] + f" (#{pid})", font=("Segoe UI", 9, "bold"), fill="#0F172A")
            self.canvas.create_text(x, y + 9, text=f"NS: {node.birth_year}", font=("Segoe UI", 8), fill="#334155")

    def _mo_hop_thoai(self, tieu_de, cac_truong):
        dlg = tk.Toplevel(self.win)
        dlg.title(tieu_de)
        dlg.configure(bg=self.BG_CARD, padx=16, pady=14)
        dlg.transient(self.win)
        dlg.grab_set()

        entries = {}
        for row_i, (key, label, hint) in enumerate(cac_truong):
            tk.Label(dlg, text=label, bg=self.BG_CARD, fg=self.TEXT_DARK, font=("Segoe UI", 9, "bold")).grid(
                row=row_i, column=0, sticky="w", pady=5, padx=(0, 10)
            )
            ent = tk.Entry(dlg, width=28, font=("Segoe UI", 9))
            ent.grid(row=row_i, column=1, pady=5)
            if hint:
                ent.insert(0, hint)
            entries[key] = ent

        result = {"data": None}

        def xac_nhan():
            result["data"] = {k: e.get().strip() for k, e in entries.items()}
            dlg.destroy()

        btn_row = tk.Frame(dlg, bg=self.BG_CARD)
        btn_row.grid(row=len(cac_truong), column=0, columnspan=2, pady=(12, 0))
        ttk.Button(btn_row, text="Xác nhận", style="Primary.TButton", command=xac_nhan).pack(side=tk.LEFT, padx=6)
        ttk.Button(btn_row, text="Hủy", style="Action.TButton", command=dlg.destroy).pack(side=tk.LEFT, padx=6)

        self.win.wait_window(dlg)
        return result["data"]

    def gd_tim_nguoi(self):
        data = self._mo_hop_thoai(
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
            self.tra_nhanh_ma_1()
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
            self.tim_nam_sinh_nhanh()

    def gd_them_nguoi(self):
        data = self._mo_hop_thoai(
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
        ok, msg = self.tree.them_nguoi(pid, data["name"], year, parent_id)
        messagebox.showinfo("Kết quả", msg)
        if ok:
            self.lam_moi_khung_cay()

    def gd_kiem_tra_vong_lap(self):
        data = self._mo_hop_thoai(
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
        _, msg = self.tree.gan_con_chan_vong_lap(c_id, p_id)
        self._ghi_log(msg)
        messagebox.showwarning("Kết quả", msg)

    def gd_in_theo_tung_doi(self):
        gens = self.tree.duyet_theo_tung_doi()
        lines = [
            f"Đời {i + 1} ({len(g)} người): " + ", ".join([f"{p.name} [{p.pid}-{p.birth_year}]" for p in g[:25]])
            for i, g in enumerate(gens)
        ]
        self._ghi_log("\n\n".join(lines))

    def gd_to_tien_hau_due_anh_chi_em(self):
        data = self._mo_hop_thoai("Tra cứu", [("pid", "Nhập mã thành viên:", "2")])
        if not data:
            return
        try:
            pid = int(data["pid"])
        except ValueError:
            messagebox.showerror("Lỗi", "Mã phải là số nguyên.")
            return
        p = self.tree.tim_nguoi(pid)
        if p:
            anc = ", ".join([a.name for a in self.tree.lay_to_tien(pid)]) or "Không có"
            sib = ", ".join([s.name for s in self.tree.lay_anh_chi_em(pid)]) or "Không có"
            self._ghi_log(f"{p.name}\n- Số hậu duệ: {self.tree.dem_hau_due(p)}\n- Tổ tiên: {anc}\n- Anh chị em: {sib}")
        else:
            messagebox.showwarning("Không tìm thấy", f"Không có thành viên mã {pid}.")

    def gd_quan_he_hai_nguoi(self):
        data = self._mo_hop_thoai(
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
        self._ghi_log(self.tree.lay_quan_he(id1, id2))

    def gd_sinh_du_lieu_lon(self):
        data = self._mo_hop_thoai(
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
        self.tree, _ = sinh_cay_tong_hop(n, so_con_toi_da=4, seed=seed)
        messagebox.showinfo("Xong", f"Đã sinh {n:,} người!")
        self.lam_moi_khung_cay()


if __name__ == "__main__":
    root = tk.Tk()
    app = UngDungCayGiaPha(root)
    root.mainloop()