import streamlit as st

import ai
from jadwal import ringkasan_untuk_ai
from proses import NAMA_APP, TAGLINE, butuh_hasil, siapkan_halaman, simpan_hasil

siapkan_halaman()
st.markdown(f"## 💬 {NAMA_APP}")
st.caption(TAGLINE)

hasil = butuh_hasil()
st.subheader(f"Chatbot cuaca: {hasil['label_kota']}, {hasil['tanggal']}")
st.caption("Tanyakan apa saja tentang cuaca hari itu. Contoh: \"Jam 3 sore hujan tidak?\", "
           "\"Perlu bawa jaket?\", \"Lari pagi jam 6 aman?\", "
           )
if ai.cari_file_secrets() is None:
    st.warning("File pengaturan AI belum ditemukan. Salin secrets.toml ke: " + ai.FILE_SECRETS)
lampu_gemini = "🟢" if ai.gemini_siap() else "🔴"
lampu_qwen = "🟢" if ai.server_lokal_siap() else "🔴"
st.caption(f"{lampu_gemini} {ai.NAMA_GEMINI} (utama) · {lampu_qwen} {ai.NAMA_QWEN} (cadangan). "
           "Jika keduanya mati, chatbot menjawab dengan aturan sederhana.")

chat = hasil.setdefault("chat", [])        # LIST of dictionary, ikut tersimpan di riwayat
with st.container(border=True):
    for p in chat:
        with st.chat_message(p["role"]):
            st.write(p["content"])
            if p.get("sumber"):
                st.caption("Sumber: " + p["sumber"])
    jawaban_baru = st.container()
    pertanyaan = st.chat_input("Tulis pertanyaan tentang cuaca hari ini...")
    if pertanyaan:
        pertanyaan = pertanyaan.strip()[:500]
        with jawaban_baru:
            with st.chat_message("user"):
                st.write(pertanyaan)
            with st.chat_message("assistant"):
                with st.spinner("Sedang menjawab..."):
                    jawaban, sumber, catatan = ai.tanya_ai(ringkasan_untuk_ai(hasil), chat, pertanyaan)
                st.write(jawaban)
                st.caption("Sumber: " + sumber)
                if catatan:
                    st.warning("Catatan: " + catatan)
        chat.append({"role": "user", "content": pertanyaan})
        chat.append({"role": "assistant", "content": jawaban, "sumber": sumber})
        simpan_hasil(hasil)
if chat and st.button("Hapus percakapan"):
    chat.clear()
    simpan_hasil(hasil)
    st.rerun()
