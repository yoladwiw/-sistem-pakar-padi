"""Membuat gambar ilustrasi gejala daun untuk P01-P05 (bukan foto lapangan).

Dipakai sebagai gambar bawaan agar halaman hasil diagnosa langsung bergambar.
Ganti dengan foto asli lewat menu admin, atau lewat data/pasang_foto.py.

Jalankan:  python -m data.buat_ilustrasi
"""
import math
import random
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

TUJUAN = Path(__file__).resolve().parent.parent / "assets" / "gambar"
W, H, K = 1600, 1000, 2          # kanvas kerja (K kali lipat dari hasil akhir 800x500)


def titik(t, s, lebar=1.0):
    """Koordinat piksel untuk titik pada helai daun: t memanjang (0..1), s melintang (-1..1)."""
    x = 140 + t * (W - 280)
    tengah = 640 - 300 * t + 70 * math.sin(math.pi * t * 1.6)
    u = min(max(t, 0.0), 1.0)
    profil = (1 - (2 * u - 1) ** 4) ** 0.5 if u < 0.5 else (1 - (2 * u - 1) ** 2) ** 0.8
    setengah = 150 * profil * lebar
    return x, tengah + s * setengah


def poligon_daun():
    atas = [titik(i / 120, -1) for i in range(121)]
    bawah = [titik(i / 120, 1) for i in range(120, -1, -1)]
    return atas + bawah


def elips(t, s, rt, rs, sudut=0.0, n=28):
    """Elips di ruang (t, s) -> poligon piksel, mengikuti arah daun."""
    hasil = []
    for i in range(n):
        a = 2 * math.pi * i / n
        dt = rt * math.cos(a) * math.cos(sudut) - rs * math.sin(a) * math.sin(sudut)
        ds = rt * math.cos(a) * math.sin(sudut) + rs * math.sin(a) * math.cos(sudut)
        hasil.append(titik(t + dt, s + ds))
    return hasil


def latar():
    im = Image.new("RGB", (W, H), (236, 240, 226))
    d = ImageDraw.Draw(im)
    for y in range(H):
        g = int(228 + 14 * y / H)
        d.line([(0, y), (W, y)], fill=(g - 6, g, g - 14))
    return im


def daun_dasar(warna_a=(70, 128, 52), warna_b=(104, 160, 72)):
    """Helai daun hijau bergradasi dengan tulang daun dan urat sejajar. Return (gambar, mask)."""
    im = latar()
    mask = Image.new("L", (W, H), 0)
    ImageDraw.Draw(mask).polygon(poligon_daun(), fill=255)
    isi = Image.new("RGB", (W, H))
    di = ImageDraw.Draw(isi)
    for y in range(H):
        f = y / H
        di.line([(0, y), (W, y)], fill=tuple(int(warna_a[i] * (1 - f) + warna_b[i] * f) for i in range(3)))
    im.paste(isi, (0, 0), mask)
    d = ImageDraw.Draw(im)
    for s in [x / 10 for x in range(-9, 10)]:
        garis = [titik(t / 80, s * 0.98) for t in range(3, 78)]
        d.line(garis, fill=(58, 108, 44) if s else (190, 214, 140), width=3 if s else 7)
    return im, mask


def tempel(im, mask, bentuk_fn):
    """Gambar lapisan bercak lalu potong sesuai bentuk daun."""
    lapis = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    bentuk_fn(ImageDraw.Draw(lapis))
    lapis = lapis.filter(ImageFilter.GaussianBlur(1.6))
    a = lapis.split()[3]
    a = Image.composite(a, Image.new("L", (W, H), 0), mask)
    im.paste(lapis.convert("RGB"), (0, 0), a)


def p01_blas(rng):
    im, mask = daun_dasar()

    def gambar(d):
        for (t, s, besar) in [(0.28, -0.35, 1.0), (0.42, 0.30, 1.25), (0.55, -0.15, 1.45), (0.68, 0.38, 0.9),
                              (0.74, -0.42, 0.8), (0.36, 0.05, 0.7), (0.60, 0.1, 0.6)]:
            rt, rs = 0.075 * besar, 0.30 * besar
            d.polygon(elips(t, s, rt * 1.55, rs * 1.55, n=4), fill=(226, 196, 70, 190))   # halo kuning
            d.polygon(elips(t, s, rt * 1.2, rs * 1.2, n=4), fill=(120, 70, 36, 255))      # tepi cokelat
            d.polygon(elips(t, s, rt * 0.78, rs * 0.74, n=4), fill=(205, 200, 184, 255))  # pusat putih keabuan
    tempel(im, mask, gambar)
    return im


def p02_hdb(rng):
    im, mask = daun_dasar()

    def gambar(d):
        batas = []
        for i in range(0, 61):
            t = 0.34 + 0.66 * i / 60
            batas.append(titik(t, -1.1))
        dalam = [titik(0.34 + 0.66 * i / 60 + 0.0, 0.1 + 0.55 * math.sin(i * 0.5) * 0.35 + 0.35 * (1 - i / 60)) for i in range(60, -1, -1)]
        d.polygon(batas + dalam, fill=(224, 196, 86, 235))          # kuning jerami
        for _ in range(22):                                         # butiran eksudat kuning
            t, s = rng.uniform(0.32, 0.55), rng.uniform(-0.9, -0.3)
            x, y = titik(t, s)
            d.ellipse([x - 7, y - 7, x + 7, y + 7], fill=(250, 226, 60, 255))
    tempel(im, mask, gambar)
    return im


def p03_tungro(rng):
    im, mask = daun_dasar((84, 140, 56), (118, 168, 70))

    def gambar(d):
        for x in range(140, W - 140):                               # menguning mulai dari ujung daun
            ke = max(0.0, (x - 140) / (W - 280) - 0.25) / 0.75
            d.line([(x, 0), (x, H)], fill=(int(214 + 30 * ke), int(172 - 24 * ke), 44, int(235 * ke ** 1.2)))
        for _ in range(14):                                         # belang antar tulang daun
            t, s = rng.uniform(0.35, 0.95), rng.uniform(-0.8, 0.8)
            d.polygon(elips(t, s, 0.07, 0.06, rng.uniform(-0.2, 0.2), 10), fill=(120, 140, 40, 120))
    tempel(im, mask, gambar)
    return im


def p04_cokelat(rng):
    im, mask = daun_dasar()

    def gambar(d):
        for _ in range(44):
            t, s = rng.uniform(0.12, 0.9), rng.uniform(-0.85, 0.85)
            r = rng.uniform(0.012, 0.028)
            d.polygon(elips(t, s, r * 1.7, r * 4.2, rng.uniform(-0.3, 0.3)), fill=(226, 196, 72, 170))   # tepi kuning
            d.polygon(elips(t, s, r * 1.15, r * 2.9, 0.0), fill=(104, 60, 30, 255))                         # bercak cokelat
    tempel(im, mask, gambar)
    return im


def p05_sempit(rng):
    im, mask = daun_dasar()

    def gambar(d):
        for _ in range(48):
            t, s = rng.uniform(0.1, 0.92), rng.uniform(-0.85, 0.85)
            panjang = rng.uniform(0.03, 0.08)
            ujung = (titik(t - panjang, s), titik(t + panjang, s))
            d.line(ujung, fill=(138, 52, 34, 255), width=6)
            d.line(ujung, fill=(214, 140, 100, 110), width=11)
    tempel(im, mask, gambar)
    return im


PEMBUAT = {"P01": p01_blas, "P02": p02_hdb, "P03": p03_tungro, "P04": p04_cokelat, "P05": p05_sempit}


def tulis_label(im):
    d = ImageDraw.Draw(im)
    try:
        huruf = ImageFont.load_default(size=30)
    except TypeError:
        huruf = ImageFont.load_default()
    teks = "Ilustrasi sistem (bukan foto lapangan)"
    kotak = d.textbbox((0, 0), teks, font=huruf)
    lebar = kotak[2] - kotak[0]
    d.rounded_rectangle([W - lebar - 56, H - 70, W - 24, H - 22], 14, fill=(255, 255, 255))
    d.text((W - lebar - 40, H - 64), teks, font=huruf, fill=(70, 70, 70))


def buat_semua(tujuan=TUJUAN):
    tujuan.mkdir(parents=True, exist_ok=True)
    for kode, fn in PEMBUAT.items():
        im = fn(random.Random(kode))
        tulis_label(im)
        im.resize((W // K, H // K), Image.LANCZOS).save(tujuan / f"{kode}.jpg", quality=90)
    return sorted(p.name for p in tujuan.glob("P0*.jpg"))


if __name__ == "__main__":
    print("Dibuat:", buat_semua())
