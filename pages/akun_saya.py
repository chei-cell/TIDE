import streamlit as st

import akun
import riwayat
from proses import NAMA_APP, TAGLINE, siapkan_halaman

siapkan_halaman()
st.markdown(f"## 👤 {NAMA_APP}")
st.caption(TAGLINE)

pengguna = st.session_state.pengguna
st.subheader(f"Akun {pengguna}")
if st.session_state.get("pesan_akun"):
    st.success(st.session_state.pesan_akun)
    st.session_state.pesan_akun = None

kiri, kanan = st.columns(2)
with kiri:
    st.markdown("#### Ganti username")
    with st.form("form_ganti_nama", clear_on_submit=True):
        nama_baru = st.text_input("Username baru", max_chars=akun.MAKS_NAMA)
        password = st.text_input("Password (untuk konfirmasi)", type="password", max_chars=akun.MAKS_PASSWORD)
        kirim_nama = st.form_submit_button("Ganti username", type="primary")
    if kirim_nama:
        try:
            baru = akun.ganti_nama(pengguna, nama_baru, password)
            riwayat.pindah_pengguna(pengguna, baru)         
            st.session_state.pengguna = baru
            if st.session_state.hasil:
                st.session_state.hasil["pengguna"] = baru
            st.session_state.pesan_akun = f"Username berhasil diganti menjadi {baru}. Riwayat Anda ikut pindah."
            st.rerun()
        except ValueError as e:
            st.error(str(e))

with kanan:
    st.markdown("#### Ganti password")
    with st.form("form_ganti_password", clear_on_submit=True):
        lama = st.text_input("Password lama", type="password", max_chars=akun.MAKS_PASSWORD)
        baru = st.text_input("Password baru", type="password", max_chars=akun.MAKS_PASSWORD,
                             help=f"Minimal {akun.MIN_PASSWORD} karakter.")
        ulang = st.text_input("Ulangi password baru", type="password", max_chars=akun.MAKS_PASSWORD)
        kirim_pass = st.form_submit_button("Ganti password", type="primary")
    if kirim_pass:
        try:
            akun.ganti_password(pengguna, lama, baru, ulang)
            st.session_state.pesan_akun = "Password berhasil diganti."
            st.rerun()
        except ValueError as e:
            st.error(str(e))

st.caption("Catatan: password disimpan apa adanya di users.json (belum dienkripsi).")
