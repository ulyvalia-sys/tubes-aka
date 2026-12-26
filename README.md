# Tugas Besar Analisis Kompleksitas Algoritma

## Judul
Implementasi Binary Search Iteratif dan Rekursif untuk Pencarian Metadata Film pada Dataset MovieLens 20M

## Anggota Kelompok
1. Ulyva Lia Ramadhani (109102500010)
2. Marchello Christian (109102500014)
3. Raisya Valinda Febriani (109102500019)

## Aplikasi Web
https://tubes-aka-7cmv4logdoztej7lu6skax.streamlit.app/

## Fitur
- Mencari film berdasarkan `movieId` dengan Binary Search iteratif atau rekursif
- Menampilkan judul, genre, tautan IMDb, poster, dan rincian langkah pencarian
- Membandingkan running time kedua versi pada kasus terbaik dan terburuk

## Kompleksitas

| Versi | Waktu (terbaik) | Waktu (terburuk) | Ruang tambahan (terburuk) |
|---|---|---|---|
| Iteratif | O(1) | O(log n) | O(1) |
| Rekursif | O(1) | O(log n) | O(log n) |

## Cara Menjalankan
```bash
pip install -r requirements.txt
streamlit run app.py
```

## Struktur Folder
- `app.py` : aplikasi web dan pengujian performa
- `scr/binary_search.py` : fungsi Binary Search iteratif dan rekursif
- `data/` : `movie.csv` dan `link.csv`

## Dataset
MovieLens 20M Dataset (27.278 film)
https://www.kaggle.com/datasets/grouplens/movielens-20m-dataset
