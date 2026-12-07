import math
from datetime import datetime
import pandas as pd
from algoritma import cari_rentang_kosong_terbaik, quick_sort
from skor import JENIS, label, skor_semua_jenis

MENIT_SLOT = 15
SLOT_SEHARI = 24 * 60 // MENIT_SLOT
PRIORITAS = {"Tinggi" : 3, "Sedang": 2, "Rendah": 1}
MAKS_KEGIATAN = 8
MAKS_NAMA = 40

def teks_ke_menit(teks):
    jam, menit = teks.split(":")
    return int(jam) * 60 + int(menit)

def menit_ke_teks(menit):
    return f"{menit // 60:02d}:{menit % 60:02d}"

def pilihan_jam():
    hasil = []
    for m in range(0, 24 * 60 + 1, MENIT_SLOT):
        hasil.append(menit_ke_teks(m))
    return hasil

def durasi_ke_menit(nilai, satuan):
    if satuan == "jam":
        return int(round(float(nilai) * 60))
    return int(nilai)

def teks_durasi(menit):
    jam = menit // 60
    sisa = menit % 60

    if jam and sisa:
        return f"{jam} jam {sisa} menit"
    if jam:
        return f"{jam} jam"
    return f"{sisa} menit"

def bulat_ke_atas(menit):
    return int(math.ceil(menit / MENIT_SLOT)) * MENIT_SLOT

#INPUT
def cek_nama_kota(kota):
    kota = kota.strip()
    if len(kota) < 2 or len(kota) > 60:
        raise ValueError("Nama kota harus 2-60 karakter.")
    for huruf in kota:
        if not (huruf.isalpha() or huruf in " .,'-"):
            raise ValueError("Nama kota hanya boleh berisi huruf.")
    return kota

def buat_kegiatan(nomor, nama, jenis, durasi_menit, prioritas):
    nama = " ".join(str(nama).split()) 
    if not nama:
        raise ValueError(f"Nama kegiatan ke-{nomor} masih kosong.")
    if len(nama) > MAKS_NAMA:
        raise ValueError(f"Nama kegiatan ke-{nomor} terlalu panjang (maksimal {MAKS_NAMA} karakter).")
    if jenis not in JENIS:
        raise ValueError(f"Jenis kegiatan ke-{nomor} tidak dikenal.")
    if prioritas not in PRIORITAS:
        raise ValueError(f"Prioritas kegiatan ke-{nomor} tidak dikenal.")
    if durasi_menit < MENIT_SLOT:
        raise ValueError(f"Durasi kegiatan ke-{nomor} minimal {MENIT_SLOT} menit.")
    return {"nomor": nomor, "nama": nama, "jenis": jenis, "durasi_menit": int(durasi_menit),
            "prioritas": prioritas}


def urutkan_kegiatan(daftar):
    data = []
    for k in daftar:
        salinan = dict(k)
        salinan["nilai_urut"] = PRIORITAS[k["prioritas"]] * 10000 + k["durasi_menit"] - k["nomor"] / 100
        data.append(salinan)
    return quick_sort(data, "nilai_urut")


def skor_per_slot(skor_jam):
    hasil = []
    for slot in range(SLOT_SEHARI):
        hasil.append(skor_jam[slot * MENIT_SLOT // 60])
    return hasil


def tandai_slot(mulai_menit, selesai_menit):
    mulai_slot = mulai_menit // MENIT_SLOT
    selesai_slot = selesai_menit // MENIT_SLOT
    terisi = []
    for slot in range(SLOT_SEHARI):
        terisi.append(slot < mulai_slot or slot >= selesai_slot)
    return terisi

def isi_jadwal(k, mulai, rata2):
    selesai = mulai + k["durasi_menit"]
    skor = round(rata2, 1)
    kategori = label(skor)
    if k["jenis"] == "Dalam ruangan":
        kategori = "aman (di dalam)"     
    return {"nama": k["nama"], "jenis": k["jenis"], "prioritas": k["prioritas"],
            "durasi_menit": k["durasi_menit"], "mulai_menit": mulai, "selesai_menit": selesai,
            "mulai": menit_ke_teks(mulai), "selesai": menit_ke_teks(selesai),
            "skor": skor, "kategori": kategori}


def susun_jadwal(kegiatan, skor_jenis, mulai_menit, selesai_menit):
    terisi = tandai_slot(mulai_menit, selesai_menit)

    slot_jenis = {}    
    for jenis, skor_jam in skor_jenis.items():
        slot_jenis[jenis] = skor_per_slot(skor_jam)

    jadwal = []
    tidak_muat = []
    for k in urutkan_kegiatan(kegiatan):
        panjang = int(math.ceil(k["durasi_menit"] / MENIT_SLOT))
        hasil = cari_rentang_kosong_terbaik(slot_jenis[k["jenis"]], terisi, panjang)
        if hasil is None:
            tidak_muat.append({"nama": k["nama"], "jenis": k["jenis"], "prioritas": k["prioritas"],
                               "durasi_menit": k["durasi_menit"],
                               "alasan": "Tidak ada jam kosong yang cukup panjang."})
            continue
        awal = hasil["awal"]
        for slot in range(awal, awal + panjang):
            terisi[slot] = True
        jadwal.append(isi_jadwal(k, awal * MENIT_SLOT, hasil["rata2"]))
    return quick_sort(jadwal, "mulai_menit", menaik=True), tidak_muat

def jam_dalam_rentang(mulai_menit, selesai_menit):
    """Jam-jam (0-23) yang tersentuh rentang waktu. 07:30-09:15 -> [7, 8, 9]."""
    akhir = min(24, int(math.ceil(selesai_menit / 60)))
    return list(range(mulai_menit // 60, akhir))

def rata2(nilai_list):
    isi = [v for v in nilai_list if v is not None]
    if not isi:
        return None
    return round(sum(isi) / len(isi), 1)

def maks(nilai_list):
    isi = [v for v in nilai_list if v is not None]
    if not isi:
        return None
    return round(max(isi), 1)

def min_aman(nilai_list):
    isi = [v for v in nilai_list if v is not None]
    if not isi:
        return None
    return round(min(isi), 1)

def kondisi_terbanyak(per_jam, daftar_jam):
    """Hitung frekuensi kondisi cuaca dengan DICTIONARY, kembalikan yang paling sering."""
    hitung = {}
    for j in daftar_jam:
        k = per_jam[j]["kondisi"]
        hitung[k] = hitung.get(k, 0) + 1
    terbaik = None
    for k, n in hitung.items():
        if terbaik is None or n > hitung[terbaik]:
            terbaik = k
    return terbaik or "Tidak diketahui"

def cuaca_rentang(per_jam, mulai_menit, selesai_menit):
    """Cuaca singkat pada jam kegiatan, misalnya 'Cerah berawan, 27.5 °C, peluang hujan maks 20%'."""
    daftar_jam = jam_dalam_rentang(mulai_menit, selesai_menit)
    suhu = rata2([per_jam[j]["suhu"] for j in daftar_jam])
    hujan = maks([per_jam[j]["hujan"] for j in daftar_jam])
    bagian = [kondisi_terbanyak(per_jam, daftar_jam)]
    if suhu is not None:
        bagian.append(f"{suhu} °C")
    if hujan is not None:
        bagian.append(f"peluang hujan maks {int(hujan)}%")
    return ", ".join(bagian)

def ringkas_cuaca(per_jam, harian, mulai_menit, selesai_menit):
    """Ringkasan cuaca untuk rentang waktu hari itu (dictionary) + kalimat ringkasan."""
    daftar_jam = jam_dalam_rentang(mulai_menit, selesai_menit)
    luar = skor_semua_jenis(per_jam)["Luar ruangan"]

    jam_hujan = []                           
    for j in daftar_jam:
        if per_jam[j]["hujan"] is not None and per_jam[j]["hujan"] >= 50:
            jam_hujan.append(f"{j:02d}:00")

    uv_tertinggi = None
    for j in daftar_jam:
        uv = per_jam[j]["uv"]
        if uv is not None and (uv_tertinggi is None or uv > per_jam[uv_tertinggi]["uv"]):
            uv_tertinggi = j

    peringkat = []                                   
    for j in daftar_jam:
        peringkat.append({"jam": j, "skor": luar[j]})
    jam_terbaik = []
    for r in quick_sort(peringkat, "skor")[:3]:
        jam_terbaik.append(f"{r['jam']:02d}:00 (skor {r['skor']})")

    curah = [per_jam[j]["curah_mm"] for j in daftar_jam if per_jam[j]["curah_mm"] is not None]
    c = {
        "kondisi_umum": kondisi_terbanyak(per_jam, daftar_jam),
        "suhu_min": min_aman([per_jam[j]["suhu"] for j in daftar_jam]),
        "suhu_maks": maks([per_jam[j]["suhu"] for j in daftar_jam]),
        "terasa_maks": maks([per_jam[j]["terasa"] for j in daftar_jam]),
        "kelembapan_rata2": rata2([per_jam[j]["kelembapan"] for j in daftar_jam]),
        "hujan_maks": int(maks([per_jam[j]["hujan"] for j in daftar_jam]) or 0),
        "jam_rawan_hujan": jam_hujan,
        "curah_total_mm": round(sum(curah), 1),
        "uv_maks": maks([per_jam[j]["uv"] for j in daftar_jam]),
        "jam_uv_maks": f"{uv_tertinggi:02d}:00" if uv_tertinggi is not None else None,
        "angin_maks": maks([per_jam[j]["angin"] for j in daftar_jam]),
        "pm25_rata2": rata2([per_jam[j]["pm25"] for j in daftar_jam]),
        "matahari_terbit": harian.get("matahari_terbit"),
        "matahari_terbenam": harian.get("matahari_terbenam"),
        "jam_terbaik_luar_ruangan": jam_terbaik,
    }
    c["teks"] = kalimat_cuaca(c)
    return c


def kalimat_cuaca(c):
    """Ringkasan cuaca dalam kalimat (tanpa AI, dengan if/elif)."""
    kalimat = [f"Secara umum {c['kondisi_umum'].lower()}, suhu {c['suhu_min']}-{c['suhu_maks']} °C."]
    if c["jam_rawan_hujan"]:
        kalimat.append(f"Rawan hujan sekitar jam {c['jam_rawan_hujan'][0]}"
                       + (f" sampai {c['jam_rawan_hujan'][-1]}" if len(c["jam_rawan_hujan"]) > 1 else "")
                       + f" (peluang maks {c['hujan_maks']}%).")
    elif c["hujan_maks"] >= 30:
        kalimat.append(f"Ada kemungkinan hujan ringan (peluang maks {c['hujan_maks']}%).")
    else:
        kalimat.append("Kemungkinan besar tidak hujan.")
    if c["uv_maks"] is not None and c["uv_maks"] >= 8:
        kalimat.append(f"UV sangat tinggi sekitar jam {c['jam_uv_maks']}, hindari terik matahari.")
    if c["pm25_rata2"] is not None and c["pm25_rata2"] >= 35:
        kalimat.append("Kualitas udara kurang baik.")
    if c["jam_terbaik_luar_ruangan"]:
        kalimat.append("Jam terbaik untuk di luar: " + c["jam_terbaik_luar_ruangan"][0].split(" ")[0] + ".")
    return " ".join(kalimat)

def rangkai_hasil(pengguna, lokasi, tanggal, per_jam, harian, mulai_menit, selesai_menit, kegiatan,
                  sekarang_menit=None):
    if selesai_menit - mulai_menit < MENIT_SLOT:
        raise ValueError("Jam selesai harus lebih lambat dari jam mulai.")
    catatan = []
    mulai_efektif = mulai_menit
    if sekarang_menit is not None and sekarang_menit > mulai_menit:
        mulai_efektif = bulat_ke_atas(sekarang_menit)
        if mulai_efektif >= selesai_menit:
            raise ValueError("Jam yang dipilih untuk hari ini sudah lewat. Pilih jam selesai yang lebih malam "
                             "atau tanggal lain.")
        catatan.append(f"Hari ini sudah lewat jam {menit_ke_teks(mulai_menit)}, jadi jadwal dimulai paling "
                       f"cepat {menit_ke_teks(mulai_efektif)}.")

    total = 0
    for k in kegiatan:
        total += k["durasi_menit"]
    tersedia = selesai_menit - mulai_efektif
    if total > tersedia:
        catatan.append(f"Total durasi kegiatan ({teks_durasi(total)}) lebih lama dari waktu yang tersedia "
                       f"({teks_durasi(tersedia)}). Kegiatan prioritas rendah mungkin tidak terjadwal.")

    skor_jenis = skor_semua_jenis(per_jam)
    jadwal, tidak_muat = susun_jadwal(kegiatan, skor_jenis, mulai_efektif, selesai_menit)
    for j in jadwal:
        j["cuaca"] = cuaca_rentang(per_jam, j["mulai_menit"], j["selesai_menit"])

    sekarang = datetime.now()
    return {
        "id": sekarang.strftime("%Y%m%d%H%M%S%f"),
        "dibuat": sekarang.strftime("%Y-%m-%d %H:%M"),
        "pengguna": pengguna,
        "kota": lokasi["nama"], "label_kota": lokasi.get("label", lokasi["nama"]),
        "tanggal": tanggal.isoformat(),
        "jam_mulai": menit_ke_teks(mulai_menit), "jam_selesai": menit_ke_teks(selesai_menit),
        "kegiatan": kegiatan,
        "jadwal": jadwal,
        "tidak_terjadwal": tidak_muat,
        "catatan": catatan,
        "cuaca": ringkas_cuaca(per_jam, harian, mulai_menit, selesai_menit),                      
        "per_jam": per_jam,
        "harian": harian,
        "skor_jenis": skor_jenis,
        "saran": None, "sumber": None,
        "chat": [],
    }


def tabel_jadwal(hasil):
    baris = []
    for j in hasil["jadwal"]:
        baris.append({"Jam": f"{j['mulai']}-{j['selesai']}", "Kegiatan": j["nama"], "Jenis": j["jenis"],
                      "Prioritas": j["prioritas"], "Durasi": teks_durasi(j["durasi_menit"]),
                      "Skor": j["skor"], "Kategori": j["kategori"], "Cuaca saat itu": j.get("cuaca", "-")})
    return pd.DataFrame(baris)

def ringkasan_untuk_ai(hasil):
    """Data ringkas (hasil olahan) yang dikirim ke AI, bukan data mentah."""
    jadwal = []
    for j in hasil["jadwal"]:
        jadwal.append(f"{j['mulai']}-{j['selesai']} {j['nama']} ({j['jenis']}, prioritas {j['prioritas']}, "
                      f"skor {j['skor']} {j['kategori']}; cuaca: {j['cuaca']})")
    tidak = []
    for t in hasil["tidak_terjadwal"]:
        tidak.append(f"{t['nama']} ({teks_durasi(t['durasi_menit'])}, prioritas {t['prioritas']})")
    cuaca_jam = []
    for b in hasil["per_jam"]:
        teks = f"{b['jam']:02d}:00 {b['kondisi']}, {b['suhu']}°C (terasa {b['terasa']}), hujan {b['hujan']}%"
        teks += f" {b['curah_mm']}mm, angin {b['angin']} km/j, UV {b['uv']}"
        if b["pm25"] is not None:
            teks += f", PM2.5 {b['pm25']}"
        cuaca_jam.append(teks)
    c = dict(hasil["cuaca"])
    c.pop("teks", None)
    return {
        "kota": hasil["label_kota"], "tanggal": hasil["tanggal"],
        "rentang_hari": f"{hasil['jam_mulai']}-{hasil['jam_selesai']}",
        "ringkasan_cuaca": c,
        "jadwal": jadwal,
        "tidak_terjadwal": tidak,
        "catatan": hasil["catatan"],
        "cuaca_per_jam": cuaca_jam,
    }