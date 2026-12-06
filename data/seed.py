"""Impor data awal dari data/dataset.xlsx ke SQLite.

Jalankan manual:  python -m data.seed        (menimpa isi tabel pengetahuan)
"""
import re
from pathlib import Path

import openpyxl

from core import database as db

XLSX = Path(__file__).resolve().parent / "dataset.xlsx"
SUMBER_FOTO = "Foto asli (diunggah pengguna)"


def _baris(ws):
    """Lewati judul; header ada pada baris yang kolom pertamanya 'Kode'/'Rule'."""
    rows = list(ws.iter_rows(values_only=True))
    mulai = next(i for i, r in enumerate(rows) if r and r[0] in ("Kode", "Rule"))
    return [r for r in rows[mulai + 1:] if r and isinstance(r[0], str) and re.fullmatch(r"[PGR]\d+", r[0])]


def isi_dari_excel(path=None):
    wb = openpyxl.load_workbook(XLSX, data_only=True)
    db.buat_skema(path)
    con = db.koneksi(path)
    try:
        for t in ("riwayat_diagnosa", "solusi", "detail_aturan", "aturan", "gejala", "penyakit"):
            con.execute(f"DELETE FROM {t}")
        for k, nama, jenis, sebab, sumber in (r[:5] for r in _baris(wb["Penyakit"])):
            con.execute("INSERT INTO penyakit (kode_penyakit,nama_penyakit,jenis_patogen,penyebab,sumber,gambar,"
                        "sumber_gambar) VALUES (?,?,?,?,?,?,?)",
                        (k, nama, jenis, sebab, sumber, f"assets/gambar/{k}.jpg", SUMBER_FOTO))
        for k, nama, sumber in (r[:3] for r in _baris(wb["Gejala"])):
            con.execute("INSERT INTO gejala VALUES (?,?,?)", (k, nama, sumber))
        for r in _baris(wb["Aturan"]):
            kode, teks, penyakit = r[0], r[1], r[2]
            con.execute("INSERT INTO aturan VALUES (?,?)", (kode, penyakit))
            premis = re.findall(r"G\d+", teks.split("THEN")[0])
            con.executemany("INSERT INTO detail_aturan (kode_aturan,kode_gejala) VALUES (?,?)",
                            [(kode, g) for g in premis])
        for r in _baris(wb["Solusi"]):
            kode, _nama, no, isi, sumber = r[:5]
            con.execute("INSERT INTO solusi (kode_penyakit,no_urut,pengendalian,sumber) VALUES (?,?,?,?)",
                        (kode, no, isi, sumber))
        con.commit()
    finally:
        con.close()


if __name__ == "__main__":
    isi_dari_excel()
    print("Data awal berhasil diimpor:", db.hitung())
