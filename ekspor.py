import io
import json
import os

import pandas as pd
from fpdf import FPDF

import grafik
from jadwal import tabel_jadwal, teks_durasi

FOLDER = os.path.dirname(os.path.abspath(__file__))
LOGO = os.path.join(FOLDER, "assets", "logo.jpeg")

def data_untuk_json(hasil):
    data = {}
    for kunci in ["pengguna", "label_kota", "tanggal", "jam_mulai", "jam_selesai", "kegiatan",
                  "jadwal", "tidak_terjadwal", "catatan", "cuaca", "saran", "sumber", "per_jam", "skor_jenis"]:
        data[kunci] = hasil.get(kunci)
    return data

def ke_json(data):
    return json.dumps(data, ensure_ascii=False, indent=2, default=str).encode("utf-8")

def nama_file_aman(teks):
    hasil = ""
    for huruf in str(teks):
        if huruf.isalnum() or huruf in "-_":
            hasil += huruf
        else:
            hasil += "_"
    return hasil[:60] or "laporan"

# ini excel ye 
def tabel_cuaca(hasil):
    df = pd.DataFrame(hasil["per_jam"])
    df["skor_luar_ruangan"] = hasil["skor_jenis"]["Luar ruangan"]
    df["skor_dalam_ruangan"] = hasil["skor_jenis"]["Dalam ruangan"]
    return df

def ke_excel(hasil) : 
    c = hasil["cuaca"]
    ringkasan = [
        ("Pengguna", hasil["pengguna"]), ("Kota", hasil["label_kota"]), ("Tanggal", hasil["tanggal"]),
        ("Rentang hari", f"{hasil['jam_mulai']}-{hasil['jam_selesai']}"),
        ("Kondisi umum", c["kondisi_umum"]), ("Suhu (°C)", f"{c['suhu_min']} - {c['suhu_maks']}"),
        ("Peluang hujan maks (%)", c["hujan_maks"]), ("Jam rawan hujan", ", ".join(c["jam_rawan_hujan"]) or "-"),
        ("UV maks", c["uv_maks"]), ("PM2.5 rata-rata", c["pm25_rata2"] if c["pm25_rata2"] is not None else "-"),
        ("Matahari terbit", c["matahari_terbit"]), ("Matahari terbenam", c["matahari_terbenam"]),
        ("Ringkasan", c["teks"]),
        ("Saran AI", hasil["saran"] or "-"), ("Sumber saran", hasil["sumber"] or "-"),
    ]
    buffer = io.BytesIO()
    with pd.ExcelWriter(buffer) as writer:
        pd.DataFrame(ringkasan, columns=["Keterangan", "Isi"]).to_excel(writer, sheet_name="Ringkasan", index=False)
        tabel_jadwal(hasil).to_excel(writer, sheet_name="Jadwal", index=False)
        if hasil["tidak_terjadwal"]:
            pd.DataFrame(hasil["tidak_terjadwal"]).to_excel(writer, sheet_name="Tidak terjadwal", index=False)
        tabel_cuaca(hasil).to_excel(writer, sheet_name="Cuaca per jam", index=False)
    return buffer.getvalue()

# ini pdf ye 
def bersih_latin(teks):
    teks = str(teks)
    ganti = {"–": "-", "—": "-", "’": "'", "‘": "'", "“": '"', "”": '"', "•": "-", "…": "...", "→": "->",
             "µ": "u"}
    for lama, baru in ganti.items():
        teks = teks.replace(lama, baru)
    teks = teks.replace("**", "").replace("##", "").replace("`", "")
    return teks.encode("latin-1", "replace").decode("latin-1")

def ke_pdf(hasil):
    pdf = FPDF()
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.add_page()

    def judul(teks, ukuran=14):
        pdf.set_font("Helvetica", "B", ukuran)
        pdf.cell(0, 9, bersih_latin(teks), new_x="LMARGIN", new_y="NEXT")

    def paragraf(teks, ukuran=11):
        pdf.set_font("Helvetica", size=ukuran)
        pdf.multi_cell(0, 6, bersih_latin(teks), new_x="LMARGIN", new_y="NEXT")

    if os.path.exists(LOGO):
        pdf.image(LOGO, x=10, y=8, w=35)
        pdf.ln(28)
    judul("Jadwal Harian TIDE", 20)
    paragraf("Catch the right time, every day.")
    paragraf(f"Nama: {hasil['pengguna']}\nKota: {hasil['label_kota']}\nTanggal: {hasil['tanggal']}\n"
             f"Rentang hari: {hasil['jam_mulai']}-{hasil['jam_selesai']}")
    pdf.ln(2)

    c = hasil["cuaca"]
    pm = c["pm25_rata2"] if c["pm25_rata2"] is not None else "tidak tersedia"
    judul("Ringkasan cuaca")
    paragraf(c["teks"])
    paragraf(f"Suhu: {c['suhu_min']} - {c['suhu_maks']} C (terasa maks {c['terasa_maks']} C)\n"
             f"Peluang hujan maks: {c['hujan_maks']}%, curah hujan total {c['curah_total_mm']} mm\n"
             f"UV maks: {c['uv_maks']} (jam {c['jam_uv_maks']}), angin maks {c['angin_maks']} km/jam\n"
             f"PM2.5 rata-rata: {pm}\n"
             f"Matahari terbit {c['matahari_terbit']}, terbenam {c['matahari_terbenam']}")
    pdf.ln(2)

    judul("Jadwal")
    lebar = [26, 52, 28, 22, 22, 40]
    kepala = ["Jam", "Kegiatan", "Jenis", "Prioritas", "Skor", "Cuaca"]
    pdf.set_font("Helvetica", "B", 9)
    for i in range(len(kepala)):
        pdf.cell(lebar[i], 7, kepala[i], border=1)
    pdf.ln()
    pdf.set_font("Helvetica", size=8)
    for j in hasil["jadwal"]:
        isi = [f"{j['mulai']}-{j['selesai']}", j["nama"][:30], j["jenis"], j["prioritas"],
               f"{j['skor']} ({j['kategori']})", j["cuaca"].split(",")[0][:24]]
        for i in range(len(isi)):
            pdf.cell(lebar[i], 7, bersih_latin(isi[i]), border=1)
        pdf.ln()
    if not hasil["jadwal"]:
        paragraf("Tidak ada kegiatan yang terjadwal.")
    pdf.ln(2)
    if hasil["tidak_terjadwal"]:
        judul("Tidak terjadwal", 12)
        for t in hasil["tidak_terjadwal"]:
            paragraf(f"- {t['nama']} ({teks_durasi(t['durasi_menit'])}, prioritas {t['prioritas']}): {t['alasan']}")
    for cat in hasil["catatan"]:
        paragraf("Catatan: " + cat, 9)
    pdf.ln(2)

    judul("Grafik")
    pdf.image(grafik.ke_png(grafik.grafik_cuaca(hasil)), w=170)
    pdf.image(grafik.ke_png(grafik.grafik_pie(hasil)), w=120)

    if hasil["saran"]:
        judul(f"Saran ({hasil['sumber']})")
        paragraf(hasil["saran"])
    else:
        judul("Saran")
        paragraf("Penjelasan AI belum tersedia. Buka halaman Hasil Jadwal dulu agar penjelasan dibuat.")
    return bytes(pdf.output())
