"""Gaya visual (CSS), ikon SVG, dan potongan HTML bersama untuk semua halaman."""
import base64
import html
from pathlib import Path

import streamlit as st

# Ikon bergaya garis (24x24). Disematkan sebagai SVG supaya tidak butuh CDN.
IKON = {
    "daun": '<path d="M11 20A7 7 0 0 1 9.8 6.1C15.5 5 17 4.48 19 2c1 2 2 4.18 2 8 0 5.5-4.78 10-10 10Z"/><path d="M2 21c0-3 1.85-5.36 5.08-6C9.5 14.52 12 13 13 12"/>',
    "cari": '<circle cx="11" cy="11" r="8"/><path d="m21 21-4.3-4.3"/>',
    "centang": '<path d="M22 11.08V12a10 10 0 1 1-5.93-9.14"/><path d="m9 11 3 3L22 4"/>',
    "buku": '<path d="M2 3h6a4 4 0 0 1 4 4v14a3 3 0 0 0-3-3H2z"/><path d="M22 3h-6a4 4 0 0 0-4 4v14a3 3 0 0 1 3-3h7z"/>',
    "awas": '<path d="m21.73 18-8-14a2 2 0 0 0-3.48 0l-8 14A2 2 0 0 0 4 21h16a2 2 0 0 0 1.73-3"/><path d="M12 9v4M12 17h.01"/>',
    "pengguna": '<path d="M19 21v-2a4 4 0 0 0-4-4H9a4 4 0 0 0-4 4v2"/><circle cx="12" cy="7" r="4"/>',
    "keluar": '<path d="M9 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h4"/><path d="m16 17 5-5-5-5M21 12H9"/>',
    "papan": '<path d="M16 4h2a2 2 0 0 1 2 2v14a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2V6a2 2 0 0 1 2-2h2"/><rect x="8" y="2" width="8" height="4" rx="1"/><path d="m9 14 2 2 4-4"/>',
    "obat": '<path d="m10.5 20.5-7-7a4.95 4.95 0 1 1 7-7l7 7a4.95 4.95 0 1 1-7 7Z"/><path d="m8.5 8.5 7 7"/>',
    "grafik": '<path d="M18 20V10M12 20V4M6 20v-6"/>',
    "perisai": '<path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/>',
    "gambar": '<rect x="3" y="3" width="18" height="18" rx="2"/><circle cx="9" cy="9" r="2"/><path d="m21 15-3.1-3.1a2 2 0 0 0-2.8 0L6 21"/>',
    "jam": '<circle cx="12" cy="12" r="10"/><path d="M12 6v6l4 2"/>',
    "kunci": '<rect x="3" y="11" width="18" height="11" rx="2"/><path d="M7 11V7a5 5 0 0 1 10 0v4"/>',
}

CSS = """
<style>
#MainMenu, footer {visibility: hidden;}
header[data-testid="stHeader"] {background: transparent;}
.stApp {background: radial-gradient(1200px 500px at 85% -10%, #E3F1D6 0%, rgba(255,255,255,0) 60%), #FBFDF8;}
.block-container {padding-top: 1rem; max-width: 1120px;}
h1, h2, h3, h4 {letter-spacing: -.01em; color: #17381C;}
.ikon {width: 1.15em; height: 1.15em; vertical-align: -.2em; stroke: currentColor; fill: none;
       stroke-width: 2; stroke-linecap: round; stroke-linejoin: round;}

/* navbar */
.navbar {display: flex; align-items: center; justify-content: space-between; background: #fff;
         border: 1px solid #E3ECD9; border-radius: 16px; padding: 10px 18px; margin-bottom: 18px;
         box-shadow: 0 2px 10px rgba(30,80,40,.06);}
.navbar .merek {display: flex; align-items: center; gap: 10px; font-weight: 800; color: #1B5E20; font-size: 1.08rem;}
.logo {width: 38px; height: 38px; border-radius: 11px; display: grid; place-items: center; color: #fff;
       background: linear-gradient(135deg, #2E7D32, #8BC34A);}
.logo .ikon {width: 22px; height: 22px;}
.navbar small {display: block; font-weight: 500; color: #6B7F6F; font-size: .72rem; margin-top: -2px;}
.peran {display: inline-flex; align-items: center; gap: 6px; background: #E8F5E9; color: #1B5E20;
        border: 1px solid #C8E6C9; border-radius: 999px; padding: 5px 12px; font-size: .84rem; font-weight: 600;}

/* hero */
.hero {position: relative; overflow: hidden; background: linear-gradient(120deg, #14501C 0%, #2E7D32 55%, #7CB342 100%);
       color: #fff; border-radius: 22px; padding: 30px 34px; margin-bottom: 22px;
       box-shadow: 0 10px 30px rgba(30,100,40,.25);}
.hero h1 {color: #fff; font-size: 2rem; margin: 0 0 8px 0; padding: 0; line-height: 1.2;}
.hero p {color: #E8F5E9; margin: 0; font-size: 1.04rem; max-width: 640px;}
.hero .hiasan {position: absolute; right: -30px; top: -30px; width: 260px; height: 260px; opacity: .14;
               stroke: #fff; fill: none; stroke-width: 1.2;}
.hero .tag {display: inline-flex; align-items: center; gap: 6px; background: rgba(255,255,255,.18);
            border-radius: 999px; padding: 4px 12px; font-size: .8rem; margin-bottom: 12px;}

/* kartu umum */
.stat {display: flex; align-items: center; gap: 14px; background: #fff; border: 1px solid #E3ECD9;
       border-radius: 16px; padding: 16px 18px; box-shadow: 0 2px 10px rgba(30,80,40,.05);}
.stat .lingkar {width: 46px; height: 46px; border-radius: 14px; display: grid; place-items: center;
                background: #E8F5E9; color: #2E7D32;}
.stat .lingkar .ikon {width: 24px; height: 24px;}
.stat b {display: block; font-size: 1.5rem; color: #17381C; line-height: 1.1;}
.stat span {color: #6B7F6F; font-size: .85rem;}
.langkah {background: #fff; border: 1px solid #E3ECD9; border-radius: 16px; padding: 18px; height: 100%;
          box-shadow: 0 2px 10px rgba(30,80,40,.05);}
.langkah .lingkar {width: 44px; height: 44px; border-radius: 50%; display: grid; place-items: center;
                   background: linear-gradient(135deg, #2E7D32, #66BB6A); color: #fff; margin-bottom: 10px;}
.langkah .lingkar .ikon {width: 22px; height: 22px;}
.langkah b {display: block; margin-bottom: 4px; font-size: 1.02rem; color: #17381C;}
.langkah span {color: #4A5E4E; font-size: .92rem;}
.langkah .no {float: right; color: #C8E0BC; font-weight: 800; font-size: 1.6rem;}

/* kartu penyakit */
.kp {background: #fff; border: 1px solid #E3ECD9; border-radius: 18px; overflow: hidden; margin-bottom: 18px;
     box-shadow: 0 2px 10px rgba(30,80,40,.06); transition: transform .15s, box-shadow .15s;}
.kp:hover {transform: translateY(-3px); box-shadow: 0 10px 24px rgba(30,80,40,.14);}
.kp .foto {position: relative; aspect-ratio: 16/10; background: #E9F1E0;}
.kp .foto img {width: 100%; height: 100%; object-fit: cover; display: block;}
.kp .foto .kosong {height: 100%; display: grid; place-items: center; color: #7A8F7E; font-size: .9rem;}
.kp .foto .kode {position: absolute; left: 10px; top: 10px; background: rgba(255,255,255,.92); color: #1B5E20;
                 font-weight: 700; font-size: .75rem; padding: 3px 10px; border-radius: 999px;}
.kp .isi {padding: 14px 16px 16px;}
.kp .isi b {font-size: 1.04rem; color: #17381C; display: block; margin-bottom: 6px;}
.kp .isi small {color: #5D6F61; display: block; margin-top: 6px; line-height: 1.4;}

/* lencana */
.lencana {display: inline-block; padding: 2px 10px; border-radius: 999px; font-size: .76rem; font-weight: 600;
          margin: 0 6px 6px 0; background: #E8F5E9; color: #1B5E20; border: 1px solid #C8E6C9;}
.lencana.kuning {background: #FFF8E1; color: #8D6E00; border-color: #FFE082;}
.lencana.biru {background: #E8F0FE; color: #1A4FA0; border-color: #C5D6F8;}
.judul-penyakit {font-size: 1.5rem; font-weight: 800; color: #1B5E20; margin: 0 0 8px 0;}
.ringkas {border-radius: 16px; padding: 16px 20px; margin: 4px 0 18px 0; font-size: 1.02rem;}
.ringkas.ok {background: #E8F5E9; border: 1px solid #A5D6A7;}
.ringkas.tidak {background: #FFF8E1; border: 1px solid #FFE082;}
.bingkai-foto {border-radius: 16px; overflow: hidden; border: 1px solid #E3ECD9;}
.bingkai-foto img {width: 100%; display: block;}
.cap-foto {color: #6B7F6F; font-size: .8rem; margin-top: 6px;}

/* solusi */
.solusi {display: flex; gap: 12px; align-items: flex-start; background: #FAFCF7; border: 1px solid #E3ECD9;
         border-radius: 12px; padding: 12px 14px; margin-bottom: 8px;}
.solusi .no {flex: 0 0 30px; height: 30px; line-height: 30px; text-align: center; border-radius: 50%;
             background: #2E7D32; color: #fff; font-weight: 700; font-size: .9rem;}
.solusi .isi {flex: 1;} .solusi small {color: #6B7F6F;}
.peringatan {display: flex; gap: 12px; background: #FFF4E5; border-left: 5px solid #F59E0B; border-radius: 10px;
             padding: 12px 16px; color: #5C3B00; font-size: .9rem; margin-top: 10px;}
.peringatan .ikon {flex: 0 0 22px; width: 22px; height: 22px; color: #D97706;}
.rule {font-family: ui-monospace, Menlo, Consolas, monospace; background: #F4F6F2; border-radius: 8px;
       padding: 8px 12px; margin: 4px 0; font-size: .9rem;}
.fitur {display: flex; gap: 12px; margin: 0 0 14px 0;}
.fitur .lingkar {flex: 0 0 38px; height: 38px; border-radius: 12px; display: grid; place-items: center;
                 background: #E8F5E9; color: #2E7D32;}
.fitur b {display: block; color: #17381C;} .fitur span {color: #5D6F61; font-size: .9rem;}
.kaki {text-align: center; color: #7A8F7E; font-size: .82rem; margin-top: 34px; padding-top: 16px;
       border-top: 1px solid #E3ECD9;}

/* komponen Streamlit */
[data-testid="stSidebar"] {background: #F3F8EE; border-right: 1px solid #DCE8D2;}
[data-testid="stVerticalBlockBorderWrapper"]:has(> div > [data-testid="stTabs"]) {border-radius: 20px;
    box-shadow: 0 10px 30px rgba(30,80,40,.12); border-color: #DCE8D2; background: #fff;}
div[data-testid="stCheckbox"] {background: #fff; border: 1px solid #E3ECD9; border-radius: 12px;
    padding: 10px 14px; margin-bottom: 8px; transition: all .12s;}
div[data-testid="stCheckbox"]:hover {border-color: #81C784; box-shadow: 0 2px 8px rgba(30,80,40,.1);}
div[data-testid="stCheckbox"]:has(input:checked) {background: #E8F5E9; border-color: #43A047;}
.stButton > button[kind="primary"], .stFormSubmitButton > button[kind="primary"] {border-radius: 12px;
    font-weight: 700; padding: .55rem 1.2rem; background: linear-gradient(135deg, #2E7D32, #43A047); border: 0;}
.stButton > button, .stFormSubmitButton > button {border-radius: 12px;}
.stTabs [data-baseweb="tab"] {font-weight: 600;}
[data-testid="stExpander"] {border-radius: 14px; border-color: #E3ECD9; background: #fff;}
</style>
"""


def suntik_css():
    st.markdown(CSS, unsafe_allow_html=True)


def e(teks):
    return html.escape(str(teks or ""))


def ikon(nama, kelas="ikon"):
    return f'<svg class="{kelas}" viewBox="0 0 24 24" aria-hidden="true">{IKON[nama]}</svg>'


@st.cache_data(show_spinner=False)
def _uri(path, mtime):
    ext = Path(path).suffix.lower().lstrip(".")
    mime = "jpeg" if ext in ("jpg", "jpeg") else ext
    return f"data:image/{mime};base64," + base64.b64encode(Path(path).read_bytes()).decode()


def gambar_uri(path):
    """Data-URI gambar agar bisa disematkan di kartu HTML. None bila berkas tidak ada."""
    p = Path(path) if path else None
    if p and p.is_file():
        return _uri(str(p), p.stat().st_mtime)
    return None


def navbar(peran_teks, ikon_peran="pengguna"):
    st.markdown(
        f"<div class='navbar'><div class='merek'><div class='logo'>{ikon('daun')}</div>"
        f"<div>Pakar Daun Padi<small>Sistem pakar forward chaining</small></div></div>"
        f"<div class='peran'>{ikon(ikon_peran)} {e(peran_teks)}</div></div>", unsafe_allow_html=True)


def hero(judul, teks, tag=None):
    hiasan = ('<svg class="hiasan" viewBox="0 0 24 24">' + IKON["daun"] + "</svg>")
    t = f"<div class='tag'>{ikon('daun')} {e(tag)}</div><br>" if tag else ""
    st.markdown(f"<div class='hero'>{hiasan}{t}<h1>{e(judul)}</h1><p>{e(teks)}</p></div>",
                unsafe_allow_html=True)


def stat(nama_ikon, angka, label):
    return (f"<div class='stat'><div class='lingkar'>{ikon(nama_ikon)}</div>"
            f"<div><b>{e(angka)}</b><span>{e(label)}</span></div></div>")


def lencana(teks, jenis=""):
    return f"<span class='lencana {jenis}'>{e(teks)}</span>"


def langkah(no, nama_ikon, judul, isi):
    return (f"<div class='langkah'><span class='no'>{no}</span><div class='lingkar'>{ikon(nama_ikon)}</div>"
            f"<b>{e(judul)}</b><span>{e(isi)}</span></div>")


def fitur(nama_ikon, judul, isi):
    return (f"<div class='fitur'><div class='lingkar'>{ikon(nama_ikon)}</div>"
            f"<div><b>{e(judul)}</b><span>{e(isi)}</span></div></div>")


def kartu_penyakit(p, uri, ciri):
    foto = (f"<img src='{uri}' alt='{e(p['nama_penyakit'])}'>" if uri
            else "<div class='kosong'>Gambar belum tersedia</div>")
    ket = f"<small>Ciri utama: {e('; '.join(ciri[:3]))}</small>" if ciri else ""
    return (f"<div class='kp'><div class='foto'>{foto}<span class='kode'>{e(p['kode_penyakit'])}</span></div>"
            f"<div class='isi'><b>{e(p['nama_penyakit'])}</b>"
            f"{lencana(p['jenis_patogen'] or 'Penyebab belum dicatat', 'biru')}{ket}</div></div>")


def solusi_item(no, teks):
    return (f"<div class='solusi'><div class='no'>{e(no)}</div>"
            f"<div class='isi'>{e(teks)}</div></div>")


def peringatan():
    st.markdown(f"<div class='peringatan'>{ikon('awas')}<div><b>Perlu diingat:</b> hasil ini adalah dugaan awal "
                "berdasarkan literatur, bukan pengganti pemeriksaan langsung. Bila gejala berat atau meluas, "
                "hubungi penyuluh pertanian atau petugas pengamat hama dan penyakit setempat. "
                "Ikuti anjuran dosis pada label pestisida.</div></div>", unsafe_allow_html=True)


def kaki():
    st.markdown("<div class='kaki'>Sistem Pakar Diagnosa Penyakit Daun Padi · metode forward chaining · "
                "basis pengetahuan dari studi literatur</div>", unsafe_allow_html=True)
