"""Otomatik Dosya Düzenleyici'nin Türkçe konsol menüsü."""

from src.analiz import istatistik
from src.demo import ornek_hazirla
from src.duzenleyici import DosyaDuzenleyici, engel
from src.rapor import rapor_yaz


def menu(duzenleyici):
    """Etkin klasörü ve kullanılabilir komutları gösterir."""
    ad = duzenleyici.klasor.name if duzenleyici else "seçilmedi"
    print(f"\n  DOSYA DÜZENLEYİCİ  |  Klasör: {ad}")
    print("  1  Klasör seç          2  Dosyaları analiz et")
    print("  3  Önizleme            4  Önizle ve düzenle")
    print("  5  İstatistikler       6  Sonucu TXT'ye yaz")
    print("  7  Geri al             8  Yeni demo oluştur")
    print("  0  Çıkış")
    return input("Seçim: ").strip()


def onay(soru):
    """Yalnızca açık bir evet yanıtını kabul eder."""
    return input(soru + " [e/H]: ").strip().lower() in ("e", "evet")


def klasor_sec(secim, mevcut):
    """Kullanıcının klasörünü veya yeni bir demo klasörünü açar."""
    if mevcut and mevcut.geri_plani:
        if not onay("Klasör değişirse geri alma listesi kapanır. Devam?"):
            return mevcut
    if secim == "8":
        yol = ornek_hazirla()
        print(f"Örnek hazır: ornekler/{yol.name}")
    else:
        yol = input("Klasör yolu: ").strip().strip('"')
    return DosyaDuzenleyici(yol)


def onizle(plan, klasor):
    """Her hedefi ve olası engelleri işlemden önce gösterir."""
    print(f"\nÖNİZLEME  |  {len(plan)} dosya")
    durumlar = []
    for kaynak, hedef, bilgi in plan:
        neden = engel(hedef)
        durumlar.append(neden)
        durum = f"  [Atla: {neden}]" if neden else ""
        ilk = kaynak.relative_to(klasor)
        son = hedef.relative_to(klasor)
        print(f"  {ilk} -> {son}{durum}")
    return durumlar


def incele(secim, plan):
    """Tek tek dosya boyutlarını veya kategori özetini gösterir."""
    if secim == "2":
        for kaynak, hedef, bilgi in plan:
            print(f"  {kaynak.name}: {bilgi.st_size} bayt")
    else:
        sayilar, toplam = istatistik(plan)
        for kategori, adet in sayilar.items():
            print(f"  {kategori}: {adet}")
        print(f"Toplam: {len(plan)} dosya | {toplam} bayt")


def islem_yap(secim, duzenleyici):
    """Seçilen komutu çalıştırır; dosyaları yalnız onayla taşır."""
    if secim == "6":
        yol = rapor_yaz(duzenleyici)
        print("Rapor:", yol.relative_to(duzenleyici.klasor))
        return
    geri = secim == "7"
    plan = duzenleyici.geri_plani if geri else duzenleyici.planla()
    if not plan:
        print("Geri alınacak işlem yok." if geri else "Dosya bulunamadı.")
        return
    if secim in ("2", "5"):
        incele(secim, plan)
        return
    durumlar = onizle(plan, duzenleyici.klasor)
    if secim == "3":
        return
    soru = "Son taşıma geri alınsın mı?" if geri else "Dosyalar taşınsın mı?"
    if not onay(soru):
        print("İptal edildi. Dosyalar yerinde kaldı.")
        return
    if durumlar != [engel(hedef) for kaynak, hedef, bilgi in plan]:
        print("Hedefler değişti. Lütfen yeniden önizleyin.")
        return
    for satir in duzenleyici.uygula(plan, geri):
        print(satir)


def main():
    """Çıkışa kadar menüyü tekrarlar ve kullanıcı hatalarını bildirir."""
    duzenleyici = None
    while True:
        try:
            secim = menu(duzenleyici)
            if secim == "0":
                print("Oturum ve geri alma listesi kapandı.")
                return
            if secim in ("1", "8"):
                duzenleyici = klasor_sec(secim, duzenleyici)
            elif secim not in ("2", "3", "4", "5", "6", "7"):
                print("0 ile 8 arasında bir seçim yapın.")
            elif duzenleyici is None:
                print("Önce 1 ile klasör seçin veya 8 ile demo oluşturun.")
            else:
                islem_yap(secim, duzenleyici)
        except (OSError, ValueError, RuntimeError) as hata:
            print("İşlem yapılamadı:", hata)
        except (EOFError, KeyboardInterrupt):
            print("\nOturum sonlandırıldı.")
            return


if __name__ == "__main__":
    main()
