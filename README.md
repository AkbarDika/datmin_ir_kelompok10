#  Aplikasi Temu Balik Dokumen Bahasa Indonesia (Information Retrieval)

**Tugas Besar Mata Kuliah Data Mining & Information Retrieval**  
**Kelompok 10**

---

## 👥 Anggota Kelompok

| No | Nama Lengkap | NRP |
| :---: | :--- | :--- |
| 1 | Julius Satria Agung | 152024049 |
| 2 | Fadil Muhamad Fenegar | 152024052 |
| 3 | Muhammad Dzaky Fauzan | 152024072 |
| 4 | Reval Auliansyah | 152024075 |
| 5 | Akbar Dika Abrisam | 152024148 |

---

## 📖 Deskripsi Program

Aplikasi ini merupakan sistem **Temu Balik Informasi (*Information Retrieval*)** berbasis web yang dirancang untuk mencari dan mengurutkan tingkat kemiripan sekumpulan dokumen teks berbahasa Indonesia (format `.txt`, `.pdf`, `.docx`, dan `.doc`) terhadap kata kunci pencarian (*query*) yang dimasukkan oleh pengguna.

Seluruh tahapan pemrosesan teks dan perhitungan bobot dibangun secara manual menggunakan logika dasar Python agar transparan dan mudah ditelusuri, dengan kombinasi metode sebagai berikut:
* **Algoritma Stemming:** **Arifin & Setiono** (pemotongan imbuhan bertahap $\text{AK}_3 \rightarrow \text{AK}_2 \rightarrow \text{AK}_1 \rightarrow \text{AW}_1 \rightarrow \text{AW}_2$ berbasis kamus kata dasar).
* **Metode Temu Balik:** **TF-IDF (*Term Frequency - Inverse Document Frequency*) + Cosine Similarity**.
* **Antarmuka Web:** **Flask + HTML5 (Bootstrap 5)** dengan fitur *in-memory caching* agar pemrosesan ratusan dokumen berjalan cepat.

---

## ✨ Fitur Utama

1. **Pembacaan Multi-Format Dokumen:** Membaca otomatis seluruh dokumen berformat `.txt`, `.pdf`, `.docx`, dan `.doc` di dalam direktori `./dokumen`, maupun menginspeksi satu dokumen tertentu.
2. **Visualisasi Tahapan Preprocessing:** Menampilkan proses *Case Folding*, *Tokenizing*, *Filtering* (*stopword removal*), dan *Stemming* secara rinci pada dokumen yang dipilih.
3. **Statistik Kata Dasar:** Menampilkan perbandingan pasangan kata sebelum dan sesudah *stemming*, beserta daftar kata dasar dan jumlah kemunculannya (TF) pada setiap dokumen.
4. **Pencarian & Perankingan Dokumen:** Menghitung skor kemiripan (*Cosine Similarity*) antara *query* dengan seluruh dokumen yang ada dan mengurutkannya dari skor tertinggi ke terendah.

---

## 📂 Struktur Direktori

```text
tubes/
├── dokumen/               # Direktori penyimpanan korpus dokumen (.txt, .pdf, .docx, .doc)
├── templates/
│   └── index.html         # Antarmuka pengguna (UI) berbasis HTML & Bootstrap 5
├── app.py                 # Server utama Flask, routing, dan sistem memory caching
├── arifin_setiono.py      # Implementasi manual algoritma stemming Arifin & Setiono
├── ir_engine.py           # Modul pembacaan file, preprocessing, & perhitungan TF-IDF + Cosine Similarity
└── README.md              # Dokumentasi proyek
