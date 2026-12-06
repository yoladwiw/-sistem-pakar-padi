# Sistem Pakar Diagnosa Penyakit Daun Padi (Forward Chaining)

Aplikasi web Streamlit sesuai rancangan Bab III. Alur: halaman masuk, lalu pilih **Pengguna**
(cukup nama, tanpa kata sandi) atau **Admin** (login).

## Menjalankan di komputer sendiri
```bash
python -m venv .venv
.venv\Scripts\activate          # Windows;  macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
copy .streamlit\secrets.toml.example .streamlit\secrets.toml   # lalu ganti sandi admin
streamlit run app.py
```
Saat pertama dibuka, database `data/pakar_padi.db` dibuat otomatis dan diisi dari `data/dataset.xlsx`.
Untuk mengisi ulang dari Excel (menimpa data): `python -m data.seed`.

## Gambar penyakit (foto asli)

Beranda dan hasil diagnosa menampilkan foto untuk kelima penyakit (`assets/gambar/P01.jpg` sampai `P05.jpg`).
Foto bawaan pada proyek ini berasal dari unggahan pengguna dan dipetakan berdasarkan kode penyakit:
P01 Blas Daun, P02 Hawar Daun Bakteri, P03 Tungro, P04 Bercak Cokelat, dan P05 Bercak Cokelat Sempit.
Foto dapat diganti melalui salah satu cara berikut:

1. **Menu admin > Data Penyakit > Unggah gambar** (JPG/PNG, maks. 2 MB, sumber foto wajib diisi).
2. **Satu foto per perintah**:
   `python -m data.pasang_foto P01 "C:\unduhan\blast.jpg" "Kaggle: nama-dataset, pembuat, lisensi"`
3. **Langsung dari dataset Kaggle** (perlu akun Kaggle dan `pip install kagglehub`):
   `python -m data.ambil_gambar_kaggle pemilik/nama-dataset P01=Blast P02=Bacterial P03=Tungro P04=Brown`
   Cek nama kelas di halaman dataset. Baca lisensinya dan cantumkan kreditnya. Penyakit yang tidak ada
   kelasnya di dataset (mis. P05 bercak cokelat sempit) tetap memakai ilustrasi atau foto dari sumber lain.

## Publikasi (Streamlit Community Cloud)
1. Unggah proyek ke GitHub (`secrets.toml` dan `*.db` sudah ada di `.gitignore`).
2. Hubungkan repositori di Streamlit Community Cloud, `app.py` sebagai berkas utama.
3. Isi **Settings > Secrets** dengan bagian `[admin]` seperti di `secrets.toml.example`.

Catatan: berkas di Community Cloud tidak dijamin permanen. Data admin, riwayat, dan gambar unggahan
dapat hilang saat aplikasi dimulai ulang. Untuk pemakaian jangka panjang, gunakan database daring.

## Pengujian
`python tests/test_forward_chaining.py` menjalankan 11 kasus uji (TC01-TC11) dari Bab III.
