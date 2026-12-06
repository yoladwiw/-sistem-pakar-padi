import streamlit as st

from core import database as db
from core import tampilan as tp
from core.forward_chaining import forward_chaining


def _dipilih():
    return [k[2:] for k, v in st.session_state.items() if k.startswith("g_") and v]


def _proses():
    pilih = _dipilih()
    if not pilih:
        st.session_state.tanpa_gejala = True
        return
    st.session_state.tanpa_gejala = False
    hasil = forward_chaining(pilih, db.ambil_aturan())
    # simpan riwayat lebih dulu, baru hasil ditampilkan
    db.simpan_riwayat(st.session_state.nama, pilih, hasil)
    st.session_state.hasil = {"gejala": sorted(pilih), "penyakit": hasil}
    st.session_state.menu_pengguna = "Hasil Diagnosa"


def _reset():
    for k in [k for k in st.session_state if k.startswith("g_")]:
        st.session_state[k] = False
    st.session_state.tanpa_gejala = False


def tampil():
    tp.hero("Pilih Gejala", "Amati daun padi Anda dengan teliti, lalu centang semua gejala yang terlihat. "
                            "Semakin lengkap gejalanya, semakin tepat hasilnya.", tag="Langkah 1 dari 2")
    gejala = db.daftar_gejala()
    nama = {g["kode_gejala"]: g["nama_gejala"] for g in gejala}
    n = len(_dipilih())
    st.progress(n / max(len(gejala), 1), text=f"{n} dari {len(gejala)} gejala dipilih")
    st.caption("Tips: pilih hanya gejala yang benar-benar terlihat. Semua gejala ditampilkan dalam satu daftar tanpa pengelompokan.")

    # Seluruh gejala ditampilkan langsung dalam satu daftar.
    with st.container(border=True):
        st.markdown("#### Daftar Gejala")
        for g in gejala:
            st.checkbox(
                f"**{g['kode_gejala']}**  {g['nama_gejala']}",
                key=f"g_{g['kode_gejala']}",
            )

    if n:
        with st.expander(f"Gejala yang Anda pilih ({n})"):
            for k in sorted(_dipilih()):
                st.write(f"- {k} - {nama.get(k, k)}")
    if st.session_state.get("tanpa_gejala"):
        st.warning("Pilih minimal satu gejala terlebih dahulu.")
    a, b, _ = st.columns([1.2, 1, 3])
    a.button("Diagnosa", type="primary", icon=":material/search:", on_click=_proses, use_container_width=True)
    b.button("Kosongkan", icon=":material/restart_alt:", on_click=_reset, use_container_width=True)
