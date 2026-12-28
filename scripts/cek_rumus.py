"""Uji mesin rumus:  .venv\\Scripts\\python scripts/cek_rumus.py"""
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from core_engine.rumus import SalahRumus, Saham, susun  # noqa: E402

indeks = pd.bdate_range("2026-01-05", periods=10)
tutup = [100, 102, 104, 106, 108, 110, 112, 114, 100, 110]
s = Saham("ABCD", "Contoh Tbk", pd.DataFrame({"Open": [100] * 8 + [115, 98], "High": [x + 2 for x in tutup],
                                              "Low": [x - 2 for x in tutup], "Close": tutup, "Volume": [1000] * 10}, index=indeks))

for rumus, harapan in [
    ("close == 110 and prev close == 100 and prev2 close == 114 and prev_2 close == 114", True),
    ("prev(close - open) == -15", True),
    ("sma(2) == 105 and sma2 == 105 and sma(\"volume\", 3) == 1000", True),
    ("weekly close == 110 and prev weekly close == 108 and weekly high == 116", True),
    ("value > 100k and value < 1b and price > 60", True),
    ("code not contains \"_\" and name contains \"Tbk\"", True),
    ("prev close < prev open*0.97 and open < prev close and close > prev close+(prev open- prev close)/2", True),
    ("not close > 100 or close > 1m", False),
    ("sma(50) > 0", False),
    ("not sma(50) > 0", False),
]:
    assert susun(rumus)(s) is harapan, rumus

for salah in ["", "close >", "__import__('os')", "close.real > 1", "foo > 1", "sma(9999) > 1", "close > 1 close < 2",
              "(" * 900 + "1" + ")" * 900]:
    try:
        susun(salah)
    except SalahRumus:
        continue
    raise AssertionError(f"seharusnya ditolak: {salah[:30]}")
print("rumus: semua uji lolos")
