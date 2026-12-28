"""Masuk ke Telegram sekali, lalu pilih kanal saham yang mau dihitung.

Nomor, kode masuk, dan sandi diketik di terminal ini saja. Jalankan ulang untuk ganti kanal.
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from core_engine.sebutan import KANAL, SESI, kunci_telegram  # noqa: E402


def main():
    kunci = kunci_telegram()
    if not kunci:
        print("Isi dulu TELEGRAM_API_ID dan TELEGRAM_API_HASH di berkas .env (contoh: .env.example).")
        return
    from telethon.sync import TelegramClient

    SESI.parent.mkdir(exist_ok=True)
    with TelegramClient(str(SESI), *kunci) as klien:  # menanyakan nomor, kode, dan sandi bila perlu
        kanal = [d for d in klien.iter_dialogs() if d.is_channel]
        if not kanal:
            print("Akun ini belum mengikuti kanal atau grup besar apa pun.")
            return
        for i, d in enumerate(kanal, 1):
            print(f"{i:3}. {d.name}")
        jawab = input("\nNomor kanal saham yang mau dihitung, pisahkan dengan koma: ")
        pilih = [kanal[int(n) - 1] for n in jawab.replace(" ", "").split(",") if n.isdigit() and 0 < int(n) <= len(kanal)]
        if not pilih:
            print("Tidak ada yang dipilih. Jalankan lagi.")
            return
        KANAL.write_text(json.dumps([{"id": d.id, "nama": d.name} for d in pilih], ensure_ascii=False), encoding="utf-8")
        print(f"Tersimpan {len(pilih)} kanal. Buka halaman Pantauan.")


if __name__ == "__main__":
    main()
