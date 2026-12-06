"""Halaman masuk: pilih Pengguna (cukup nama) atau Admin (login)."""
import hmac

import streamlit as st

from core import tampilan as tp


def _akun_admin():
    """Akun admin dibaca dari Streamlit Secrets, bukan dari kode atau repositori."""
    try:
        return str(st.secrets["admin"]["username"]), str(st.secrets["admin"]["password"])
    except Exception:
        return None, None


def _sama(a, b):
    return hmac.compare_digest(a.encode(), b.encode())


def tampil():
    tp.navbar("Belum masuk", "kunci")
    kiri, kanan = st.columns([1.15, 1], gap="large")
    with kiri:
        tp.hero("Kenali penyakit daun padi dengan cepat",
                "Pilih gejala yang terlihat, dan sistem menunjukkan penyakitnya lengkap dengan gambar contoh "
                "dan cara mengendalikannya.", tag="Sistem pakar forward chaining")
        st.markdown(
            tp.fitur("centang", "Mudah dipakai", "Cukup centang gejala pada daun. Tanpa kata sandi untuk pengguna.")
            + tp.fitur("gambar", "Ada gambar contoh", "Bandingkan daun Anda dengan gambar penyakit agar tidak bingung.")
            + tp.fitur("buku", "Berdasarkan literatur", "Solusi pengendalian disajikan secara ringkas dan mudah dipahami.")
            + tp.fitur("daun", "5 penyakit, 16 gejala", "Blas daun, hawar daun bakteri, tungro, dan bercak cokelat."),
            unsafe_allow_html=True)
    with kanan:
        st.write("")
        with st.container(border=True):
            st.markdown("#### Masuk ke aplikasi")
            tab_pengguna, tab_admin = st.tabs(["Pengguna", "Admin"])

            with tab_pengguna:
                with st.form("form_pengguna", border=False):
                    nama = st.text_input("Nama Anda", placeholder="Tulis nama")
                    kirim = st.form_submit_button("Masuk sebagai Pengguna", use_container_width=True,
                                                  type="primary", icon=":material/arrow_forward:")
                st.caption("Tanpa kata sandi. Nama dicatat pada riwayat diagnosa.")
                if kirim:
                    if not nama.strip():
                        st.warning("Nama wajib diisi.")
                    else:
                        st.session_state.peran = "pengguna"
                        st.session_state.nama = nama.strip()[:60]
                        st.rerun()

            with tab_admin:
                with st.form("form_admin", border=False):
                    user = st.text_input("Nama pengguna")
                    sandi = st.text_input("Kata sandi", type="password")
                    kirim = st.form_submit_button("Login sebagai Admin", use_container_width=True,
                                                  type="primary", icon=":material/lock:")
                if kirim:
                    u, p = _akun_admin()
                    if u is None:
                        st.error("Akun admin belum dikonfigurasi. Isi Streamlit Secrets "
                                 "(lihat .streamlit/secrets.toml.example).")
                    elif _sama(user, u) and _sama(sandi, p):
                        st.session_state.peran = "admin"
                        st.session_state.nama = "Admin"
                        st.rerun()
                    else:
                        st.error("Nama pengguna atau kata sandi salah.")
    tp.kaki()
