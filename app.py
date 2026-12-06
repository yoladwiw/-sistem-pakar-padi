"""Sistem Pakar Diagnosa Penyakit Daun Padi (forward chaining).

Jalankan:  streamlit run app.py
Alur: halaman masuk -> pilih peran (Pengguna / Admin) -> halaman sesuai peran.
"""
import streamlit as st

from core import database as db
from core import tampilan
from halaman import admin, beranda, hasil_diagnosa, masuk, pilih_gejala

st.set_page_config(page_title="Pakar Daun Padi", page_icon="🌾", layout="wide")
tampilan.suntik_css()


db.siapkan()   # cepat dan aman dipanggil setiap rerun; tidak memakai cache
st.session_state.setdefault("peran", None)     # None | "pengguna" | "admin"
st.session_state.setdefault("nama", "")


def keluar():
    for k in list(st.session_state.keys()):
        del st.session_state[k]


MENU_PENGGUNA = {
    "Beranda": beranda.tampil,
    "Pilih Gejala": pilih_gejala.tampil,
    "Hasil Diagnosa": hasil_diagnosa.tampil,
}
MENU_ADMIN = {
    "Dashboard": admin.dashboard,
    "Data Penyakit": admin.data_penyakit,
    "Data Gejala": admin.data_gejala,
    "Data Rule": admin.data_rule,
    "Data Solusi": admin.data_solusi,
    "Riwayat Diagnosa": admin.riwayat,
}
IKON_MENU = {
    "Beranda": "home", "Pilih Gejala": "checklist", "Hasil Diagnosa": "assignment",
    "Dashboard": "dashboard", "Data Penyakit": "coronavirus", "Data Gejala": "search",
    "Data Rule": "account_tree", "Data Solusi": "medication", "Riwayat Diagnosa": "history",
}

peran = st.session_state.peran
if peran is None:
    masuk.tampil()
else:
    menu = MENU_PENGGUNA if peran == "pengguna" else MENU_ADMIN
    kunci = f"menu_{peran}"
    st.session_state.setdefault(kunci, next(iter(menu)))
    with st.sidebar:
        st.markdown("##### Navigasi")
        st.radio("Halaman", list(menu), key=kunci, label_visibility="collapsed",
                 format_func=lambda m: f":material/{IKON_MENU[m]}:  {m}")
        if peran == "pengguna":
            n = sum(1 for k, v in st.session_state.items() if k.startswith("g_") and v)
            st.metric("Gejala dipilih", n)
        st.divider()
        st.button("Logout" if peran == "admin" else "Keluar", icon=":material/logout:",
                  on_click=keluar, use_container_width=True)
    tampilan.navbar("Admin" if peran == "admin" else st.session_state.nama,
                    "perisai" if peran == "admin" else "pengguna")
    menu[st.session_state[kunci]]()
    tampilan.kaki()
