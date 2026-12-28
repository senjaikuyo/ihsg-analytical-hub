"""Tampilkan PIN untuk form Telegram di halaman Setelan."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from api.telegram_form import pin  # noqa: E402

print(f"\nPIN IHSG Hub: {pin()}\n")
