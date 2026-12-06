import streamlit as st

from core import database as db
from core import tampilan as tp


def _ke_pilih_gejala():
    st.session_state.menu_pengguna = "Pilih Gejala"


def _ciri(kode, gejala, aturan):
    """Ciri utama = gejala pada rule pertama penyakit itu."""
    for r in aturan:
        if r["kode_penyakit"] == kode:
            return [gejala.get(g, g) for g in r["premis"]]
    return []


def tampil():
    tp.hero(f"Selamat datang, {st.session_state.nama}",
            "Pilih gejala yang terlihat pada daun padi, dan sistem akan menunjukkan penyakitnya "
            "beserta gambar contoh dan cara mengendalikannya.", tag="Beranda")
    st.button("Mulai Diagnosa", type="primary", icon=":material/arrow_forward:", on_click=_ke_pilih_gejala)
    st.write("")

    n = db.hitung()
    c1, c2, c3 = st.columns(3)
    c1.markdown(tp.stat("daun", n["penyakit"], "penyakit dapat dikenali"), unsafe_allow_html=True)
    c2.markdown(tp.stat("cari", n["gejala"], "gejala untuk dipilih"), unsafe_allow_html=True)
    c3.markdown(tp.stat("papan", n["aturan"], "rule forward chaining"), unsafe_allow_html=True)

    st.markdown("### Cara menggunakan")
    a, b, c = st.columns(3)
    a.markdown(tp.langkah(1, "centang", "Pilih gejala", "Amati daun padi, lalu centang gejala yang sesuai."),
               unsafe_allow_html=True)
    b.markdown(tp.langkah(2, "cari", "Tekan Diagnosa", "Sistem mencocokkan gejala Anda dengan rule yang ada."),
               unsafe_allow_html=True)
    c.markdown(tp.langkah(3, "obat", "Baca hasilnya", "Lihat penyakit, gambar contoh, dan solusi pengendalian."),
               unsafe_allow_html=True)

    st.markdown("### Penyakit yang dapat dikenali")
    st.caption("Bandingkan gambar contoh ini dengan daun padi Anda sebelum memilih gejala.")
    penyakit = db.daftar_penyakit()
    gejala = {g["kode_gejala"]: g["nama_gejala"] for g in db.daftar_gejala()}
    aturan = db.ambil_aturan()
    for awal in range(0, len(penyakit), 3):
        for kol, p in zip(st.columns(3), penyakit[awal:awal + 3]):
            uri = tp.gambar_uri(db.BASE / p["gambar"]) if p.get("gambar") else None
            kol.markdown(tp.kartu_penyakit(p, uri, _ciri(p["kode_penyakit"], gejala, aturan)),
                         unsafe_allow_html=True)
    st.caption("Contoh foto gejala penyakit padi sebagai referensi untuk membantu Anda mengenali kondisi tanaman.")
    tp.peringatan()
