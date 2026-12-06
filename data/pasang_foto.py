"""Memasang foto asli sebagai gambar penyakit.

Contoh (dari folder proyek):
  python -m data.pasang_foto P01 "C:\\unduhan\\blast_001.jpg" "Kaggle: <nama dataset>, <pembuat>, lisensi <...>"
Foto diubah ke JPG (sisi terpanjang maks. 1000 px), disimpan sebagai assets/gambar/P01.jpg,
dan kolom gambar serta sumber_gambar pada tabel penyakit diperbarui.
"""
import sys
from pathlib import Path

from PIL import Image

from core import database as db


def pasang(kode, berkas, sumber):
    if not sumber.strip():
        raise ValueError("Sumber foto wajib diisi (nama dataset, pembuat, lisensi).")
    db.siapkan()
    if not db.ambil("SELECT 1 FROM penyakit WHERE kode_penyakit=?", (kode,)):
        raise ValueError(f"Kode penyakit {kode} tidak ada.")
    im = Image.open(berkas).convert("RGB")
    im.thumbnail((1000, 1000))
    db.GAMBAR_DIR.mkdir(parents=True, exist_ok=True)
    for lama in db.GAMBAR_DIR.glob(f"{kode}.*"):
        lama.unlink()
    im.save(db.GAMBAR_DIR / f"{kode}.jpg", quality=90)
    db.jalankan("UPDATE penyakit SET gambar=?, sumber_gambar=? WHERE kode_penyakit=?",
                (f"assets/gambar/{kode}.jpg", sumber.strip(), kode))
    return db.GAMBAR_DIR / f"{kode}.jpg"


if __name__ == "__main__":
    if len(sys.argv) != 4:
        sys.exit(__doc__)
    print("Terpasang:", pasang(sys.argv[1], Path(sys.argv[2]), sys.argv[3]))
