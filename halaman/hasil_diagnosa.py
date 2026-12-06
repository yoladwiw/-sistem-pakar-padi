import streamlit as st

from core import database as db
from core import tampilan as tp


def _ke_pilih_gejala():
    st.session_state.menu_pengguna = "Pilih Gejala"


def _hampir(pilih, aturan, penyakit):
    """Rule yang sebagian premisnya cocok, untuk saran saat hasil kosong."""
    hasil = []
    for r in aturan:
        cocok = set(r["premis"]) & set(pilih)
        if cocok:
            hasil.append((r, sorted(cocok), sorted(set(r["premis"]) - set(pilih))))
    hasil.sort(key=lambda x: (len(x[2]), x[0]["kode_aturan"]))
    return hasil[:3]


def tampil():
    tp.hero("Hasil Diagnosa", "Berikut penyakit yang cocok dengan gejala Anda, lengkap dengan gambar contoh "
                              "dan cara mengendalikannya.", tag="Langkah 2 dari 2")
    h = st.session_state.get("hasil")
    if not h:
        st.info("Belum ada diagnosa. Pilih gejala terlebih dahulu.")
        st.button("Ke Pilih Gejala", on_click=_ke_pilih_gejala, type="primary", icon=":material/checklist:")
        return

    gejala = {g["kode_gejala"]: g["nama_gejala"] for g in db.daftar_gejala()}
    aturan = db.ambil_aturan()
    penyakit = {p["kode_penyakit"]: p for p in db.daftar_penyakit()}
    pilih = h["gejala"]

    with st.expander(f"Gejala yang Anda pilih ({len(pilih)})"):
        for k in pilih:
            st.write(f"- {k} - {gejala.get(k, k)}")

    if not h["penyakit"]:
        st.markdown("<div class='ringkas tidak'><b>Tidak teridentifikasi.</b> Gejala yang Anda pilih belum "
                    "memenuhi satu pun rule, jadi sistem tidak ingin menebak.</div>", unsafe_allow_html=True)
        saran = _hampir(pilih, aturan, penyakit)
        if saran:
            st.markdown("**Yang bisa dicoba:** periksa lagi daun padi Anda untuk gejala berikut, "
                        "lalu diagnosa ulang.")
            for r, cocok, kurang in saran:
                p = penyakit.get(r["kode_penyakit"], {})
                with st.container(border=True):
                    st.markdown(f"**{p.get('nama_penyakit', r['kode_penyakit'])}** hampir cocok "
                                f"({len(cocok)} dari {len(r['premis'])} gejala).")
                    st.caption("Sudah cocok: " + "; ".join(gejala.get(g, g) for g in cocok))
                    st.write("Belum dipilih: " + "; ".join(f"{g} - {gejala.get(g, g)}" for g in kurang))
    else:
        jumlah = len(h["penyakit"])
        nama = ", ".join(penyakit[k]["nama_penyakit"] for k in h["penyakit"] if k in penyakit)
        st.markdown(f"<div class='ringkas ok'><b>{jumlah} penyakit teridentifikasi:</b> {tp.e(nama)}."
                    f"{' Jika ada lebih dari satu, periksa gambar masing-masing untuk membedakannya.' if jumlah > 1 else ''}"
                    "</div>", unsafe_allow_html=True)

        for kode, rules in h["penyakit"].items():
            p = penyakit.get(kode)
            if not p:
                continue
            with st.container(border=True):
                kiri, kanan = st.columns([1, 1.25])
                with kiri:
                    uri = tp.gambar_uri(db.BASE / p["gambar"]) if p.get("gambar") else None
                    if uri:
                        st.markdown(f"<div class='bingkai-foto'><img src='{uri}' alt='{tp.e(p['nama_penyakit'])}'></div>",
                                    unsafe_allow_html=True)
                    else:
                        st.info("Gambar belum tersedia")
                with kanan:
                    st.markdown(f"<div class='judul-penyakit'>{tp.e(p['nama_penyakit'])}</div>",
                                unsafe_allow_html=True)
                    st.markdown(tp.lencana(p["jenis_patogen"] or "-", "biru")
                                + tp.lencana(f"Kode {kode}") + tp.lencana(f"Rule {', '.join(rules)}", "kuning"),
                                unsafe_allow_html=True)
                    st.write(f"**Penyebab:** {p['penyebab']}")
                    premis = sorted({g for r in aturan if r["kode_aturan"] in rules for g in r["premis"]})
                    st.markdown("**Gejala Anda yang cocok:**")
                    for g in premis:
                        st.write(f"✅ {gejala.get(g, g)}")

                t1, t2, t3 = st.tabs(["Solusi pengendalian", "Ciri lain penyakit ini", "Mengapa hasil ini?"])
                with t1:
                    daftar = db.daftar_solusi(kode)
                    if not daftar:
                        st.info("Solusi belum tersedia untuk penyakit ini.")
                    st.markdown("".join(tp.solusi_item(s["no_urut"], s["pengendalian"])
                                        for s in daftar), unsafe_allow_html=True)
                with t2:
                    st.caption("Gejala lain yang tercatat untuk penyakit ini. Bila Anda melihatnya juga, "
                               "keyakinan terhadap hasil bertambah.")
                    semua = sorted({g for r in aturan if r["kode_penyakit"] == kode for g in r["premis"]})
                    for g in semua:
                        st.write(("✅ " if g in pilih else "▫️ ") + gejala.get(g, g))
                with t3:
                    st.write("Sistem menjalankan forward chaining: sebuah rule terpenuhi bila **semua** "
                             "gejala premisnya Anda pilih.")
                    for r in aturan:
                        if r["kode_aturan"] in rules:
                            st.markdown(f"<div class='rule'>{r['kode_aturan']}: IF "
                                        f"{' AND '.join(r['premis'])} THEN {kode}</div>", unsafe_allow_html=True)
    tp.peringatan()
    st.write("")
    st.button("Diagnosa Lagi", type="primary", icon=":material/refresh:", on_click=_ke_pilih_gejala)
