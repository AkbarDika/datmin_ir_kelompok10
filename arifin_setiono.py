import os
import Sastrawi

def muat_kamus_sastrawi():
    """Mengambil daftar kata dasar bahasa Indonesia dari instalasi Sastrawi."""
    folder_sastrawi = os.path.dirname(Sastrawi.__file__)
    path_kamus = os.path.join(folder_sastrawi, "Stemmer", "data", "kata-dasar.txt")
    
    daftar_kata = []
    file = open(path_kamus, "r", encoding="utf-8")
    for baris in file:
        kata = baris.strip().lower()
        if kata != "":
            daftar_kata.append(kata)
    file.close()
    
    # Diubah ke set agar pengecekan kata di dalam kamus berjalan instan
    return set(daftar_kata)

KAMUS_DASAR = muat_kamus_sastrawi()

def cek_kamus(kata):
    return kata in KAMUS_DASAR

def stem_arifin_setiono(kata_input):
    """Algoritma Stemming Arifin & Setiono secara bertahap."""
    kata = kata_input.lower().strip()
    
    # Jika kata terlalu pendek atau sudah terdaftar di kamus, langsung kembalikan
    if len(kata) <= 3 or cek_kamus(kata):
        return kata

    # TAHAP 1: Hapus Akhiran 3 (-lah, -kah, -tah, -pun)
    for ak3 in ["lah", "kah", "tah", "pun"]:
        if kata.endswith(ak3) and len(kata) > len(ak3) + 2:
            kata = kata[:-len(ak3)]
            if cek_kamus(kata):
                return kata
            break

    # TAHAP 2: Hapus Akhiran 2 (-ku, -mu, -nya)
    for ak2 in ["ku", "mu", "nya"]:
        if kata.endswith(ak2) and len(kata) > len(ak2) + 2:
            kata = kata[:-len(ak2)]
            if cek_kamus(kata):
                return kata
            break

    # TAHAP 3: Hapus Akhiran 1 (-kan, -an, -i)
    for ak1 in ["kan", "an", "i"]:
        if kata.endswith(ak1) and len(kata) > len(ak1) + 2:
            kata = kata[:-len(ak1)]
            if cek_kamus(kata):
                return kata
            break

    # TAHAP 4: Hapus Awalan 1 (me-, pe-, di-, ke-, se-, te-, be-) beserta aturan peluluhan
    aturan_aw1 = [
        ("meny", "s"), ("meng", "k"), ("meng", ""), ("men", "t"),
        ("men", ""), ("mem", "p"), ("mem", ""), ("me", ""),
        ("peny", "s"), ("peng", "k"), ("peng", ""), ("pen", "t"),
        ("pen", ""), ("pem", "p"), ("pem", ""), ("pe", ""),
        ("di", ""), ("ke", ""), ("se", ""), ("te", ""), ("be", "")
    ]
    for awalan, pengganti in aturan_aw1:
        if kata.startswith(awalan) and len(kata) > len(awalan) + 2:
            kandidat = pengganti + kata[len(awalan):]
            if cek_kamus(kandidat):
                return kandidat

    # Potong awalan umum jika belum ketemu di kamus agar bisa lanjut ke Tahap 5 (AW2)
    daftar_aw1 = ["meng", "meny", "men", "mem", "me", "peng", "peny", "pen", "pem", "pe", "di", "ke", "se", "te", "be"]
    for awalan in daftar_aw1:
        if kata.startswith(awalan) and len(kata) > len(awalan) + 2:
            kata = kata[len(awalan):]
            break

    # TAHAP 5: Hapus Awalan 2 (ber-, per-, ter-, bel-, pel-, be-, pe-)
    for aw2 in ["ber", "per", "ter", "bel", "pel", "be", "pe"]:
        if kata.startswith(aw2) and len(kata) > len(aw2) + 2:
            kandidat = kata[len(aw2):]
            if cek_kamus(kandidat):
                return kandidat
            kata = kandidat
            break

    return kata