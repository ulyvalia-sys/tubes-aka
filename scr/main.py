import csv
import time
from pathlib import Path

from binary_search import binary_search

ROOT = Path(__file__).resolve().parent.parent
DATASET = ROOT / "data" / "movie.csv"
HASIL = ROOT / "hasil_pengujian" / "hasil.csv"


def muat_data():
    with open(DATASET, encoding="utf-8", newline="") as f:
        data = list(csv.DictReader(f))
    for film in data:
        film["movieId"] = int(film["movieId"])
    data.sort(key=lambda film: film["movieId"])
    return data


def uji(data):
    ukuran = [n for n in (1000, 5000, 10000, 20000) if n < len(data)]
    ukuran.append(len(data))
    ulang = 100_000
    baris = []
    for n in ukuran:
        bagian = data[:n]
        target = bagian[-1]["movieId"] + 1  # ID tidak ada = kasus terburuk
        mulai = time.perf_counter_ns()
        for _ in range(ulang):
            _, langkah = binary_search(bagian, target)
        rata = (time.perf_counter_ns() - mulai) / ulang
        baris.append([n, langkah, round(rata, 1)])

    HASIL.parent.mkdir(exist_ok=True)
    with open(HASIL, "w", newline="") as f:
        penulis = csv.writer(f)
        penulis.writerow(["n", "langkah", "waktu_ns"])
        penulis.writerows(baris)

    print("\n     n | langkah | waktu (ns)")
    for n, langkah, rata in baris:
        print(f"{n:6} | {langkah:7} | {rata}")


def main():
    data = muat_data()
    print(f"Jumlah film: {len(data)}")

    masukan = input("Masukkan movieId: ").strip()
    if not masukan.isdigit():
        print("movieId harus berupa angka.")
        return

    film, langkah = binary_search(data, int(masukan))
    if film:
        print(f"Judul : {film['title']}")
        print(f"Genre : {film['genres']}")
    else:
        print("Film tidak ditemukan.")
    print(f"Langkah: {langkah}")

    uji(data)


if __name__ == "__main__":
    main()