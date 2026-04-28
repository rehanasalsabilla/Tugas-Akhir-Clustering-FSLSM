def rekomendasi_dari_fslsm(gaya):

    rekomendasi = []

    # INPUT
    if gaya["input"] == "Visual":
        rekomendasi.append("Gunakan video, diagram, dan infografis")
    elif gaya["input"] == "Verbal":
        rekomendasi.append("Gunakan teks, buku, dan penjelasan tertulis")

    # PROCESSING
    if gaya["processing"] == "Active":
        rekomendasi.append("Belajar dengan praktik langsung dan diskusi")
    elif gaya["processing"] == "Reflective":
        rekomendasi.append("Luangkan waktu untuk berpikir dan memahami konsep")

    # PERCEPTION
    if gaya["perception"] == "Sensing":
        rekomendasi.append("Fokus pada contoh nyata dan aplikasi praktis")
    elif gaya["perception"] == "Intuitive":
        rekomendasi.append("Eksplorasi konsep dan ide abstrak")

    # UNDERSTANDING
    if gaya["understanding"] == "Sequential":
        rekomendasi.append("Belajar secara bertahap dan terstruktur")
    elif gaya["understanding"] == "Global":
        rekomendasi.append("Mulai dari gambaran besar sebelum detail")

    return rekomendasi


def rekomendasi_dari_cluster(cluster):

    mapping = {
        0: "Kelompok ini cenderung belajar efektif dengan pendekatan visual dan praktik.",
        1: "Kelompok ini lebih cocok dengan pendekatan teoritis dan reflektif.",
        2: "Kelompok ini fleksibel dan dapat menggunakan kombinasi metode belajar."
    }

    return mapping.get(cluster, "Tidak ada rekomendasi khusus untuk cluster ini")


def generate_rekomendasi(gaya, cluster):

    return {
        "format_belajar": rekomendasi_dari_fslsm(gaya),
        "strategi": rekomendasi_dari_cluster(cluster),
        "tips": "Kombinasikan metode belajar sesuai preferensi untuk hasil optimal"
    }