def interpretasi_fslsm(skor):

    def interpret_dimensi(nilai, pos_label, neg_label):
        if nilai > 0:
            return pos_label
        elif nilai < 0:
            return neg_label
        else:
            return "Seimbang"

    hasil = {
        "processing": interpret_dimensi(skor["active_reflective"], "Active", "Reflective"),
        "perception": interpret_dimensi(skor["sensing_intuitive"], "Sensing", "Intuitive"),
        "input": interpret_dimensi(skor["visual_verbal"], "Visual", "Verbal"),
        "understanding": interpret_dimensi(skor["sequential_global"], "Sequential", "Global"),
    }

    return hasil

def deskripsi_gaya(hasil):

    return f"""
Siswa cenderung memiliki gaya belajar:
- Processing: {hasil['processing']}
- Perception: {hasil['perception']}
- Input: {hasil['input']}
- Understanding: {hasil['understanding']}
"""