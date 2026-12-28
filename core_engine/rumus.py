"""Rumus screener, sintaksnya mengikuti aplikasi Data Saham Indonesia (datasaham.id), sebagian.

Ditulis sendiri sebagai parser kecil: rumus dari pengguna tidak pernah dijalankan sebagai kode Python.
"""
import math
import re

import numpy as np
import pandas as pd

WAKTU = {"daily": "D", "weekly": "W", "monthly": "M"}
KOLOM = {"open": "Open", "high": "High", "low": "Low", "close": "Close", "price": "Close",
         "volume": "Volume", "vol": "Volume"}
SINGKAT = {"stok": "stoch_k", "stod": "stoch_d", "stochk": "stoch_k", "stochd": "stoch_d",
           "macdh": "macd_histogram", "highest": "hhv", "lowest": "llv"}
# nama fungsi -> parameter bawaan
FUNGSI = {"sma": (20,), "ema": (20,), "rsi": (14,), "hhv": (20,), "llv": (20,),
          "stoch_k": (15, 3), "stoch_d": (15, 3, 3),
          "macd": (), "macd_signal": (), "macd_histogram": ()}
SATUAN = {"k": 1e3, "m": 1e6, "b": 1e9, "t": 1e12}
TOKEN = re.compile(r"""\s*(?:
    (?P<angka>\d+(?:\.\d+)?)(?P<satuan>[kmbtKMBT](?![A-Za-z0-9_]))?
  | (?P<teks>"[^"]*"|'[^']*')
  | (?P<nama>[A-Za-z_][A-Za-z0-9_]*)
  | (?P<op>>=|<=|==|!=|[-+*/()<>,])
)""", re.X)


class SalahRumus(ValueError):
    pass


def pecah(rumus):
    hasil, i = [], 0
    rumus = rumus.replace("\u201c", '"').replace("\u201d", '"').replace("\u2018", "'").replace("\u2019", "'")
    while rumus[i:].strip():
        m = TOKEN.match(rumus, i)
        if not m:
            raise SalahRumus(f"Tidak paham di bagian: {rumus[i:].strip()[:20]}")
        i = m.end()
        if m["angka"]:
            hasil.append(("angka", float(m["angka"]) * SATUAN.get((m["satuan"] or "").lower(), 1)))
        elif m["teks"]:
            hasil.append(("teks", m["teks"][1:-1]))
        elif m["nama"]:
            hasil.append(("nama", m["nama"].lower()))
        else:
            hasil.append(("op", m["op"]))
    return hasil


class Saham:
    """Data satu saham, dengan hasil hitungan yang diingat."""

    def __init__(self, kode, nama, harian):
        self.kode, self.nama = kode, nama
        self._bingkai = {"D": harian}
        self._deret = {}

    def bingkai(self, waktu):
        if waktu not in self._bingkai:
            aturan = {"W": "W-FRI", "M": "ME"}[waktu]
            self._bingkai[waktu] = self._bingkai["D"].resample(aturan).agg(
                {"Open": "first", "High": "max", "Low": "min", "Close": "last", "Volume": "sum"}).dropna(subset=["Close"])
        return self._bingkai[waktu]

    def deret(self, waktu, nama, sumber, angka):
        kunci = (waktu, nama, sumber, angka)
        if kunci not in self._deret:
            self._deret[kunci] = hitung(self.bingkai(waktu), nama, sumber, angka)
        return self._deret[kunci]


def hitung(df, nama, sumber, angka):
    if nama in KOLOM:
        return df[KOLOM[nama]]
    tutup = df["Close"]
    if nama == "value":
        return tutup * df["Volume"]  # perkiraan: harga penutupan x volume
    if nama == "change_percent":
        return tutup.pct_change(fill_method=None) * 100
    asal = df[KOLOM[sumber]] if sumber else tutup
    if nama == "sma":
        return asal.rolling(angka[0]).mean()
    if nama == "ema":
        return asal.ewm(span=angka[0], adjust=False, min_periods=angka[0]).mean()
    if nama == "hhv":
        return (df[KOLOM[sumber]] if sumber else df["High"]).rolling(angka[0]).max()
    if nama == "llv":
        return (df[KOLOM[sumber]] if sumber else df["Low"]).rolling(angka[0]).min()
    if nama == "rsi":  # cara Wilder, sama dengan TradingView
        beda = tutup.diff()
        rata = lambda x: x.ewm(alpha=1 / angka[0], adjust=False, min_periods=angka[0]).mean()
        naik, turun = rata(beda.clip(lower=0)), rata(-beda.clip(upper=0))
        return 100 - 100 / (1 + naik / turun)
    if nama in ("stoch_k", "stoch_d"):
        bawah, atas = df["Low"].rolling(angka[0]).min(), df["High"].rolling(angka[0]).max()
        k = (100 * (tutup - bawah) / (atas - bawah).replace(0, np.nan)).rolling(angka[1]).mean()
        return k if nama == "stoch_k" else k.rolling(angka[2]).mean()
    macd = tutup.ewm(span=12, adjust=False).mean() - tutup.ewm(span=26, adjust=False).mean()
    sinyal = macd.ewm(span=9, adjust=False).mean()
    return {"macd": macd, "macd_signal": sinyal, "macd_histogram": macd - sinyal}[nama]


# Nilai None berarti "tidak bisa dihitung" (data kurang); saham seperti itu tidak pernah cocok.
def _aman(f, *nilai):
    if any(v is None for v in nilai):
        return None
    hasil = f(*nilai)
    return None if isinstance(hasil, float) and not math.isfinite(hasil) else hasil


def _bagi(a, b):
    return None if b == 0 else a / b


HITUNG = {"+": lambda a, b: a + b, "-": lambda a, b: a - b, "*": lambda a, b: a * b, "/": _bagi}
BANDING = {">": lambda a, b: a > b, "<": lambda a, b: a < b, ">=": lambda a, b: a >= b,
           "<=": lambda a, b: a <= b, "==": lambda a, b: a == b, "!=": lambda a, b: a != b}


class Parser:
    def __init__(self, rumus):
        if len(rumus) > 2000:
            raise SalahRumus("Rumus terlalu panjang (maksimal 2000 huruf).")
        self.t = pecah(rumus)
        self.i = 0

    def intip(self, maju=0):
        return self.t[self.i + maju] if self.i + maju < len(self.t) else (None, None)

    def ambil(self, *nilai):
        jenis, isi = self.intip()
        if jenis in ("op", "nama") and isi in nilai:
            self.i += 1
            return isi
        return None

    def wajib(self, nilai):
        if not self.ambil(nilai):
            raise SalahRumus(f"Kurang '{nilai}' {self.dekat()}")

    def dekat(self):
        isi = self.intip()[1]
        return "di akhir rumus" if isi is None else f"di dekat '{isi:g}'" if isinstance(isi, float) else f"di dekat '{isi}'"

    def baca(self):
        if not self.t:
            raise SalahRumus("Rumusnya masih kosong.")
        hasil = self.atau((0, "D"))
        if self.i < len(self.t):
            raise SalahRumus(f"Tidak paham {self.dekat()}. Mungkin kurang 'and'.")
        return hasil

    # ktx = (mundur berapa candle, rentang waktu)
    def atau(self, ktx):
        kiri = self.dan(ktx)
        while self.ambil("or"):
            a, b = kiri, self.dan(ktx)
            kiri = lambda s, a=a, b=b: bool(a(s)) or bool(b(s))
        return kiri

    def dan(self, ktx):
        kiri = self.bukan(ktx)
        while self.ambil("and"):
            a, b = kiri, self.bukan(ktx)
            kiri = lambda s, a=a, b=b: bool(a(s)) and bool(b(s))
        return kiri

    def bukan(self, ktx):
        if self.ambil("not"):
            a = self.bukan(ktx)
            return lambda s: None if (v := a(s)) is None else not v
        return self.banding(ktx)

    def banding(self, ktx):
        a = self.jumlah(ktx)
        terbalik = self.intip() == ("nama", "not") and self.intip(1) == ("nama", "contains")
        if terbalik:
            self.i += 1
        if self.ambil("contains"):
            b = self.jumlah(ktx)
            return lambda s: _aman(lambda x, y: (str(y) in str(x)) != terbalik, a(s), b(s))
        op = self.ambil(*BANDING)
        if not op:
            return a
        b = self.jumlah(ktx)

        def banding(s):
            try:
                return _aman(BANDING[op], a(s), b(s))
            except TypeError:
                raise SalahRumus("Teks tidak bisa dibandingkan dengan angka.")
        return banding

    def jumlah(self, ktx):
        kiri = self.kali(ktx)
        while op := self.ambil("+", "-"):
            kiri = self.gabung(op, kiri, self.kali(ktx))
        return kiri

    def kali(self, ktx):
        kiri = self.satu(ktx)
        while op := self.ambil("*", "/"):
            kiri = self.gabung(op, kiri, self.satu(ktx))
        return kiri

    def gabung(self, op, a, b):
        def jalan(s):
            try:
                return _aman(HITUNG[op], a(s), b(s))
            except TypeError:
                raise SalahRumus("Teks tidak bisa dihitung.")
        return jalan

    def satu(self, ktx):
        jenis, isi = self.intip()
        if jenis in ("angka", "teks"):
            self.i += 1
            return lambda s: isi
        if self.ambil("-"):
            a = self.satu(ktx)
            return lambda s: _aman(lambda x: -x, a(s))
        if self.ambil("("):
            a = self.atau(ktx)
            self.wajib(")")
            return a
        if jenis != "nama":
            raise SalahRumus(f"Tidak paham {self.dekat()}")
        self.i += 1
        mundur, waktu = ktx
        if m := re.fullmatch(r"prev(?:_?(\d{1,3}))?", isi):
            return self.satu((mundur + int(m[1] or 1), waktu))
        if isi == "current":
            return self.satu(ktx)
        if isi in WAKTU:
            return self.satu((mundur, WAKTU[isi]))
        if isi == "code":
            return lambda s: s.kode
        if isi == "name":
            return lambda s: s.nama
        return self.data(isi, (mundur, waktu))

    def data(self, nama, ktx):
        mundur, waktu = ktx
        angka, sumber = None, None
        if m := re.fullmatch(r"(sma|ema)(\d{1,3})", nama):
            nama, angka = m[1], (int(m[2]),)
        nama = SINGKAT.get(nama, nama)
        if nama in FUNGSI:
            if self.ambil("("):
                if self.intip()[0] == "teks":
                    sumber = str(self.intip()[1]).lower()
                    self.i += 1
                    if sumber not in KOLOM:
                        raise SalahRumus(f"'{sumber}' belum didukung di dalam {nama}(). Pakai close, open, high, low, atau volume.")
                    self.ambil(",")
                isi = []
                while not self.ambil(")"):
                    jenis, nilai = self.intip()
                    if jenis != "angka" or not 1 <= nilai <= 500 or nilai != int(nilai):
                        raise SalahRumus(f"Angka di {nama}() harus bulat, 1 sampai 500.")
                    isi.append(int(nilai))
                    self.i += 1
                    self.ambil(",")
                if len(isi) > len(FUNGSI[nama]):
                    raise SalahRumus(f"Parameter {nama}() terlalu banyak.")
                angka = tuple(isi) + FUNGSI[nama][len(isi):]
            angka = FUNGSI[nama] if angka is None else angka
        elif nama not in KOLOM and nama not in ("value", "change_percent", "changepercent"):
            raise SalahRumus(f"'{nama}' belum didukung.")
        if nama == "changepercent":
            nama = "change_percent"
        angka = angka or ()

        def jalan(s):
            deret = s.deret(waktu, nama, sumber, angka)
            if len(deret) <= mundur:
                return None
            nilai = deret.iat[-1 - mundur]
            return None if pd.isna(nilai) else float(nilai)
        return jalan


def susun(rumus):
    """Ubah teks rumus jadi fungsi(Saham) -> True/False."""
    try:
        uji = Parser(rumus).baca()
    except RecursionError:
        raise SalahRumus("Kurungnya terlalu dalam.")
    return lambda saham: uji(saham) is True
