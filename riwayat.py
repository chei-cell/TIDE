import json
import os
 
FOLDER = os.path.dirname(os.path.abspath(__file__))
FILE_RIWAYAT = os.path.join(FOLDER, "riwayat.json")
MAKS_PER_PENGGUNA = 20
 
class Stack:
    def __init__(self, isi=None):
        self.data = []
        if isi:
            for item in isi:
                self.push(item)
 
    def push(self, item):
        self.data.append(item)
 
    def pop(self):
        if self.is_empty():
            return None
        return self.data.pop()
 
    def peek(self):
        if self.is_empty():
            return None
        return self.data[-1]
 
    def is_empty(self):
        return len(self.data) == 0
 
    def size(self):
        return len(self.data)
 
    def ke_list(self):
        return list(self.data)
 
 
def isi_dari_atas(stack):
    salinan = Stack(stack.ke_list())
    hasil = []
    while not salinan.is_empty():
        hasil.append(salinan.pop())
    return hasil
 
 
def keluarkan_id(stack, id_hasil):
    bantu = Stack()
    ketemu = None
    while not stack.is_empty():
        atas = stack.pop()
        if atas["id"] == id_hasil:
            ketemu = atas
            break
        bantu.push(atas)
    while not bantu.is_empty():
        stack.push(bantu.pop())
    return ketemu
 
 
def buang_paling_bawah(stack):
    bantu = Stack()
    while not stack.is_empty():
        bantu.push(stack.pop())
    bantu.pop()
    while not bantu.is_empty():
        stack.push(bantu.pop())
 
 
def muat(path=FILE_RIWAYAT):
    if not os.path.exists(path):
        return {}
    try:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
    except (ValueError, OSError):
        return {}
    if not isinstance(data, dict):
        return {}
    return data
 
 
def simpan(data, path=FILE_RIWAYAT):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
 
 
def ambil_stack(data, nama):
    return Stack(data.get(nama, []))
 
 
def daftar(nama, path=FILE_RIWAYAT):
    stack = ambil_stack(muat(path), nama)
    return isi_dari_atas(stack)
 
 
def tambah_atau_perbarui(nama, hasil, path=FILE_RIWAYAT):
    data = muat(path)
    stack = ambil_stack(data, nama)
    keluarkan_id(stack, hasil["id"])
    stack.push(hasil)
    if stack.size() > MAKS_PER_PENGGUNA:
        buang_paling_bawah(stack)
    data[nama] = stack.ke_list()
    simpan(data, path)
 
 
def hapus(nama, id_hasil, path=FILE_RIWAYAT):
    data = muat(path)
    stack = ambil_stack(data, nama)
    if keluarkan_id(stack, id_hasil) is None:
        return False
    data[nama] = stack.ke_list()
    simpan(data, path)
    return True
 
 
def pindah_pengguna(nama_lama, nama_baru, path=FILE_RIWAYAT):
    data = muat(path)
    stack = Stack(data.pop(nama_lama, []))
    for h in stack.ke_list():
        h["pengguna"] = nama_baru
    if not stack.is_empty():
        data[nama_baru] = stack.ke_list()
    simpan(data, path)
 