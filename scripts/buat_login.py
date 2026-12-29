"""Buat atau ganti akun login (satu akun). Sandi diketik di terminal dan tidak disimpan, hanya sidiknya.

    python scripts/buat_login.py
"""
import getpass
import secrets
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from werkzeug.security import generate_password_hash

from api.telegram_form import simpan_env


def main():
    nama = input("Nama pengguna: ").strip()
    sandi = getpass.getpass("Kata sandi (minimal 10 karakter, tidak tampil saat diketik): ")
    if not nama or len(sandi) < 10:
        sys.exit("Belum disimpan: nama kosong atau sandi kurang dari 10 karakter.")
    if getpass.getpass("Ulangi kata sandi: ") != sandi:
        sys.exit("Belum disimpan: sandinya tidak sama.")
    simpan_env({"LOGIN_USER": nama, "LOGIN_HASH": generate_password_hash(sandi), "LOGIN_SECRET": secrets.token_hex(32)})
    print("Akun disimpan di .env. Nyalakan ulang server supaya berlaku.")


if __name__ == "__main__":
    main()
