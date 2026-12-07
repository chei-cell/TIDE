from datetime import date

import akun
import cuaca
from bantuan_tes import contoh_hasil, harus_gagal, jalankan_tes, tmp_file


def json_cuaca_palsu():
    waktu = [f"2026-11-25T{j:02d}:00" for j in range(24)]
    return {"hourly": {"time": waktu,
                       "temperature_2m": [26.0] * 24, "apparent_temperature": [28.0] * 24,
                       "relative_humidity_2m": [70] * 24, "precipitation_probability": [10] * 24,
                       "precipitation": [0.0] * 24, "weather_code": [1] * 24, "cloud_cover": [40] * 24,
                       "wind_speed_10m": [7.5] * 24, "uv_index": [3.0] * 24, "is_day": [1] * 24},
            "daily": {"sunrise": ["2026-11-25T05:21"], "sunset": ["2026-11-25T17:48"]}}


def test_olah_per_jam():
    per_jam = cuaca.olah_per_jam(json_cuaca_palsu()["hourly"], {})
    assert len(per_jam) == 24
    assert per_jam[7]["jam"] == 7 and per_jam[7]["kondisi"] == "Cerah berawan"
    assert per_jam[7]["suhu"] == 26.0 and per_jam[7]["pm25"] is None
    assert cuaca.teks_kode(63) == "Hujan sedang" and cuaca.teks_kode(None) == "Tidak diketahui"


def test_login_register():
    path = tmp_file("users.json")
    assert akun.register("Valine", "rahasia1", "rahasia1", path) == "Valine"
    assert akun.muat_users(path) == {"Valine": "rahasia1"}
    harus_gagal(akun.register, "valine", "abcd", "abcd", path)            # nama sudah dipakai (huruf kecil)
    harus_gagal(akun.register, "Budi", "abcd", "abce", path)              # password ulang beda
    harus_gagal(akun.register, "Bu", "abcd", "abcd", path)                # nama terlalu pendek
    harus_gagal(akun.register, "Budi", "abc", "abc", path)                # password terlalu pendek
    assert akun.login(" valine ", "rahasia1", path) == "Valine"
    harus_gagal(akun.login, "Valine", "salah", path)
    harus_gagal(akun.login, "Tidak Ada", "abcd", path)
    assert akun.muat_users(path + ".tidak_ada") == {}

def test_ambil_cuaca_lengkap():
    def palsu(url, params) : 
        if url == cuaca.URL_UDARA : 
            return {"hourly": {"time": json_cuaca_palsu()["hourly"]["time"], "pm2_5": [20.5] * 24}}
        return json_cuaca_palsu()
    asli = cuaca.minta_data
    cuaca.minta_data = palsu
    try : 
        per_jam, harian = cuaca.ambil_cuaca(-7.8, 110.4, date(2026, 11, 25))
    finally:
        cuaca.minta_data = asli
    assert len(per_jam) == 24 and per_jam[10]["pm25"] == 20.5
    assert harian == {"matahari_terbit": "05:21", "matahari_terbenam": "17:48"}

def test_minta_data_gagal():
    import requests

    def putus(*argumen, **opsi):
        raise requests.ConnectionError("internet mati")

    asli = requests.get
    requests.get = putus
    try:
        harus_gagal(cuaca.minta_data, cuaca.URL_CUACA, {})
    finally:
        requests.get = asli


def test_cache_dictionary():
    panggilan = []

    def lokasi_palsu(kota):
        panggilan.append(kota)
        return {"nama": kota, "label": kota, "lat": 1.0, "lon": 2.0}

    asli_lokasi, asli_cuaca = cuaca.cari_lokasi, cuaca.ambil_cuaca
    cuaca.cari_lokasi = lokasi_palsu
    cuaca.ambil_cuaca = lambda lat, lon, tanggal: ([], {})
    try:
        cache = {}
        cuaca.ambil_data("Yogyakarta", date(2026, 11, 25), cache)
        cuaca.ambil_data("yogyakarta ", date(2026, 11, 25), cache)
        cuaca.ambil_data("Yogyakarta", date(2026, 11, 26), cache)
    finally:
        cuaca.cari_lokasi, cuaca.ambil_cuaca = asli_lokasi, asli_cuaca
    assert len(panggilan) == 2 and list(cache.keys()) == ["yogyakarta|2026-11-25", "yogyakarta|2026-11-26"]

def test_cari_lokasi_indonesia_diutamakan():
    desa = {"name": "Semarang", "admin1": "DI Yogyakarta", "country": "Indonesia", "feature_code": "PPL",
            "latitude": -7.9, "longitude": 110.4}
    kota = {"name": "Semarang", "admin1": "Jawa Tengah", "country": "Indonesia", "feature_code": "PPLA",
            "population": 1288084, "latitude": -6.99, "longitude": 110.42}

    def palsu(url, params):
        if params.get("countryCode") == "ID":
            return {"results": [desa, kota]}
        return {}

    asli = cuaca.minta_data
    cuaca.minta_data = palsu
    try:
        assert cuaca.cari_lokasi("Semarang")["label"] == "Semarang, Jawa Tengah, Indonesia"
        assert cuaca.cari_lokasi("Semarang, Yogyakarta")["provinsi"] == "DI Yogyakarta"
        harus_gagal(cuaca.cari_lokasi, "Semarang, Bali")        # tidak ada Semarang di Bali
    finally:
        cuaca.minta_data = asli
        
def test_ganti_nama_dan_password():
    import riwayat
    path = tmp_file("users.json")
    path_r = tmp_file("riwayat.json")
    akun.register("Valine", "abcd", "abcd", path)
    akun.register("Budi", "efgh", "efgh", path)
    riwayat.tambah_atau_perbarui("Valine", dict(contoh_hasil(), id="1"), path_r)
    harus_gagal(akun.ganti_nama, "Valine", "Angela", "salah", path)
    harus_gagal(akun.ganti_nama, "Valine", "budi", "abcd", path)
    assert akun.ganti_nama("Valine", "Angela", "abcd", path) == "Angela"
    riwayat.pindah_pengguna("Valine", "Angela", path_r)
    assert akun.muat_users(path) == {"Angela": "abcd", "Budi": "efgh"}
    assert akun.login("angela", "abcd", path) == "Angela"
    assert riwayat.daftar("Valine", path_r) == [] and riwayat.daftar("Angela", path_r)[0]["pengguna"] == "Angela"
    harus_gagal(akun.ganti_password, "Angela", "salah", "wxyz", "wxyz", path)
    harus_gagal(akun.ganti_password, "Angela", "abcd", "wxyz", "wxyq", path)
    harus_gagal(akun.ganti_password, "Angela", "abcd", "ab", "ab", path)
    akun.ganti_password("Angela", "abcd", "wxyz", "wxyz", path)
    assert akun.login("Angela", "wxyz", path) == "Angela"
    harus_gagal(akun.login, "Angela", "abcd", path)

def test_operasi_stack():
    from riwayat import isi_dari_atas, keluarkan_id, buang_paling_bawah, peek, pop, push
    stack = []
    assert pop(stack) is None and peek(stack) is None
    for i in ["A", "B", "C", "D"]:
        push(stack, {"id": i})
    assert peek(stack)["id"] == "D"
    assert [h["id"] for h in isi_dari_atas(stack)] == ["D", "C", "B", "A"]
    assert len(stack) == 4
    assert keluarkan_id(stack, "B")["id"] == "B" and keluarkan_id(stack, "Z") is None
    assert [h["id"] for h in stack] == ["A", "C", "D"] 
    buang_paling_bawah(stack)
    assert [h["id"] for h in stack] == ["C", "D"] and pop(stack)["id"] == "D"
    
def test_riwayat():
    import riwayat
    path = tmp_file("riwayat.json")
    h1 = dict(contoh_hasil(), id="1")
    riwayat.tambah_atau_perbarui("Valine", h1, path)
    riwayat.tambah_atau_perbarui("Valine", dict(h1, id="2"), path)
    riwayat.tambah_atau_perbarui("Budi", dict(h1, id="9"), path)
    assert [h["id"] for h in riwayat.daftar("Valine", path)] == ["2", "1"]
    
    h1["saran"] = "Bawa payung"
    riwayat.tambah_atau_perbarui("Valine", h1, path)
    
    assert [h["id"] for h in riwayat.daftar("Valine", path)] == ["1", "2"] 
    
    assert riwayat.ambil("Valine", "1", path)["saran"] == "Bawa payung"
    assert riwayat.hapus("Valine", "1", path) and not riwayat.hapus("Valine", "1", path)
    assert [h["id"] for h in riwayat.daftar("Valine", path)] == ["2"] and len(riwayat.daftar("Budi", path)) == 1
    for i in range(riwayat.MAKS_PER_PENGGUNA + 3):
        riwayat.tambah_atau_perbarui("Cici", dict(h1, id=str(100 + i)), path)
    milik = riwayat.daftar("Cici", path)
    assert len(milik) == riwayat.MAKS_PER_PENGGUNA
    assert milik[0]["id"] == "122" and milik[-1]["id"] == "103" 

def test_ekspor_json_excel():
    import ekspor
    hasil = contoh_hasil()
    hasil["chat"] = [{"role": "user", "content": "rahasia chat"}]
    isi_json = ekspor.ke_json(ekspor.data_untuk_json(hasil))
    assert b"Lari pagi" in isi_json and b"rahasia chat" not in isi_json      # chat tidak ikut diekspor
    assert ekspor.ke_excel(hasil)[:2] == b"PK"                                # file .xlsx diawali "PK"
    assert "skor_dalam_ruangan" in ekspor.tabel_cuaca(hasil).columns
    assert ekspor.nama_file_aman("tide Yogyakarta/../2026") == "tide_Yogyakarta____2026"


def test_ekspor_pdf():
    import ekspor
    hasil = contoh_hasil()
    assert ekspor.bersih_latin("**Halo** – 30 °C ’ok’ 😀") == "Halo - 30 °C 'ok' ?"
    assert ekspor.ke_pdf(hasil)[:4] == b"%PDF"
    hasil["saran"] = "- Lari jam 07:00 – bawa air 😀"
    hasil["sumber"] = "Qwen 3.5-4B lokal"
    assert ekspor.ke_pdf(hasil)[:4] == b"%PDF"


if __name__ == "__main__":
    print("Selesai. Gagal:", jalankan_tes(globals()))