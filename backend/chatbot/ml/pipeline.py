class MLNotReadyError(Exception):
    pass


def run_pipeline(df):
    """
    Pipeline ML utama.
    Akan diisi setelah model selesai.
    """
    raise MLNotReadyError(
        "Pipeline ML belum diimplementasikan."
    )