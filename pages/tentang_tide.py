import streamlit as st

from proses import NAMA_APP, TAGLINE, siapkan_halaman

siapkan_halaman(perlu_login=False)
st.markdown(f"## 🌊 {NAMA_APP}")
st.subheader(TAGLINE)

st.markdown("### Filosofi")
st.write(
    "*Tide* berarti pasang surut air laut. Nelayan tidak melawan pasang surut: mereka membaca ritmenya, "
    "lalu berlayar pada saat yang tepat. Cuaca juga naik turun dari jam ke jam. TIDE membantu Anda menyusun "
    "hari supaya setiap kegiatan jatuh pada jam yang paling pas."
)

st.markdown("### Cara TIDE menyusun jadwal")
st.markdown(
    "1. Cuaca per jam diambil dari Open-Meteo, lalu diubah menjadi **skor 0-100** sesuai jenis kegiatan "
    "(luar ruangan atau dalam ruangan). Bobot tiap faktor adalah asumsi kelompok.\n"
    "2. Kegiatan diurutkan dengan **quick sort**: prioritas tinggi dulu, lalu yang paling lama.\n"
    "3. Hari dibagi menjadi slot 15 menit. Untuk tiap kegiatan, TIDE melakukan **searching rentang jam terbaik "
    "yang belum terisi** (linear search), lalu menandai rentang itu sebagai terisi. Jadi tidak ada jadwal bentrok.\n"
    "4. AI hanya menjelaskan jadwal dan menjawab pertanyaan, tidak menghitung jadwal. AI utama adalah **Gemini**. "
    "Jika Gemini kena limit atau gagal, otomatis pindah ke **Qwen 3.5-4B lokal**. Jika keduanya mati, "
    "dipakai jawaban berbasis aturan."
)


st.markdown("### Tim")
st.markdown("- **Angela Revaline Setiawan**: skor cuaca, quick sort, searching rentang jam, ringkasan, cadangan, tes\n"
            "- **Alicia Luna Santoso**: data Open-Meteo, cache, akun, riwayat, ekspor PDF/Excel/JSON\n"
            "- **Cheila Zefanya Wibowo**: halaman Streamlit, tema, grafik, Gemini, Qwen 3.5-4B, dan chatbot")
