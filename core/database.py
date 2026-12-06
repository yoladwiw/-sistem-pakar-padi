"""Akses data SQLite: skema, baca, dan tulis."""
import sqlite3
import uuid
from datetime import datetime
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
DB_PATH = BASE / "data" / "pakar_padi.db"
GAMBAR_DIR = BASE / "assets" / "gambar"

SKEMA = """
PRAGMA foreign_keys = ON;
CREATE TABLE IF NOT EXISTS penyakit (
    kode_penyakit TEXT PRIMARY KEY,
    nama_penyakit TEXT NOT NULL,
    jenis_patogen TEXT,
    penyebab TEXT,
    sumber TEXT,
    gambar TEXT,
    sumber_gambar TEXT
);
CREATE TABLE IF NOT EXISTS gejala (
    kode_gejala TEXT PRIMARY KEY,
    nama_gejala TEXT NOT NULL,
    sumber TEXT
);
CREATE TABLE IF NOT EXISTS aturan (
    kode_aturan TEXT PRIMARY KEY,
    kode_penyakit TEXT NOT NULL
        REFERENCES penyakit(kode_penyakit) ON DELETE CASCADE ON UPDATE CASCADE
);
CREATE TABLE IF NOT EXISTS detail_aturan (
    id_detail INTEGER PRIMARY KEY AUTOINCREMENT,
    kode_aturan TEXT NOT NULL
        REFERENCES aturan(kode_aturan) ON DELETE CASCADE ON UPDATE CASCADE,
    kode_gejala TEXT NOT NULL
        REFERENCES gejala(kode_gejala) ON DELETE CASCADE ON UPDATE CASCADE,
    UNIQUE (kode_aturan, kode_gejala)
);
CREATE TABLE IF NOT EXISTS solusi (
    id_solusi INTEGER PRIMARY KEY AUTOINCREMENT,
    kode_penyakit TEXT NOT NULL
        REFERENCES penyakit(kode_penyakit) ON DELETE CASCADE ON UPDATE CASCADE,
    no_urut INTEGER,
    pengendalian TEXT NOT NULL,
    sumber TEXT
);
CREATE TABLE IF NOT EXISTS riwayat_diagnosa (
    id_riwayat INTEGER PRIMARY KEY AUTOINCREMENT,
    kode_penyakit TEXT REFERENCES penyakit(kode_penyakit)
        ON DELETE SET NULL ON UPDATE CASCADE,
    id_sesi TEXT,
    tanggal TEXT,
    nama_pengguna TEXT,
    gejala_dipilih TEXT,
    rule_terpenuhi TEXT
);
"""


def koneksi(path=None):
    """Buka koneksi dan pastikan semua tabel ada (CREATE IF NOT EXISTS), sehingga file
    database yang terhapus atau masih kosong tidak menyebabkan 'no such table'."""
    tujuan = Path(str(path or DB_PATH))
    tujuan.parent.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(str(tujuan))
    con.row_factory = sqlite3.Row
    con.executescript(SKEMA)
    con.execute("PRAGMA foreign_keys = ON")
    return con


def buat_skema(path=None):
    koneksi(path).close()


def siapkan(path=None):
    """Pastikan skema ada dan isi data awal dari Excel SEKALI saja (ditandai user_version).
    Data yang dihapus admin tidak diisi ulang otomatis."""
    con = koneksi(path)
    sudah = con.execute("PRAGMA user_version").fetchone()[0] >= 1
    kosong = con.execute("SELECT COUNT(*) FROM penyakit").fetchone()[0] == 0
    con.close()
    if not sudah and kosong:
        from data.seed import isi_dari_excel
        isi_dari_excel(path)
    if not sudah:
        con = koneksi(path)
        con.execute("PRAGMA user_version = 1")
        con.commit()
        con.close()


def ambil(sql, params=(), path=None):
    con = koneksi(path)
    try:
        return [dict(r) for r in con.execute(sql, params).fetchall()]
    finally:
        con.close()


def jalankan(sql, params=(), path=None):
    """Jalankan satu perintah tulis. Return (berhasil, pesan_galat)."""
    con = koneksi(path)
    try:
        con.execute(sql, params)
        con.commit()
        return True, ""
    except sqlite3.IntegrityError as e:
        return False, f"Data tidak valid atau kode sudah dipakai ({e})"
    finally:
        con.close()


# ---------- baca ----------
def daftar_penyakit(path=None):
    return ambil("SELECT * FROM penyakit ORDER BY kode_penyakit", path=path)


def daftar_gejala(path=None):
    return ambil("SELECT * FROM gejala ORDER BY kode_gejala", path=path)


def ambil_gejala(path=None):
    return daftar_gejala(path)


def daftar_solusi(kode_penyakit=None, path=None):
    if kode_penyakit:
        return ambil("SELECT * FROM solusi WHERE kode_penyakit=? ORDER BY no_urut, id_solusi",
                     (kode_penyakit,), path)
    return ambil("SELECT * FROM solusi ORDER BY kode_penyakit, no_urut, id_solusi", path=path)


def ambil_aturan(path=None):
    """Aturan beserta premisnya: [{kode_aturan, kode_penyakit, premis:[...]}]."""
    rules = ambil("SELECT kode_aturan, kode_penyakit FROM aturan", path=path)
    detail = ambil("SELECT kode_aturan, kode_gejala FROM detail_aturan ORDER BY kode_gejala", path=path)
    peta = {r["kode_aturan"]: [] for r in rules}
    for d in detail:
        peta.setdefault(d["kode_aturan"], []).append(d["kode_gejala"])
    for r in rules:
        r["premis"] = peta.get(r["kode_aturan"], [])
    return sorted(rules, key=lambda r: (len(r["kode_aturan"]), r["kode_aturan"]))


def hitung(path=None):
    con = koneksi(path)
    try:
        return {t: con.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0]
                for t in ("penyakit", "gejala", "aturan", "solusi", "riwayat_diagnosa")}
    finally:
        con.close()


def daftar_riwayat(path=None):
    return ambil(
        """SELECT r.id_riwayat, r.tanggal, r.nama_pengguna, r.gejala_dipilih,
                  r.rule_terpenuhi, r.kode_penyakit,
                  COALESCE(p.nama_penyakit, 'Tidak teridentifikasi') AS hasil, r.id_sesi
           FROM riwayat_diagnosa r LEFT JOIN penyakit p USING (kode_penyakit)
           ORDER BY r.id_riwayat DESC""", path=path)


# ---------- tulis ----------
def simpan_riwayat(nama, gejala, hasil, path=None):
    """Satu baris per penyakit; satu baris kosong bila tidak teridentifikasi.
    Semua baris satu diagnosa memakai id_sesi yang sama."""
    sesi = uuid.uuid4().hex[:12]
    tanggal = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    daftar = ",".join(sorted(gejala))
    baris = ([(kp, sesi, tanggal, nama, daftar, ",".join(rs)) for kp, rs in hasil.items()]
             or [(None, sesi, tanggal, nama, daftar, "")])
    con = koneksi(path)
    con.executemany(
        "INSERT INTO riwayat_diagnosa (kode_penyakit,id_sesi,tanggal,nama_pengguna,"
        "gejala_dipilih,rule_terpenuhi) VALUES (?,?,?,?,?,?)", baris)
    con.commit()
    con.close()
    return sesi


def simpan_aturan(kode_aturan, kode_penyakit, premis, lama=None, path=None):
    """Tambah/ubah rule beserta premisnya dalam satu transaksi."""
    if not kode_aturan or not kode_penyakit or not premis:
        return False, "Kode rule, penyakit, dan minimal satu gejala premis wajib diisi."
    con = koneksi(path)
    try:
        if lama and lama != kode_aturan:
            con.execute("UPDATE aturan SET kode_aturan=? WHERE kode_aturan=?", (kode_aturan, lama))
        ada = con.execute("SELECT 1 FROM aturan WHERE kode_aturan=?", (kode_aturan,)).fetchone()
        if ada:
            con.execute("UPDATE aturan SET kode_penyakit=? WHERE kode_aturan=?", (kode_penyakit, kode_aturan))
        elif lama:
            return False, "Rule yang diubah tidak ditemukan."
        else:
            con.execute("INSERT INTO aturan VALUES (?,?)", (kode_aturan, kode_penyakit))
        con.execute("DELETE FROM detail_aturan WHERE kode_aturan=?", (kode_aturan,))
        con.executemany("INSERT INTO detail_aturan (kode_aturan,kode_gejala) VALUES (?,?)",
                        [(kode_aturan, g) for g in premis])
        con.commit()
        return True, ""
    except sqlite3.IntegrityError as e:
        con.rollback()
        return False, f"Data tidak valid ({e})"
    finally:
        con.close()
