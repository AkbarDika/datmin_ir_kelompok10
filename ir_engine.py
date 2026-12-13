import math
from pypdf import PdfReader
import docx
from Sastrawi.StopWordRemover.StopWordRemoverFactory import StopWordRemoverFactory
from arifin_setiono import stem_arifin_setiono

# Mengambil daftar stopword bawaan Sastrawi
STOPWORDS = set(StopWordRemoverFactory().get_stop_words())

def baca_dokumen(path_file):
    """Membaca teks mentah dari file .txt, .pdf, .docx, dan .doc."""
    teks = ""
    nama_kecil = path_file.lower()
    try:
        if nama_kecil.endswith(".txt"):
            file = open(path_file, "r", encoding="utf-8", errors="ignore")
            teks = file.read()
            file.close()

        elif nama_kecil.endswith(".pdf"):
            reader = PdfReader(path_file)
            for halaman in reader.pages:
                isi_halaman = halaman.extract_text()
                if isi_halaman:
                    teks = teks + isi_halaman + " "

        elif nama_kecil.endswith(".docx"):
            dok = docx.Document(path_file)
            for paragraf in dok.paragraphs:
                teks = teks + paragraf.text + " "

        elif nama_kecil.endswith(".doc"):
            file = open(path_file, "rb")
            mentah = file.read().decode("latin-1", errors="ignore")
            file.close()
            for karakter in mentah:
                if karakter.isalpha() or karakter == " ":
                    teks = teks + karakter
    except Exception as e:
        teks = f"Gagal membaca file: {e}"
    return teks

def jalankan_preprocessing(teks_asli):
    """Melakukan 4 tahapan preprocessing secara manual tanpa regex atau Counter."""
    # 1. Case Folding: ubah ke huruf kecil dan buang angka/tanda baca
    huruf_kecil = teks_asli.lower()
    teks_bersih = ""
    for huruf in huruf_kecil:
        if huruf >= 'a' and huruf <= 'z':
            teks_bersih = teks_bersih + huruf
        else:
            teks_bersih = teks_bersih + " "

    # 2. Tokenizing: memisahkan teks menjadi daftar kata (token)
    daftar_token = teks_bersih.split()

    # 3. Filtering: membuang stopword dan kata yang hanya 1 huruf
    hasil_filter = []
    for kata in daftar_token:
        if kata not in STOPWORDS and len(kata) > 1:
            hasil_filter.append(kata)

    # 4. Stemming & Penghitungan Jumlah Kata Dasar secara manual
    hasil_stemming = []
    pasangan_stemming = []
    frekuensi_kata_dasar = {}
    cache_stem_lokal = {}  # Mempercepat stemming jika kata sama muncul berkali-kali dalam 1 dokumen

    for kata in hasil_filter:
        if kata in cache_stem_lokal:
            kata_dasar = cache_stem_lokal[kata]
        else:
            kata_dasar = stem_arifin_setiono(kata)
            cache_stem_lokal[kata] = kata_dasar

        hasil_stemming.append(kata_dasar)
        pasangan_stemming.append((kata, kata_dasar))

        if kata_dasar in frekuensi_kata_dasar:
            frekuensi_kata_dasar[kata_dasar] = frekuensi_kata_dasar[kata_dasar] + 1
        else:
            frekuensi_kata_dasar[kata_dasar] = 1

    return {
        "case_folding": teks_bersih,
        "tokenizing": daftar_token,
        "filtering": hasil_filter,
        "stemming": hasil_stemming,
        "pasangan_stemming": pasangan_stemming,
        "frekuensi": frekuensi_kata_dasar
    }

def hitung_tfidf_cosine(hasil_prep_docs, query_teks):
    """
    Menghitung TF, DF, IDF, Bobot TF-IDF, dan Cosine Similarity secara manual.
    Sudah dioptimalkan untuk ratusan dokumen agar pencarian query berjalan instan.
    """
    prep_query = jalankan_preprocessing(query_teks)
    token_query = prep_query["stemming"]
    tf_query = prep_query["frekuensi"]

    nama_docs = list(hasil_prep_docs.keys())
    N = len(nama_docs)  # Total seluruh dokumen

    # 1. Kumpulkan seluruh kata unik (Vocabulary)
    vocab_set = set(token_query)
    for nama in nama_docs:
        for kata in hasil_prep_docs[nama]["frekuensi"].keys():
            vocab_set.add(kata)
    semua_term = sorted(list(vocab_set))

    # 2. Hitung DF (Document Frequency) dan IDF = log10(N / df)
    df = {}
    idf = {}
    for term in semua_term:
        jumlah_doc = 0
        for nama in nama_docs:
            if term in hasil_prep_docs[nama]["frekuensi"]:
                jumlah_doc += 1
        df[term] = jumlah_doc

        if jumlah_doc > 0:
            idf[term] = math.log10(N / jumlah_doc)
        else:
            idf[term] = 0.0

    # 3. Hitung Bobot Query (W_q = TF_q * IDF) dan Panjang Vektor Query |Q|
    bobot_query = {}
    jumlah_kuadrat_q = 0.0
    for term in tf_query:
        w_q = tf_query[term] * idf[term]
        bobot_query[term] = w_q
        jumlah_kuadrat_q += (w_q ** 2)
    panjang_vektor_q = math.sqrt(jumlah_kuadrat_q)

    # 4. Hitung Dot Product (Q·D), Panjang Vektor Dokumen |D|, dan Cosine Similarity
    hasil_ranking = []
    for nama in nama_docs:
        tf_doc = hasil_prep_docs[nama]["frekuensi"]
        dot_product = 0.0
        jumlah_kuadrat_d = 0.0

        # Hitung panjang vektor dokumen |D| dari kata-kata yang muncul di dokumen tersebut
        for term, frekuensi in tf_doc.items():
            w_d = frekuensi * idf[term]
            jumlah_kuadrat_d += (w_d ** 2)

            # Jika kata ini juga ada di query, tambahkan ke Dot Product
            if term in bobot_query:
                dot_product += (bobot_query[term] * w_d)

        panjang_vektor_d = math.sqrt(jumlah_kuadrat_d)

        if panjang_vektor_q == 0 or panjang_vektor_d == 0:
            skor = 0.0
        else:
            skor = dot_product / (panjang_vektor_q * panjang_vektor_d)

        hasil_ranking.append({
            "dokumen": nama,
            "dot_product": round(dot_product, 4),
            "panjang_d": round(panjang_vektor_d, 4),
            "skor": round(skor, 4)
        })

    # Urutkan dari skor kemiripan tertinggi ke terendah
    hasil_ranking.sort(key=lambda item: item["skor"], reverse=True)

    return {
        "query_stemmed": token_query,
        "ranking": hasil_ranking
    }