"""Kişisel dosyalara gerek kalmadan denenebilen bir örnek oluşturur."""

from pathlib import Path
from tempfile import mkdtemp

from src.duzenleyici import baglanti_mi


def ornek_hazirla():
    """Her çağrıda yedi dosya ve bir ad çakışması içeren yeni klasör üretir."""
    ana = Path(__file__).resolve().parent.parent / "ornekler"
    if baglanti_mi(ana):
        raise ValueError("Örnek klasörü bağlantı olamaz.")
    ana.mkdir(exist_ok=True)
    klasor = Path(mkdtemp(prefix="demo-", dir=ana))
    adlar = ["afis.JPG", "ders.pdf", "muzik.mp3", "notlar.txt",
             "paket.zip", "tanitim.mp4", "veri.xyz"]
    for ad in adlar:
        (klasor / ad).write_text("Deneme: " + ad, encoding="utf-8")
    (klasor / "Belgeler").mkdir()
    eski = klasor / "Belgeler" / "notlar.txt"
    eski.write_text("Korunacak eski notlar", encoding="utf-8")
    return klasor
