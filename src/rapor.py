"""Son işlemin sonucunu seçilen klasörde ayrı bir TXT dosyasına yazar."""

from datetime import datetime

from src.duzenleyici import baglanti_mi


def rapor_yaz(duzenleyici):
    """Raporu, mevcut dosyaları değiştirmeden oluşturur."""
    if not duzenleyici.sonuc:
        raise ValueError("Önce bir taşıma veya geri alma işlemi yapın.")
    klasor = duzenleyici.klasor / "Düzenleme Raporları"
    if baglanti_mi(klasor) or baglanti_mi(klasor.parent):
        raise ValueError("Bağlantı içine rapor yazılamaz.")
    klasor.mkdir(exist_ok=True)
    zaman = datetime.now().strftime("%Y-%m-%d_%H-%M-%S_%f")
    hedef = klasor / f"rapor_{zaman}.txt"
    with hedef.open("x", encoding="utf-8") as dosya:
        dosya.write("\n".join(duzenleyici.sonuc) + "\n")
    return hedef
