def binary_search(data, target):
    """data harus sudah urut berdasarkan movieId."""
    kiri, kanan = 0, len(data) - 1
    langkah = 0
    while kiri <= kanan:
        langkah += 1
        tengah = (kiri + kanan) // 2
        id_tengah = data[tengah]["movieId"]
        if id_tengah == target:
            return data[tengah], langkah
        if id_tengah < target:
            kiri = tengah + 1
        else:
            kanan = tengah - 1
    return None, langkah
