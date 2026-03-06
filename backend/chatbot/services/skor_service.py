from .fslsm_scoring import hitung_fslsm
from ..models import SkorDimensi
from ..data.ils_questions import ILS_QUESTIONS


def simpan_skor(user, answers):

    # ===============================
    # ✅ VALIDASI 1 — jumlah jawaban
    # ===============================
    if len(answers) != len(ILS_QUESTIONS):
        raise ValueError("Jumlah jawaban tidak lengkap (harus 44 soal)")

    # ===============================
    # ✅ VALIDASI 2 — cegah submit ulang (opsional tapi bagus)
    # ===============================
    if SkorDimensi.objects.filter(user=user).exists():
        raise ValueError("Kuesioner sudah pernah diisi")

    # ===============================
    # HITUNG SKOR FSLSM
    # ===============================
    skor = hitung_fslsm(answers, ILS_QUESTIONS)

    # ===============================
    # SIMPAN DATABASE
    # ===============================
    SkorDimensi.objects.update_or_create(
        user=user,
        defaults=skor
    )

    return skor