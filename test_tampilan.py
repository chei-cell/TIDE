import ai
from bantuan_tes import contoh_hasil, jalankan_tes, tmp_file


def matikan_ai():
    palsu = {"LOKAL_URL": "http://127.0.0.1:9/v1", "LOKAL_TIMEOUT": 3}
    ai.baca_file_secrets = lambda: palsu

def test_halaman_login_terbuka():
    from streamlit.testing.v1 import AppTest
    app = AppTest.from_file("app.py").run(timeout=30)
    assert not app.exception, app.exception
    assert app.title[0].value == "TIDE"


def test_semua_halaman_minta_login():
    import os
    from streamlit.testing.v1 import AppTest
    folder_pages = os.path.join(os.path.dirname(os.path.abspath(__file__)), "pages")
    for nama in sorted(os.listdir(folder_pages)):
        if nama.endswith(".py") and "tentang" not in nama.lower():
            app = AppTest.from_file("app.py").run(timeout=30)
            app.switch_page("pages/" + nama).run(timeout=30)
            assert not app.exception, (nama, app.exception)
            assert "login" in app.warning[0].value.lower(), nama


def test_bersihkan_jawaban():
    assert ai.bersihkan_jawaban("<think>mikir dulu</think>\nHalo!") == "Halo!"
    assert ai.bersihkan_jawaban("  Siap  ") == "Siap"


def test_pengaturan_dari_secrets():
    asli_file, asli_fungsi = ai.FILE_SECRETS, ai.baca_file_secrets
    path = tmp_file("secrets.toml")
    with open(path, "w", encoding="utf-8") as f:
        f.write('LOKAL_URL = "http://127.0.0.1:8888/v1"\nLOKAL_API_KEY = "sk-unsloth-abc"\n')
    try:
        ai.FILE_SECRETS = path
        ai.baca_file_secrets = asli_fungsi
        assert ai.baca_pengaturan("LOKAL_URL") == "http://127.0.0.1:8888/v1"
        assert ai.header_lokal() == {"Authorization": "Bearer sk-unsloth-abc"}
        assert ai.baca_pengaturan("LOKAL_MAKS_TOKEN") == 700              # tidak diisi -> nilai bawaan
    finally:
        ai.FILE_SECRETS = asli_file


def test_qwen_mati_memberi_pesan_jelas():
    matikan_ai()
    try:
        ai.panggil_qwen("halo")
        assert False, "seharusnya gagal"
    except ValueError as e:
        assert "Unsloth Studio" in str(e)
    assert ai.server_lokal_siap() is False


def buka_halaman(halaman, hasil=None):
    from streamlit.testing.v1 import AppTest
    app = AppTest.from_file("app.py").run(timeout=30)
    app.session_state["pengguna"] = "tes_otomatis"
    app.session_state["hasil"] = hasil
    app.switch_page(halaman).run(timeout=60)
    assert not app.exception, (halaman, app.exception)
    return app


def test_halaman_susun_jadwal():
    app = buka_halaman("pages/susun_jadwal.py")
    assert app.text_input[0].label == "Kota" and len(app.text_input) == 4     
    app.number_input[0].set_value(5).run(timeout=30)
    assert len(app.text_input) == 6                                          


def test_halaman_hasil_jadwal():
    hasil = contoh_hasil()
    hasil["saran"], hasil["sumber"] = "Contoh saran.", "Tes"        
    app = buka_halaman("pages/hasil_jadwal.py", hasil)
    assert len(app.dataframe) == 1 and len(app.dataframe[0].value) == 3

def test_pie_chart():
    import matplotlib.pyplot as plt
    import grafik
    hasil = contoh_hasil()                    
    data = grafik.data_pie(hasil)
    assert data[-1] == {"label": "Di luar jadwal", "menit": 840 - 225, "jam": ""}
    total = 0
    for d in data:
        total += d["menit"]
    assert total == 840
    plt.close(grafik.grafik_pie(hasil))
    plt.close(grafik.grafik_cuaca(hasil))
    assert grafik.ke_png(grafik.grafik_cuaca(hasil)).read(4) == b"\x89PNG"


def test_saran_jika_ai_mati():
    from jadwal import ringkasan_untuk_ai
    matikan_ai()
    teks, sumber, catatan = ai.saran_ai(ringkasan_untuk_ai(contoh_hasil()))
    assert sumber == ai.NAMA_CADANGAN and "Lari pagi" in teks
    assert "GEMINI_API_KEY" in catatan and "Unsloth Studio" in catatan        


def test_chatbot_jika_ai_mati():
    from jadwal import ringkasan_untuk_ai
    matikan_ai()
    r = ringkasan_untuk_ai(contoh_hasil())
    teks, sumber, catatan = ai.tanya_ai(r, [{"role": "user", "content": "Halo"}], "Suhunya berapa?")
    assert sumber == ai.NAMA_CADANGAN and "27.0" in teks


class JawabanPalsu:
    """Pengganti jawaban requests.post, supaya tes tidak butuh internet, API key, atau Unsloth Studio."""
    def __init__(self, kode, isi):
        self.status_code = kode
        self.isi = isi
        self.text = str(isi)

    def json(self):
        return self.isi


def server_palsu(kode_gemini):
    """requests.post palsu: Gemini menjawab dengan kode_gemini, Qwen lokal selalu menjawab 'Jawaban Qwen'."""
    def post(url, json=None, headers=None, timeout=None):
        if "generativelanguage" in url:
            return JawabanPalsu(kode_gemini, {"candidates": [{"content": {"parts": [{"text": "Jawaban Gemini"}]}}]})
        return JawabanPalsu(200, {"choices": [{"message": {"content": "Jawaban Qwen"}}]})
    return post


def test_format_pesan_gemini():
    sistem, contents = ai.ubah_ke_format_gemini([{"role": "system", "content": "Aturan"},
                                                  {"role": "user", "content": "Halo"},
                                                  {"role": "assistant", "content": "Hai"}])
    assert sistem == "Aturan"
    assert [c["role"] for c in contents] == ["user", "model"] and contents[1]["parts"][0]["text"] == "Hai"


def test_gemini_utama_lalu_qwen_jika_limit():
    asli = ai.requests.post
    ai.baca_file_secrets = lambda: {"GEMINI_API_KEY": "kunci-tes"}
    pesan = [{"role": "user", "content": "Halo"}]
    try:
        ai.requests.post = server_palsu(200)
        assert ai.minta_ai(pesan) == ("Jawaban Gemini", ai.NAMA_GEMINI, "")      
        ai.requests.post = server_palsu(429)
        teks, sumber, catatan = ai.minta_ai(pesan)                                
        assert teks == "Jawaban Qwen" and sumber == ai.NAMA_QWEN and "limit" in catatan
    finally:
        ai.requests.post = asli


if __name__ == "__main__":
    print("Selesai. Gagal:", jalankan_tes(globals()))