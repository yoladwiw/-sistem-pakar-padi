"""Halaman admin. Hanya dipanggil dari app.py setelah login berhasil."""
import re
from pathlib import Path

import pandas as pd
import streamlit as st

from core import database as db
from core import tampilan as tp

BARU = "(tambah baru)"
EKSTENSI = {"jpg", "jpeg", "png"}
BATAS_MB = 2


def _guard():
    if st.session_state.get("peran") != "admin":
        st.error("Akses ditolak.")
        st.stop()


def _hasil(ok, pesan, sukses):
    (st.success if ok else st.error)(sukses if ok else pesan)


def _kode_valid(kode, awalan):
    return bool(re.fullmatch(rf"{awalan}\d{{1,3}}", kode or ""))


# ---------------------------------------------------------------- dashboard
def dashboard():
    _guard()
    st.title("Dashboard")
    n = db.hitung()
    cols = st.columns(5)
    for c, (label, kunci, ik) in zip(cols, [("Penyakit", "penyakit", "daun"), ("Gejala", "gejala", "cari"),
                                            ("Rule", "aturan", "papan"), ("Solusi", "solusi", "obat"),
                                            ("Diagnosa", "riwayat_diagnosa", "grafik")]):
        c.markdown(tp.stat(ik, n[kunci], label), unsafe_allow_html=True)
    st.subheader("Riwayat terbaru")
    r = db.daftar_riwayat()[:5]
    if r:
        st.dataframe(pd.DataFrame(r)[["tanggal", "nama_pengguna", "gejala_dipilih", "hasil"]],
                     hide_index=True, use_container_width=True)
    else:
        st.info("Belum ada diagnosa.")


# ------------------------------------------------------------------ penyakit
def _simpan_gambar(kode, berkas, sumber):
    ext = berkas.name.rsplit(".", 1)[-1].lower()
    if ext not in EKSTENSI:
        return False, "Berkas harus JPG atau PNG."
    data = berkas.getvalue()
    if len(data) > BATAS_MB * 1024 * 1024:
        return False, f"Ukuran berkas maksimal {BATAS_MB} MB."
    if not sumber.strip():
        return False, "Sumber foto wajib diisi."
    db.GAMBAR_DIR.mkdir(parents=True, exist_ok=True)
    for lama in db.GAMBAR_DIR.glob(f"{kode}.*"):
        lama.unlink()
    (db.GAMBAR_DIR / f"{kode}.{ext}").write_bytes(data)
    return db.jalankan("UPDATE penyakit SET gambar=?, sumber_gambar=? WHERE kode_penyakit=?",
                       (f"assets/gambar/{kode}.{ext}", sumber.strip(), kode))


def data_penyakit():
    _guard()
    st.title("Data Penyakit")
    data = db.daftar_penyakit()
    st.dataframe(pd.DataFrame(data)[["kode_penyakit", "nama_penyakit", "jenis_patogen", "penyebab",
                                     "gambar"]] if data else pd.DataFrame(),
                 hide_index=True, use_container_width=True)

    st.subheader("Tambah atau ubah penyakit")
    peta = {p["kode_penyakit"]: p for p in data}
    pilih = st.selectbox("Pilih data", [BARU] + list(peta), key="pil_penyakit")
    p = peta.get(pilih, {})
    with st.form(f"form_penyakit_{pilih}"):
        kode = st.text_input("Kode penyakit (mis. P06)", value=p.get("kode_penyakit", ""),
                             disabled=bool(p))
        nama = st.text_input("Nama penyakit", value=p.get("nama_penyakit", ""))
        jenis = st.text_input("Jenis patogen", value=p.get("jenis_patogen") or "")
        sebab = st.text_input("Penyebab", value=p.get("penyebab") or "")
        sumber = st.text_input("Sumber pustaka", value=p.get("sumber") or "")
        simpan = st.form_submit_button("Simpan", type="primary")
    if simpan:
        if not nama.strip():
            st.error("Nama penyakit wajib diisi.")
        elif p:
            _hasil(*db.jalankan("UPDATE penyakit SET nama_penyakit=?,jenis_patogen=?,penyebab=?,sumber=? "
                                "WHERE kode_penyakit=?", (nama.strip(), jenis, sebab, sumber, kode)),
                   "Data penyakit diperbarui.")
        elif not _kode_valid(kode, "P"):
            st.error("Kode harus berbentuk P diikuti angka, mis. P06.")
        else:
            _hasil(*db.jalankan("INSERT INTO penyakit (kode_penyakit,nama_penyakit,jenis_patogen,penyebab,"
                                "sumber,gambar) VALUES (?,?,?,?,?,?)",
                                (kode, nama.strip(), jenis, sebab, sumber, f"assets/gambar/{kode}.jpg")),
                   "Penyakit ditambahkan.")

    if p:
        st.subheader(f"Gambar penyakit {pilih}")
        berkas_ada = db.BASE / p["gambar"] if p.get("gambar") else None
        if berkas_ada and berkas_ada.is_file():
            st.image(str(berkas_ada), width=240, caption=p.get("sumber_gambar") or "")
        else:
            st.info("Gambar belum tersedia.")
        with st.form(f"form_gambar_{pilih}"):
            unggah = st.file_uploader("Pilih berkas JPG atau PNG (maks. 2 MB)", type=list(EKSTENSI))
            sumber_foto = st.text_input("Sumber foto", value=p.get("sumber_gambar") or "")
            kirim = st.form_submit_button("Unggah gambar")
        if kirim:
            if unggah is None:
                st.error("Pilih berkas terlebih dahulu.")
            else:
                _hasil(*_simpan_gambar(pilih, unggah, sumber_foto), "Gambar penyakit diperbarui.")
        st.subheader("Hapus penyakit")
        st.caption("Menghapus penyakit juga menghapus rule dan solusinya. Riwayat tetap ada "
                   "sebagai 'Tidak teridentifikasi'.")
        yakin = st.checkbox(f"Saya yakin menghapus {pilih}", key=f"yakin_p_{pilih}")
        if st.button("Hapus penyakit", disabled=not yakin):
            ok, pesan = db.jalankan("DELETE FROM penyakit WHERE kode_penyakit=?", (pilih,))
            for f in db.GAMBAR_DIR.glob(f"{pilih}.*"):
                f.unlink()
            _hasil(ok, pesan, "Penyakit dihapus.")
            st.session_state.pop("pil_penyakit", None)
            st.rerun()


# -------------------------------------------------------------------- gejala
def data_gejala():
    _guard()
    st.title("Data Gejala")
    data = db.daftar_gejala()
    st.dataframe(pd.DataFrame(data) if data else pd.DataFrame(), hide_index=True, use_container_width=True)
    peta = {g["kode_gejala"]: g for g in data}
    pilih = st.selectbox("Pilih data", [BARU] + list(peta), key="pil_gejala")
    g = peta.get(pilih, {})
    with st.form(f"form_gejala_{pilih}"):
        kode = st.text_input("Kode gejala (mis. G17)", value=g.get("kode_gejala", ""), disabled=bool(g))
        nama = st.text_area("Nama gejala", value=g.get("nama_gejala", ""))
        sumber = st.text_input("Sumber pustaka", value=g.get("sumber") or "")
        simpan = st.form_submit_button("Simpan", type="primary")
    if simpan:
        if not nama.strip():
            st.error("Nama gejala wajib diisi.")
        elif g:
            _hasil(*db.jalankan("UPDATE gejala SET nama_gejala=?,sumber=? WHERE kode_gejala=?",
                                (nama.strip(), sumber, kode)), "Gejala diperbarui.")
        elif not _kode_valid(kode, "G"):
            st.error("Kode harus berbentuk G diikuti angka, mis. G17.")
        else:
            _hasil(*db.jalankan("INSERT INTO gejala VALUES (?,?,?)", (kode, nama.strip(), sumber)),
                   "Gejala ditambahkan.")
    if g:
        st.caption("Menghapus gejala juga menghapusnya dari premis rule. "
                   "Rule yang kehilangan semua premis tidak akan pernah terpenuhi.")
        yakin = st.checkbox(f"Saya yakin menghapus {pilih}", key=f"yakin_g_{pilih}")
        if st.button("Hapus gejala", disabled=not yakin):
            ok, pesan = db.jalankan("DELETE FROM gejala WHERE kode_gejala=?", (pilih,))
            _hasil(ok, pesan, "Gejala dihapus.")
            st.session_state.pop("pil_gejala", None)
            st.rerun()


# ---------------------------------------------------------------------- rule
def data_rule():
    _guard()
    st.title("Data Rule")
    rules = db.ambil_aturan()
    tabel = [{"Rule": r["kode_aturan"], "Premis gejala": ", ".join(r["premis"]), "Penyakit": r["kode_penyakit"]}
             for r in rules]
    st.dataframe(pd.DataFrame(tabel) if tabel else pd.DataFrame(), hide_index=True, use_container_width=True)

    penyakit = {p["kode_penyakit"]: p["nama_penyakit"] for p in db.daftar_penyakit()}
    gejala = {g["kode_gejala"]: g["nama_gejala"] for g in db.daftar_gejala()}
    peta = {r["kode_aturan"]: r for r in rules}
    st.subheader("Tambah atau ubah rule")
    pilih = st.selectbox("Pilih data", [BARU] + list(peta), key="pil_rule")
    r = peta.get(pilih, {})
    with st.form(f"form_rule_{pilih}"):
        kode = st.text_input("Kode rule (mis. R9)", value=r.get("kode_aturan", ""))
        kp = st.selectbox("Penyakit (kesimpulan)", list(penyakit),
                          index=list(penyakit).index(r["kode_penyakit"]) if r and r["kode_penyakit"] in penyakit else 0,
                          format_func=lambda k: f"{k} - {penyakit[k]}")
        premis = st.multiselect("Gejala premis (pilih lebih dari satu)", list(gejala),
                                default=[x for x in r.get("premis", []) if x in gejala],
                                format_func=lambda k: f"{k} - {gejala[k]}")
        simpan = st.form_submit_button("Simpan", type="primary")
    if simpan:
        if not _kode_valid(kode, "R"):
            st.error("Kode harus berbentuk R diikuti angka, mis. R9.")
        else:
            _hasil(*db.simpan_aturan(kode, kp, premis, lama=pilih if r else None), "Rule disimpan.")
    if r:
        yakin = st.checkbox(f"Saya yakin menghapus {pilih}", key=f"yakin_r_{pilih}")
        if st.button("Hapus rule", disabled=not yakin):
            ok, pesan = db.jalankan("DELETE FROM aturan WHERE kode_aturan=?", (pilih,))
            _hasil(ok, pesan, "Rule dihapus.")
            st.session_state.pop("pil_rule", None)
            st.rerun()


# -------------------------------------------------------------------- solusi
def data_solusi():
    _guard()
    st.title("Data Solusi")
    penyakit = {p["kode_penyakit"]: p["nama_penyakit"] for p in db.daftar_penyakit()}
    if not penyakit:
        st.info("Tambahkan penyakit terlebih dahulu.")
        return
    kp = st.selectbox("Penyakit", list(penyakit), format_func=lambda k: f"{k} - {penyakit[k]}")
    data = db.daftar_solusi(kp)
    st.dataframe(pd.DataFrame(data)[["id_solusi", "no_urut", "pengendalian", "sumber"]] if data
                 else pd.DataFrame(), hide_index=True, use_container_width=True)
    peta = {s["id_solusi"]: s for s in data}
    pilih = st.selectbox("Pilih data", [BARU] + list(peta), key=f"pil_solusi_{kp}",
                         format_func=lambda k: k if k == BARU else f"No. {peta[k]['no_urut']} (id {k})")
    s = peta.get(pilih, {})
    with st.form(f"form_solusi_{kp}_{pilih}"):
        no = st.number_input("Nomor urut", min_value=1, step=1, value=int(s.get("no_urut") or len(data) + 1))
        isi = st.text_area("Pengendalian", value=s.get("pengendalian", ""))
        sumber = st.text_input("Sumber pustaka", value=s.get("sumber") or "")
        simpan = st.form_submit_button("Simpan", type="primary")
    if simpan:
        if not isi.strip():
            st.error("Isi pengendalian wajib diisi.")
        elif s:
            _hasil(*db.jalankan("UPDATE solusi SET no_urut=?,pengendalian=?,sumber=? WHERE id_solusi=?",
                                (int(no), isi.strip(), sumber, pilih)), "Solusi diperbarui.")
        else:
            _hasil(*db.jalankan("INSERT INTO solusi (kode_penyakit,no_urut,pengendalian,sumber) VALUES (?,?,?,?)",
                                (kp, int(no), isi.strip(), sumber)), "Solusi ditambahkan.")
    if s:
        yakin = st.checkbox("Saya yakin menghapus solusi ini", key=f"yakin_s_{pilih}")
        if st.button("Hapus solusi", disabled=not yakin):
            ok, pesan = db.jalankan("DELETE FROM solusi WHERE id_solusi=?", (pilih,))
            _hasil(ok, pesan, "Solusi dihapus.")
            st.session_state.pop(f"pil_solusi_{kp}", None)
            st.rerun()


# ------------------------------------------------------------------- riwayat
def riwayat():
    _guard()
    st.title("Riwayat Diagnosa")
    data = db.daftar_riwayat()
    if not data:
        st.info("Belum ada diagnosa.")
        return
    df = pd.DataFrame(data)[["tanggal", "nama_pengguna", "gejala_dipilih", "rule_terpenuhi", "hasil", "id_sesi"]]
    st.dataframe(df, hide_index=True, use_container_width=True)
    st.download_button("Unduh CSV", df.to_csv(index=False).encode("utf-8-sig"),
                       file_name="riwayat_diagnosa.csv", mime="text/csv")
