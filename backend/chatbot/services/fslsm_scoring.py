def hitung_fslsm(answers, questions):

    hasil = {
        "active_reflective": 0,
        "sensing_intuitive": 0,
        "visual_verbal": 0,
        "sequential_global": 0,
    }

    # mapping soal
    question_map = {q["id"]: q for q in questions}

    for ans in answers:

        qid = ans.get("question_id")
        score = ans.get("score")

        # ===============================
        # ✅ VALIDASI 3 — soal harus valid
        # ===============================
        if qid not in question_map:
            raise ValueError(f"Soal tidak valid: {qid}")

        # ===============================
        # ✅ VALIDASI 4 — score hanya ±1
        # ===============================
        if score not in [1, -1]:
            raise ValueError("Nilai jawaban tidak valid")

        dimensi = question_map[qid]["dimension"]

        hasil[dimensi] += score

    return hasil