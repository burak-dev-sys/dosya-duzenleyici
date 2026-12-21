"""Dosya adlarını sınıflandırır ve listedeki dosyaları sayar."""

KATEGORILER = {
    "Belgeler": (".pdf", ".txt", ".docx", ".xlsx", ".pptx", ".csv"),
    "Resimler": (".jpg", ".jpeg", ".png", ".gif", ".webp"),
    "Videolar": (".mp4", ".avi", ".mov", ".mkv"),
    "Müzikler": (".mp3", ".wav", ".flac"),
    "Arşivler": (".zip", ".rar", ".7z", ".gz"),
}


def kategori_bul(dosya):
    """Son uzantıya göre klasör adını döndürür."""
    uzanti = dosya.suffix.lower()
    for kategori, uzantilar in KATEGORILER.items():
        if uzanti in uzantilar:
            return kategori
    return "Diğer"


def istatistik(plan):
    """Her hedef klasörün dosya sayısını ve toplam bayt sayısını verir."""
    sayilar = {}
    toplam = 0
    for kaynak, hedef, bilgi in plan:
        kategori = hedef.parent.name
        sayilar[kategori] = sayilar.get(kategori, 0) + 1
        toplam += bilgi.st_size
    return sayilar, toplam
