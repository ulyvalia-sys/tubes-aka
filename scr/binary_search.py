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

def binary_search_rekursif(data, target, kiri=0, kanan=None, langkah=0):
    """data harus sudah urut berdasarkan movieId."""
    if kanan is None:
        kanan = len(data) - 1
    if kiri > kanan:
        return None, langkah
    langkah += 1
    tengah = (kiri + kanan) // 2
    id_tengah = data[tengah]["movieId"]
    if id_tengah == target:
        return data[tengah], langkah
    if id_tengah < target:
        return binary_search_rekursif(data, target, tengah + 1, kanan, langkah)
    return binary_search_rekursif(data, target, kiri, tengah - 1, langkah)
