import streamlit as st

import riwayat
from proses import HALAMAN_HASIL, NAMA_APP, TAGLINE, siapkan_halaman

siapkan_halaman()
st.markdown(f"## 🕘 {NAMA_APP}")
st.caption(TAGLINE)

pengguna = st.session_state.pengguna
st.subheader(f"Riwayat jadwal {pengguna}")
daftar = riwayat.daftar(pengguna)         
st.caption(f"{len(daftar)} jadwal tersimpan sebagai stack: yang terakhir dibuat atau dibuka ada di paling atas "
           f"(maksimal {riwayat.MAKS_PER_PENGGUNA}, yang paling bawah dibuang).")
if not daftar:
    st.info("Belum ada jadwal. Buat di halaman **Susun Jadwal**.")
    st.stop()

for h in daftar:
    judul = f"{h['tanggal']} · {h['label_kota']} · {len(h['jadwal'])} kegiatan"
    with st.expander(judul):
        st.caption(f"Dibuat {h['dibuat']}. {h['cuaca']['teks']}")
        for j in h["jadwal"]:
            st.markdown(f"- **{j['mulai']}-{j['selesai']}** {j['nama']} ({j['jenis']}, skor {j['skor']})")
        for t in h["tidak_terjadwal"]:
            st.markdown(f"- ~~{t['nama']}~~ tidak terjadwal")
        a, b = st.columns([1, 5])
        if a.button("Buka", key="buka_" + h["id"], type="primary"):
            st.session_state.hasil = h
            st.session_state.pdf_bytes = None
            st.switch_page(HALAMAN_HASIL)
        if b.button("Hapus", key="hapus_" + h["id"]):
            riwayat.hapus(pengguna, h["id"])
            terbuka = st.session_state.hasil
            if terbuka and terbuka["id"] == h["id"]:
                st.session_state.hasil = None
            st.rerun()
