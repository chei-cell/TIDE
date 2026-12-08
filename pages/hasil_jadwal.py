import streamlit as st

import ai
import grafik
from jadwal import ringkasan_untuk_ai, tabel_jadwal, teks_durasi
from proses import HALAMAN_EKSPOR, NAMA_APP, TAGLINE, butuh_hasil, siapkan_halaman, simpan_hasil

siapkan_halaman()
st.markdown(f"## 📊 {NAMA_APP}")
st.caption(TAGLINE)

hasil = butuh_hasil()
st.subheader(f"Jadwal {hasil['tanggal']} di {hasil['label_kota']}")
st.caption(f"Rentang hari {hasil['jam_mulai']}-{hasil['jam_selesai']}. Dibuat {hasil['dibuat']}.")

c = hasil["cuaca"]
st.markdown("### ☁️ Ringkasan cuaca")
st.info(c["teks"])
st.markdown(
    """
    <style>
    [data-testid="stMetricValue"] { font-size: 1.3rem !important; }
    [data-testid="stMetricValue"] > div { white-space: normal !important; }
    </style>
    """,
    unsafe_allow_html=True,
)
m1, m2, m3, m4, m5 = st.columns(5)
m1.metric("Kondisi umum", c["kondisi_umum"])
m2.metric("Suhu", f"{c['suhu_min']}-{c['suhu_maks']} °C")
m3.metric("Peluang hujan maks", f"{c['hujan_maks']}%")
m4.metric("UV maks", c["uv_maks"])
m5.metric("PM2.5 rata-rata", c["pm25_rata2"] if c["pm25_rata2"] is not None else "tidak ada")
st.caption(f"Matahari terbit {c['matahari_terbit']}, terbenam {c['matahari_terbenam']}. "
           f"Jam terbaik untuk di luar: {', '.join(c['jam_terbaik_luar_ruangan']) or '-'}.")

st.markdown("### 🗓️ Jadwal yang disarankan")
for cat in hasil["catatan"]:
    st.warning(cat)
if hasil["jadwal"]:
    st.dataframe(tabel_jadwal(hasil), hide_index=True, width="stretch")
    st.caption("Skor 0-100 = kecocokan cuaca (70 ke atas baik, 40-69 cukup, di bawah 40 buruk). "
               "Kegiatan dalam ruangan tidak terganggu cuaca; ia sengaja diletakkan pada jam yang cuacanya "
               "kurang baik, supaya jam cerah tersisa untuk kegiatan luar ruangan.")
else:
    st.error("Tidak ada kegiatan yang bisa dijadwalkan.")
for t in hasil["tidak_terjadwal"]:
    st.error(f"**{t['nama']}** ({teks_durasi(t['durasi_menit'])}, prioritas {t['prioritas']}) tidak terjadwal: "
             f"{t['alasan']} Coba kurangi durasi atau perpanjang jam selesai.")

st.markdown("### 📈 Grafik")
ka, kb = st.columns([3, 2])
with ka:
    grafik.tampilkan(grafik.grafik_cuaca(hasil))
with kb:
    grafik.tampilkan(grafik.grafik_pie(hasil))

st.markdown("### 💡 Penjelasan dan saran AI")
if ai.cari_file_secrets() is None:
    st.warning("File pengaturan AI belum ditemukan. Salin secrets.toml ke: " + ai.FILE_SECRETS)


def buat_penjelasan():
    with st.spinner("AI sedang menyusun penjelasan. Jika pindah ke model lokal, bisa butuh 10-60 detik..."):
        hasil["saran"], hasil["sumber"], hasil["catatan_ai"] = ai.saran_ai(ringkasan_untuk_ai(hasil))
    st.session_state.pdf_bytes = None
    simpan_hasil(hasil)


if not hasil["saran"]:
    buat_penjelasan()
st.caption(f"Sumber: {hasil['sumber']}")
if hasil.get("catatan_ai"):
    st.warning("Catatan: " + hasil["catatan_ai"])
st.write(hasil["saran"])
if st.button("Buat ulang penjelasan", type="tertiary"):
    hasil["saran"] = None
    st.rerun()

st.divider()
st.page_link(HALAMAN_EKSPOR, label="Unduh ringkasan (PDF, Excel, JSON)", icon="📄")
