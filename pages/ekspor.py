import streamlit as st

import ekspor
from proses import NAMA_APP, TAGLINE, butuh_hasil, siapkan_halaman

siapkan_halaman()
st.markdown(f"## 📄 {NAMA_APP}")
st.caption(TAGLINE)

hasil = butuh_hasil()
st.subheader(f"Ekspor jadwal {hasil['tanggal']} di {hasil['label_kota']}")
st.write("Ringkasan berisi ringkasan cuaca, tabel jadwal, grafik, dan penjelasan AI. "
         "Percakapan chatbot tidak ikut dimasukkan.")
if not hasil["saran"]:
    st.info("Penjelasan AI belum ada. Buka halaman **Hasil Jadwal** dulu supaya penjelasan ikut masuk ke file.")

nama_file = ekspor.nama_file_aman(f"tide_jadwal_{hasil['kota']}_{hasil['tanggal']}")
e0, e1, e2 = st.columns(3)
with e0:
    st.markdown("**PDF**")
    st.caption("Laporan siap cetak, lengkap dengan grafik.")
    if st.button("Siapkan PDF"):
        with st.spinner("Membuat PDF..."):
            try:
                st.session_state.pdf_bytes = ekspor.ke_pdf(hasil)
            except Exception as e:
                st.session_state.pdf_bytes = None
                st.error(f"PDF gagal dibuat: {e}")
    if st.session_state.pdf_bytes:
        st.download_button("Unduh PDF", st.session_state.pdf_bytes, nama_file + ".pdf", "application/pdf")
with e1:
    st.markdown("**Excel**")
    st.caption("Sheet Ringkasan, Jadwal, dan Cuaca per jam.")
    st.download_button("Unduh Excel", ekspor.ke_excel(hasil), nama_file + ".xlsx",
                       "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
with e2:
    st.markdown("**JSON**")
    st.caption("Data lengkap untuk dibaca program lain.")
    st.download_button("Unduh JSON", ekspor.ke_json(ekspor.data_untuk_json(hasil)), nama_file + ".json",
                       "application/json")
