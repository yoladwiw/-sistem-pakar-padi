"""Mengambil satu foto contoh per penyakit dari dataset Kaggle lalu memasangnya.

Perlu akun Kaggle dan paket kagglehub (pip install kagglehub), dijalankan di komputer Anda:
  python -m data.ambil_gambar_kaggle <pemilik/nama-dataset> P01=Blast P02=Bacterial P03=Tungro P04=Brown
Setiap pasangan KODE=KATA mencari folder kelas yang namanya memuat KATA (tidak peduli huruf besar/kecil).
Periksa nama kelas pada halaman dataset lebih dulu, dan baca lisensi serta ketentuan kreditnya.
Penyakit yang kelasnya tidak ada di dataset (mis. P05 bercak cokelat sempit) tidak diubah.
"""
import sys
from pathlib import Path

from data.pasang_foto import pasang

EKS = {".jpg", ".jpeg", ".png"}


def cari_foto(akar: Path, kata: str):
    for folder in sorted(p for p in akar.rglob("*") if p.is_dir() and kata.lower() in p.name.lower()):
        for f in sorted(folder.iterdir()):
            if f.suffix.lower() in EKS and f.stat().st_size > 20_000:
                return f
    return None


def main(argv):
    if len(argv) < 3:
        sys.exit(__doc__)
    try:
        import kagglehub
    except ImportError:
        sys.exit("Pasang dulu: pip install kagglehub (lalu login Kaggle sesuai petunjuknya).")
    slug = argv[1]
    akar = Path(kagglehub.dataset_download(slug))
    for pasangan in argv[2:]:
        kode, kata = pasangan.split("=", 1)
        foto = cari_foto(akar, kata)
        if foto is None:
            print(f"{kode}: kelas '{kata}' tidak ditemukan, dilewati.")
            continue
        pasang(kode, foto, f"Kaggle: {slug} (kelas {foto.parent.name}); lihat lisensi dataset")
        print(f"{kode}: terpasang dari {foto.parent.name}/{foto.name}")


if __name__ == "__main__":
    main(sys.argv)
