import os


def tulis_aman(path, teks):
    """Tulis lewat file sementara supaya server tidak pernah membaca file setengah jadi."""
    path.parent.mkdir(parents=True, exist_ok=True)
    sementara = path.with_name(path.name + ".baru")
    sementara.write_text(teks, encoding="utf-8")
    os.replace(sementara, path)
