import os
from flask import Flask, render_template, request
from ir_engine import baca_dokumen, jalankan_preprocessing, hitung_tfidf_cosine

app = Flask(__name__)
FOLDER_DOKUMEN = "./dokumen"

# Cache di memori agar ratusan dokumen hanya diproses 1 kali di awal
CACHE_FOLDER = {
    "daftar_file": [],
    "hasil_prep": {}
}

def muat_semua_dokumen():
    ekstensi_valid = (".txt", ".pdf", ".docx", ".doc")
    if not os.path.exists(FOLDER_DOKUMEN):
        os.makedirs(FOLDER_DOKUMEN)

    daftar_file_sekarang = sorted([
        f for f in os.listdir(FOLDER_DOKUMEN)
        if f.lower().endswith(ekstensi_valid)
    ])

    # Jika daftar file di folder ./dokumen tidak berubah, langsung ambil dari cache
    if CACHE_FOLDER["daftar_file"] == daftar_file_sekarang and len(daftar_file_sekarang) > 0:
        return CACHE_FOLDER["hasil_prep"]

    hasil_baru = {}
    for nama_file in daftar_file_sekarang:
        full_path = os.path.join(FOLDER_DOKUMEN, nama_file)
        teks = baca_dokumen(full_path)
        hasil_baru[nama_file] = jalankan_preprocessing(teks)

    CACHE_FOLDER["daftar_file"] = daftar_file_sekarang
    CACHE_FOLDER["hasil_prep"] = hasil_baru
    return hasil_baru

@app.route("/", methods=["GET", "POST"])
def index():
    hasil_prep_docs = muat_semua_dokumen()
    daftar_nama_doc = list(hasil_prep_docs.keys())

    # Ambil input query dan dokumen yang dipilih user (bisa lewat form POST atau klik link GET)
    query_input = request.values.get("query", "")
    selected_doc = request.values.get("selected_doc", "")

    if daftar_nama_doc and selected_doc not in daftar_nama_doc:
        selected_doc = daftar_nama_doc[0]

    detail_terpilih = hasil_prep_docs.get(selected_doc)

    # Hitung TF-IDF & Cosine Similarity jika query diisi
    hasil_ir = None
    if query_input.strip() != "" and len(hasil_prep_docs) > 0:
        hasil_ir = hitung_tfidf_cosine(hasil_prep_docs, query_input)

    return render_template(
        "index.html",
        query_input=query_input,
        daftar_nama_doc=daftar_nama_doc,
        hasil_prep_docs=hasil_prep_docs,
        selected_doc=selected_doc,
        detail_terpilih=detail_terpilih,
        hasil_ir=hasil_ir
    )

if __name__ == "__main__":
    app.run(debug=True)