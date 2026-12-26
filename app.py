import time

import pandas as pd
import requests
import streamlit as st

from scr.binary_search import binary_search, binary_search_rekursif

METODE = {"Iteratif": binary_search, "Rekursif": binary_search_rekursif}

st.set_page_config(page_title="MovieLens Binary Search", layout="wide")


# Membaca dataset lalu mengurutkannya berdasarkan movieId
@st.cache_data
def muat_data():
    film = pd.read_csv("data/movie.csv")
    link = pd.read_csv("data/link.csv")
    tabel = film.merge(link, on="movieId", how="left").sort_values("movieId")
    return tabel, tabel.to_dict("records")


# Mencari alamat gambar poster di Wikipedia
@st.cache_data(show_spinner=False)
def cari_poster(judul):
    # "Matrix, The (1999)" menjadi "The Matrix" dan "1999"
    nama = judul.split(" (")[0]
    tahun = judul.strip()[-5:-1]
    if nama.endswith(", The"):
        nama = "The " + nama[:-5]

    jawaban = requests.get(
        "https://en.wikipedia.org/w/api.php",
        params={
            "action": "query",
            "format": "json",
            "generator": "search",
            "gsrsearch": f"{nama} {tahun} film",
            "gsrlimit": 1,
            "prop": "pageimages",
            "pithumbsize": 500,
            "pilicense": "any",  # poster film termasuk gambar non-free
        },
        headers={"User-Agent": "TubesAKA/1.0 (https://github.com/ulyvalia-sys/tubes-aka)"},
        timeout=10,
    )
    jawaban.raise_for_status()

    for halaman in jawaban.json().get("query", {}).get("pages", {}).values():
        if "thumbnail" in halaman:
            return halaman["thumbnail"]["source"]
    return None


# Mencatat setiap langkah Binary Search untuk ditampilkan
def jejak_langkah(data, target):
    baris = []
    kiri, kanan = 0, len(data) - 1
    while kiri <= kanan:
        tengah = (kiri + kanan) // 2
        id_tengah = int(data[tengah]["movieId"])
        if id_tengah == target:
            keputusan = "Ketemu"
        elif id_tengah < target:
            keputusan = "Cari di kanan"
        else:
            keputusan = "Cari di kiri"
        baris.append({"Langkah": len(baris) + 1, "Kiri": kiri, "Tengah": tengah,
                      "Kanan": kanan, "ID tengah": id_tengah, "Keputusan": keputusan})
        if id_tengah == target:
            break
        if id_tengah < target:
            kiri = tengah + 1
        else:
            kanan = tengah - 1
    return baris


tabel_film, data_film = muat_data()

# Warna untuk tiap kotak (nama kotak diambil dari key di st.container)
st.markdown("""
<style>
.st-key-cari, .st-key-daftar, .st-key-hasil, .st-key-poster {
    border-top: 6px solid #6d28d9;
    background: rgba(109, 40, 217, 0.06);
    box-shadow: 0 6px 18px rgba(30, 27, 75, 0.10);
}
.st-key-daftar { border-top-color: #2563eb; background: rgba(37, 99, 235, 0.06); }
.st-key-poster { border-top-color: #db2777; background: rgba(219, 39, 119, 0.06); }
</style>
""", unsafe_allow_html=True)

# Judul halaman berwarna
st.markdown(f"""
<div style="background: linear-gradient(90deg, #1e1b4b, #6d28d9); color: white;
            padding: 24px; border-radius: 14px; margin-bottom: 16px;">
    <div style="font-size: 30px; font-weight: 800;">🎬 MovieLens Metadata Manager</div>
    <div>Binary Search O(log n) pada {len(data_film):,} film yang terurut berdasarkan movieId</div>
</div>
""", unsafe_allow_html=True)

# Pencarian berdasarkan ID
with st.container(border=True, key="cari"):
    movie_id = st.number_input("🔍 Masukkan movieId", min_value=1, value=1, step=1)
    metode = st.radio("Metode", list(METODE), horizontal=True)

mulai = time.perf_counter_ns()
hasil, langkah = METODE[metode](data_film, movie_id)
durasi = time.perf_counter_ns() - mulai

kolom_daftar, kolom_hasil, kolom_poster = st.columns(3)

with kolom_daftar:
    with st.container(border=True, key="daftar"):
        st.subheader("📋 Daftar Film")
        kata = st.text_input("Cari ID dari judul")
        cocok = tabel_film[tabel_film["title"].str.contains(kata, case=False, regex=False)]
        st.dataframe(cocok[["movieId", "title"]].head(20), hide_index=True)

with kolom_hasil:
    with st.container(border=True, key="hasil"):
        st.subheader("🎯 Hasil Pencarian")
        if hasil:
            st.markdown(f"### {hasil['title']}")
            st.markdown(" ".join(f":violet-badge[{g}]" for g in hasil["genres"].split("|")))
            if pd.notna(hasil["imdbId"]):
                imdb = f"tt{int(hasil['imdbId']):07d}"
                st.link_button("Lihat di IMDb", f"https://www.imdb.com/title/{imdb}/")
        else:
            st.error(f"Film dengan movieId {movie_id} tidak ditemukan")

        satu, dua = st.columns(2)
        satu.metric("Jumlah langkah", langkah, border=True)
        dua.metric("Waktu (ns)", f"{durasi:,}", border=True)

with kolom_poster:
    with st.container(border=True, key="poster"):
        st.subheader("🖼️ Poster Film")
        if hasil:
            try:
                poster = cari_poster(hasil["title"])
                if poster:
                    st.image(poster, caption=hasil["title"])
                else:
                    st.info("Poster tidak tersedia")
            except requests.RequestException as error:
                st.warning(f"Gagal mengambil poster: {error}")

# Rincian langkah, lebar penuh di bawah ketiga kolom
with st.expander("🔎 Lihat rincian langkah Binary Search"):
    st.dataframe(jejak_langkah(data_film, movie_id), hide_index=True)

# Perbandingan running time iteratif dan rekursif
def ukur(fungsi, data, target, ulang=10_000, percobaan=5):
    """Rata-rata waktu satu pencarian (ns), diambil dari percobaan tercepat."""
    hasil = []
    for _ in range(percobaan):
        mulai = time.perf_counter_ns()
        for _ in range(ulang):
            fungsi(data, target)
        hasil.append((time.perf_counter_ns() - mulai) / ulang)
    return min(hasil)


st.subheader("📈 Uji Performa")
st.write("Kasus terbaik: ID ada di tengah data. Kasus terburuk: ID tidak ada.")
if st.button("Jalankan pengujian"):
    ukuran = [1, 10, 20, 50, 100, 500, 1000, 5000, 10000, 20000, len(data_film)]
    skenario = {
        "Kasus terbaik": lambda d: d[(len(d) - 1) // 2]["movieId"],
        "Kasus terburuk": lambda d: d[-1]["movieId"] + 1,
    }
    semua = []
    for judul, pilih_target in skenario.items():
        baris = []
        with st.spinner(f"Menguji {judul.lower()}..."):
            for n in ukuran:
                bagian = data_film[:n]
                target = pilih_target(bagian)
                waktu = {nama: round(ukur(f, bagian, target), 1) for nama, f in METODE.items()}
                baris.append({"n": n, "langkah": binary_search(bagian, target)[1], **waktu})
        perf = pd.DataFrame(baris)
        st.markdown(f"#### {judul}")
        st.line_chart(perf, x="n", y=list(METODE), x_label="Ukuran input (n)", y_label="Waktu (ns)")
        st.dataframe(perf, hide_index=True)
        semua.append(perf.assign(skenario=judul))
    st.download_button("Unduh hasil (CSV)", pd.concat(semua).to_csv(index=False), "perbandingan.csv")
