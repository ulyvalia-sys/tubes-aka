import time

import pandas as pd
import requests
import streamlit as st

from scr.binary_search import binary_search, binary_search_rekursif

METODE = {"Iteratif": binary_search, "Rekursif": binary_search_rekursif}

st.set_page_config(page_title="FlickFinder", page_icon="🎬", layout="centered")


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

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;700;800&display=swap');
.stApp, .stApp p, .stApp li, .stApp label, .stApp h1, .stApp h2, .stApp h3, .stApp button, .stApp input, .stApp table, .stApp div.hero, .stApp div.skor {
    font-family: 'Plus Jakarta Sans', sans-serif; }
.stApp p, .stApp li { line-height: 1.7; }
.stApp { background: linear-gradient(180deg, #eef7f8 0%, #ffffff 45%); }
.hero { background: linear-gradient(135deg, #1d5f8a, #0f766e); color: white;
        border-radius: 24px; padding: 32px 24px; text-align: center; margin-bottom: 20px; }
.hero .angka { font-size: 88px; font-weight: 800; line-height: 1; color: #ffffff; }
.hero .judul { font-size: 24px; font-weight: 700; }
.st-key-kartu { background: #ffffff; border: 2px solid #b5dbe0; border-radius: 24px;
                box-shadow: 0 10px 28px rgba(29, 95, 138, 0.18); }
.skor { border-radius: 20px; padding: 18px; text-align: center; margin-bottom: 8px; color: white; }
.skor b { display: block; font-size: 44px; line-height: 1.2; }
[data-testid="stAlertContainer"] { background: #e8f4f6; border-left: 5px solid #1d5f8a; }
[data-testid="stAlertContainer"] * { color: #123b52; }
.biru { background: linear-gradient(135deg, #1d5f8a, #1d5f8a); }
.oranye { background: linear-gradient(135deg, #0f766e, #0b5f59); }
.tiket { display: flex; border-radius: 18px; overflow: hidden; margin-bottom: 20px; color: white; }
.tiket .utama { flex: 1; padding: 28px; background: #1d5f8a; }
.tiket .nama { font-size: 40px; font-weight: 800; line-height: 1.2; }
.tiket .sobek { width: 150px; padding: 20px 10px; background: #0f766e; text-align: center;
    border-left: 4px dashed white; display: flex; flex-direction: column; justify-content: center; }
.tiket .sobek b { font-size: 64px; line-height: 1.1; }
.st-key-kartu { border-top: 16px solid transparent !important;
    border-image: repeating-linear-gradient(90deg, #123b52 0 18px, white 18px 26px) 16 0 0 0; }
.skor { border: 3px dashed rgba(255,255,255,0.7); outline: 6px solid transparent; }
@media (max-width: 500px) { .tiket { flex-direction: column; }
    .tiket .sobek { width: auto; border-left: 0; border-top: 4px dashed white; } }
.stMainBlockContainer { max-width: 1000px; }
.tiket { border-radius: 10px; }
.tiket .utama { padding: 18px 28px; }
.tiket .nama { font-size: 32px; }
.tiket .sobek { width: 200px; padding: 10px; }
.tiket .sobek b { font-size: 40px; }
</style>
<div class="tiket">
  <div class="utama">
    <div class="nama">FlickFinder</div>
    <div>Cari 1 film dari 27 ribu tanpa memeriksanya satu per satu. Periksa yang tengah, buang setengahnya.</div>
  </div>
  <div class="sobek"><span>paling banyak</span><b>15</b><span>kali cek</span></div>
</div>
""", unsafe_allow_html=True)

tab_cari, tab_cara, tab_uji = st.tabs(["1. Cari film", "2. Lihat cara kerjanya", "3. Uji kecepatan"])

with tab_cari:
    cara = st.radio("Mau cari pakai apa?", ["Judul film", "Nomor film"], horizontal=True)
    if cara == "Nomor film":
        movie_id = st.number_input("Nomor film (movieId)", min_value=1, value=1, step=1)
    else:
        kata = st.text_input("Ketik judul film (bahasa Inggris), lalu tekan Enter", "Interstellar")
        cocok = tabel_film[tabel_film["title"].str.contains(kata, case=False, regex=False)].head(50)
        judul = dict(zip(cocok["movieId"], cocok["title"]))
        if judul:
            movie_id = st.selectbox("Pilih filmnya", list(judul), format_func=judul.get)
        else:
            movie_id = None
            st.info("Judul tidak ditemukan. Coba kata lain.")

    with st.expander("Pengaturan untuk yang ingin tahu"):
        metode = st.radio("Versi Binary Search", list(METODE), horizontal=True,
                          help="Iteratif memakai perulangan. Rekursif: fungsi memanggil dirinya sendiri.")

    if movie_id is not None:
        mulai = time.perf_counter_ns()
        hasil, langkah = METODE[metode](data_film, movie_id)
        durasi = time.perf_counter_ns() - mulai

        if hasil:
            kartu = st.container(border=True, key="kartu")
            kiri, kanan = kartu.columns([1, 2], gap="large")
            with kiri:
                try:
                    poster = cari_poster(hasil["title"])
                    if poster:
                        st.image(poster)
                    else:
                        st.caption("Poster tidak tersedia")
                except requests.RequestException:
                    st.caption("Poster gagal dimuat")
            with kanan:
                st.subheader(hasil["title"])
                st.markdown(" ".join(f":blue-badge[{g}]" for g in hasil["genres"].split("|")))
                st.caption(f"Nomor film: {movie_id}")
                if pd.notna(hasil["imdbId"]):
                    st.link_button("Lihat di IMDb", f"https://www.imdb.com/title/tt{int(hasil['imdbId']):07d}/")
        else:
            st.info(f"Tidak ada film dengan nomor {movie_id}.")

        # Pencarian satu per satu: berhenti di posisi film, atau memeriksa semuanya
        biasa = int(tabel_film["movieId"].searchsorted(movie_id)) + 1 if hasil else len(data_film)
        satu, dua = st.columns(2)
        satu.markdown(f'<div class="skor biru">Binary Search<b>{langkah}</b>film diperiksa</div>',
                      unsafe_allow_html=True)
        dua.markdown(f'<div class="skor oranye">Cek satu per satu<b>{biasa:,}</b>film diperiksa</div>',
                     unsafe_allow_html=True)
        st.caption("Cek satu per satu hanya ilustrasi. Yang dibandingkan di tugas ini: Binary Search iteratif dan rekursif.")
        st.caption(f"Waktu Binary Search: {durasi / 1000:,.1f} mikrodetik (1 detik = 1.000.000 mikrodetik). "
                   "Buka tab 2 untuk melihat langkahnya.")

def geser(kunci, arah):
    st.session_state[kunci] += arah


with tab_cara:
    if movie_id is None:
        st.info("Pilih film dulu di tab 1.")
    else:
        jejak = jejak_langkah(data_film, int(movie_id))
        kunci = f"langkah_{movie_id}"
        ke = st.session_state.setdefault(kunci, 1)
        j = jejak[ke - 1]
        n = len(data_film)
        st.subheader("Ayo ikut mencari!")

        satu, dua = st.columns(2)
        satu.markdown(f'<div class="skor biru">Nomor yang dicari<b>{movie_id}</b></div>',
                      unsafe_allow_html=True)
        dua.markdown(f'<div class="skor oranye">Nomor di tengah<b>{j["ID tengah"]}</b></div>',
                     unsafe_allow_html=True)

        if j["Keputusan"] == "Ketemu":
            st.info(f"### Sama! Ketemu: {data_film[j['Tengah']]['title']}")
        elif ke == len(jejak):
            st.info("### Sudah habis. Filmnya tidak ada.")
        elif j["Keputusan"] == "Cari di kanan":
            st.info(f"### {movie_id} lebih besar. Buang yang KIRI!")
        else:
            st.info(f"### {movie_id} lebih kecil. Buang yang KANAN!")

        kiri, kanan = st.columns(2)
        kiri.button("Mundur", on_click=geser, args=(kunci, -1), disabled=ke == 1, width="stretch")
        kanan.button("Lanjut", on_click=geser, args=(kunci, 1), disabled=ke == len(jejak),
                     type="primary", width="stretch")

        st.markdown("**Lihat, daftarnya makin kecil!**")
        batang = ""
        for b in jejak[:ke]:
            sisa = b["Kanan"] - b["Kiri"] + 1
            batang += (f'<div style="font-size:14px;margin-top:8px">Langkah {b["Langkah"]}: sisa {sisa:,} film</div>'
                       '<div style="position:relative;height:18px;background:#e5e7eb;border-radius:9px">'
                       f'<div style="position:absolute;left:{b["Kiri"] / n * 100}%;width:{max(sisa / n * 100, 1)}%;'
                       'height:100%;border-radius:9px;background:linear-gradient(90deg,#1d5f8a,#0f766e)"></div></div>')
        st.markdown(batang, unsafe_allow_html=True)

def ukur(fungsi, data, target, ulang=10_000, percobaan=5):
    """Rata-rata waktu satu pencarian (ns), diambil dari percobaan tercepat."""
    hasil = []
    for _ in range(percobaan):
        mulai = time.perf_counter_ns()
        for _ in range(ulang):
            fungsi(data, target)
        hasil.append((time.perf_counter_ns() - mulai) / ulang)
    return min(hasil)


with tab_uji:
    st.subheader("Makin banyak film, makin lama?")
    st.write("Uji kedua versi dari 1 sampai 27 ribu film.")
    satu, dua = st.columns(2)
    satu.info("**Kasus terbaik**\n\nFilm ada di tengah, sekali periksa ketemu.")
    dua.warning("**Kasus terburuk**\n\nFilm tidak ada, dibagi dua sampai habis.")

    if st.button("Mulai uji kecepatan", type="primary", width="stretch"):
        ukuran = [1, 10, 20, 50, 100, 500, 1000, 5000, 10000, 20000, len(data_film)]
        skenario = {"Kasus terbaik": lambda d: d[(len(d) - 1) // 2]["movieId"],
                    "Kasus terburuk": lambda d: d[-1]["movieId"] + 1}
        semua = []
        with st.spinner("Sedang menguji, tunggu sebentar..."):
            for nama_kasus, pilih_target in skenario.items():
                baris = []
                for n in ukuran:
                    bagian = data_film[:n]
                    target = pilih_target(bagian)
                    waktu = {nama: round(ukur(f, bagian, target), 1) for nama, f in METODE.items()}
                    baris.append({"n": n, "langkah": binary_search(bagian, target)[1], **waktu})
                semua.append(pd.DataFrame(baris).assign(skenario=nama_kasus))

        st.subheader("Hasil pengujian")
        for tab, nama_kasus, perf in zip(st.tabs(list(skenario)), skenario, semua):
            with tab:
                st.line_chart(perf, x="n", y=list(METODE), x_label="Jumlah film",
                              y_label="Waktu (nanodetik)", color=["#1d5f8a", "#0f766e"])
                with st.expander("Lihat tabel angka"):
                    st.dataframe(perf.drop(columns="skenario"), hide_index=True, width="stretch")

        akhir = semua[1].iloc[-1]
        cepat, lambat = sorted(METODE, key=lambda nama: akhir[nama])
        with st.container(border=True):
            st.subheader("Analisis perbandingan")
            kiri, kanan = st.columns(2)
            kiri.metric("Iteratif (terburuk)", f"{akhir['Iteratif']:,.0f} ns")
            kanan.metric("Rekursif (terburuk)", f"{akhir['Rekursif']:,.0f} ns")
            st.write(f"Pada {int(akhir['n']):,} film, versi **{cepat}** lebih cepat daripada **{lambat}**. "
                     "Jumlah langkah keduanya sama, jadi kelas waktunya sama, O(log n). Selisih waktu umumnya "
                     "berasal dari biaya pemanggilan fungsi pada versi rekursif. Selisih yang sangat kecil "
                     "bisa berubah karena kondisi komputer.")
        st.download_button("Unduh hasil (CSV)", pd.concat(semua).to_csv(index=False), "perbandingan.csv")

    with st.container(border=True):
        st.subheader("Kelas kompleksitas")
        st.markdown("""
| Algoritma | Terbaik | Rata-rata | Terburuk | Memori tambahan |
|---|---|---|---|---|
| Iteratif | O(1) | O(log n) | O(log n) | O(1) |
| Rekursif | O(1) | O(log n) | O(log n) | O(log n) |
""")
        st.caption("Dari rumus T(n) = T(n/2) + 1: tiap langkah, data yang tersisa tinggal setengah.")
