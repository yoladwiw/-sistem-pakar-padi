"""Uji 11 kasus (TC01-TC11) dari Bab III plus database.
Jalankan dari folder proyek:  python tests/test_forward_chaining.py
"""
import os
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from core import database as db
from core.forward_chaining import forward_chaining

DB = os.path.join(tempfile.mkdtemp(), "uji.db")
db.siapkan(DB)
aturan = db.ambil_aturan(DB)

KASUS = [
    ("TC01", ["G01", "G02"], {"P01"}), ("TC02", ["G01", "G03"], {"P01"}),
    ("TC03", ["G04", "G05", "G06"], {"P02"}), ("TC04", ["G07"], {"P02"}),
    ("TC05", ["G08", "G10", "G11"], {"P03"}), ("TC06", ["G08", "G09", "G12"], {"P03"}),
    ("TC07", ["G13", "G14"], {"P04"}), ("TC08", ["G15", "G16"], {"P05"}),
    ("TC09", ["G04", "G05", "G06", "G10"], {"P02"}),
    ("TC10", ["G01"], set()), ("TC11", ["G15"], set()),
]
ok = 0
for kode, gejala, harapan in KASUS:
    hasil = set(forward_chaining(gejala, aturan))
    sesuai = hasil == harapan
    ok += sesuai
    print(f"{kode} {gejala} -> {sorted(hasil) or 'Tidak teridentifikasi'} [{'Sesuai' if sesuai else 'TIDAK SESUAI'}]")
print(f"Akurasi: {ok}/{len(KASUS)} = {ok / len(KASUS) * 100:.0f}%")
assert ok == len(KASUS)

# dua penyakit sekaligus, tanpa duplikat
assert forward_chaining(["G01", "G02", "G03", "G07"], aturan) == {"P01": ["R1", "R2"], "P02": ["R4"]}

# riwayat: satu baris per penyakit, satu baris kosong bila tidak teridentifikasi
db.simpan_riwayat("Budi", ["G07"], {"P02": ["R4"]}, DB)
db.simpan_riwayat("Ani", ["G01"], {}, DB)
r = db.daftar_riwayat(DB)
assert len(r) == 2 and r[0]["hasil"] == "Tidak teridentifikasi" and r[1]["rule_terpenuhi"] == "R4"

# CRUD rule: tambah valid, tolak penyakit tak dikenal, hapus penyakit menghapus rule dan solusinya
assert db.simpan_aturan("R9", "P04", ["G13"], path=DB)[0]
assert not db.simpan_aturan("R10", "P99", ["G13"], path=DB)[0]
assert db.jalankan("DELETE FROM penyakit WHERE kode_penyakit='P05'", path=DB)[0]
assert "R8" not in [x["kode_aturan"] for x in db.ambil_aturan(DB)] and not db.daftar_solusi("P05", DB)
print("SEMUA UJI LULUS", db.hitung(DB))
