import pandas as pd
from .models import SkorDimensi
from .ml.pipeline import run_pipeline, MLNotReadyError


def jalankan_komparasi_clustering():

    queryset = list(SkorDimensi.objects.all())

    if len(queryset) < 3:
        return {
            "status": "error",
            "message": "Minimal 3 siswa"
        }

    data = [
        [
            s.active_reflective,
            s.sensing_intuitive,
            s.visual_verbal,
            s.sequential_global
        ]
        for s in queryset
    ]

    df = pd.DataFrame(
        data,
        columns=["ActRef", "SenInt", "VisVer", "SeqGlo"]
    )

    try:
        hasil = run_pipeline(df)

        return {
            "status": "success",
            "users": [s.user_id for s in queryset],
            "result": hasil
        }

    except MLNotReadyError as e:
        return {
            "status": "not_ready",
            "message": str(e)
        }