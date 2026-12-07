import json 
import os 

FOLDER = os.path.dirname(os.path.abspath(__file__))
FILE_RIWAYAT = os.path.join(FOLDER, "riwayat.json")
MAKS_PER_PENGGUNA = 20

def push(stack, item):
    stack.append(item)

def pop(stack):
    if len(stack) == 0:
        return None
    return stack.pop()

def peek(stack) : 
    if len(stack) == 0:
        return None
    return stack[-1]

def isi_dari_atas(stack):
    salinan = list(stack)
    hasil = []
    while len(salinan) > 0:
        hasil.append(pop(salinan))
    return hasil

def keluarkan_id(stack, id_hasil):
    bantu = []
    ketemu = None
    while len(stack) > 0:
        atas = pop(stack)
        if atas["id"] == id_hasil:
            ketemu = atas
            break
        push(bantu, atas)
    while len(bantu) > 0:
        push(stack, pop(bantu))
    return ketemu

def buang_paling_bawah(stack):
    bantu = []
    while len(stack) > 0:
        push(bantu, pop(stack))
    pop(bantu) 
    while len(bantu) > 0:
        push(stack, pop(bantu))
        
#riyawat jasonnya 
def muat(path=FILE_RIWAYAT):
    if not os.path.exists(path):
        return {}
    try:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
    except (ValueError, OSError) :
        return {}
    if not isinstance(data, dict):
        return {}
    return data

def simpan(data, path=FILE_RIWAYAT):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)

def daftar(nama, path=FILE_RIWAYAT):
    stack = muat(path).get(nama, [])
    return isi_dari_atas(stack)

def tambah_atau_perbarui(nama, hasil, path=FILE_RIWAYAT):
    data = muat(path)
    stack = data.setdefault(nama, [])
    keluarkan_id(stack, hasil["id"])
    push(stack, hasil)
    if len(stack) > MAKS_PER_PENGGUNA:
        buang_paling_bawah(stack)
    simpan(data, path)

def hapus(nama, id_hasil, path=FILE_RIWAYAT):
    data = muat(path)
    stack = data.get(nama, [])
    if keluarkan_id(stack, id_hasil) is None:
        return False
    simpan(data, path)
    return True

def ambil(nama, id_hasil, path=FILE_RIWAYAT):
    for h in daftar(nama, path):
        if h["id"] == id_hasil:
            return h
    return None

def pindah_pengguna(nama_lama, nama_baru, path=FILE_RIWAYAT):
    data = muat(path)
    stack = data.pop(nama_lama, [])
    for h in stack:
        h["pengguna"] = nama_baru
    if stack:
        data[nama_baru] = stack
    simpan(data, path)

