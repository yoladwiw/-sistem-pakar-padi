"""Mesin inferensi forward chaining.

Sebuah rule terpenuhi hanya jika SELURUH premisnya ada di dalam fakta
(gejala yang dipilih). Penyakit dari rule yang terpenuhi dikumpulkan tanpa
duplikat, dan rule yang memicunya dicatat sebagai alasan hasil.
"""


def forward_chaining(fakta, aturan):
    """fakta : iterable kode gejala, mis. ["G04", "G05", "G06"]
    aturan : daftar dict {"kode_aturan", "kode_penyakit", "premis": [kode_gejala]}
    return : dict {kode_penyakit: [kode_aturan yang terpenuhi]} (urut rule)
    """
    fakta = set(fakta)
    hasil = {}
    for rule in sorted(aturan, key=lambda r: _urut(r["kode_aturan"])):
        premis = set(rule["premis"])
        if premis and premis <= fakta:
            hasil.setdefault(rule["kode_penyakit"], []).append(rule["kode_aturan"])
    return hasil


def _urut(kode):
    angka = "".join(c for c in kode if c.isdigit())
    return (int(angka) if angka else 0, kode)
