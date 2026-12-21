"""Tek klasör için önizleme, taşıma ve geri alma işlemleri."""

from pathlib import Path
from stat import FILE_ATTRIBUTE_HIDDEN, FILE_ATTRIBUTE_SYSTEM

from src.analiz import KATEGORILER, kategori_bul


def baglanti_mi(yol):
    """Başka bir yere yönlendiren dosya ve klasörleri tanır."""
    return yol.is_symlink() or yol.is_junction()


def engel(hedef):
    """Taşıma güvenli görünmüyorsa nedenini bildirir."""
    if baglanti_mi(hedef.parent):
        return "Hedef klasör bir bağlantı"
    if hedef.parent.exists() and not hedef.parent.is_dir():
        return "Klasör adı bir dosya tarafından kullanılıyor"
    if hedef.exists() or baglanti_mi(hedef):
        return "Hedefte aynı ad var"
    return ""


def tasi(kaynak, hedef, bilgi):
    """Önizlemeden sonra değişen dosyaları ve dolu hedefleri atlar."""
    if baglanti_mi(kaynak.parent) or baglanti_mi(kaynak):
        return "Kaynak bir bağlantı"
    simdi = kaynak.stat()
    if (bilgi.st_ino != simdi.st_ino or bilgi.st_size != simdi.st_size
            or bilgi.st_mtime_ns != simdi.st_mtime_ns):
        return "Dosya değişti"
    neden = engel(hedef)
    if neden:
        return neden
    hedef.parent.mkdir(exist_ok=True)
    # Windows'ta rename, son anda aynı ad oluşursa da üzerine yazmaz.
    kaynak.rename(hedef)
    return ""


class DosyaDuzenleyici:
    """Bir klasörün düzenleme işlemlerini yönetir."""

    def __init__(self, yol):
        """Boş, geçersiz ve uygulamaya ait yolları reddeder."""
        if not str(yol).strip():
            raise ValueError("Klasör yolu boş olamaz.")
        klasor = Path(yol).expanduser()
        if baglanti_mi(klasor) or not klasor.is_dir():
            raise ValueError("Geçerli bir klasör seçin.")
        self.klasor = klasor.resolve()
        proje = Path(__file__).resolve().parent.parent
        if self.klasor.parent == self.klasor or self.klasor == proje:
            raise ValueError("Sürücü kökünü veya proje klasörünü seçmeyin.")
        if proje in self.klasor.parents:
            if proje / "ornekler" not in self.klasor.parents:
                raise ValueError("Proje içinden yalnız demo klasörü seçin.")
        self.geri_plani = []
        self.sonuc = []

    def planla(self):
        """Alt klasörlere girmeden kaynak, hedef ve dosya bilgisini toplar."""
        plan = []
        # Örneğin "Belgeler" adlı bir dosyayı önce taşırsak plan değişir.
        ayrilan = list(KATEGORILER) + ["Diğer", "Düzenleme Raporları"]
        korunan = [self.klasor / ad for ad in ayrilan]
        gizli = FILE_ATTRIBUTE_HIDDEN | FILE_ATTRIBUTE_SYSTEM
        for dosya in sorted(self.klasor.iterdir()):
            if dosya.name.startswith(".") or baglanti_mi(dosya):
                continue
            if dosya in korunan or not dosya.is_file():
                continue
            bilgi = dosya.stat()
            if getattr(bilgi, "st_file_attributes", 0) & gizli:
                continue
            hedef = self.klasor / kategori_bul(dosya) / dosya.name
            plan.append((dosya, hedef, bilgi))
        return plan

    def uygula(self, plan, geri=False):
        """Onaylanan listeyi işler, başarısız dosyaların nedenini saklar."""
        ters = []
        kalan = []
        satirlar = []
        for kaynak, hedef, bilgi in plan:
            try:
                neden = tasi(kaynak, hedef, bilgi)
            except OSError as hata:
                neden = hata.strerror or "Dosya işlemi başarısız"
            if neden:
                kalan.append((kaynak, hedef, bilgi))
                satirlar.append(f"Atlandı: {kaynak.name} | {neden}")
            else:
                ters.append((hedef, kaynak, bilgi))
                ilk = kaynak.relative_to(self.klasor)
                yer = hedef.relative_to(self.klasor)
                satirlar.append(f"Tamam: {ilk} -> {yer}")
        if geri:
            self.geri_plani = kalan
        elif ters:
            self.geri_plani = ters
        islem = "Geri alındı" if geri else "Taşındı"
        ozet = f"{islem}: {len(ters)} | Atlandı: {len(kalan)}"
        self.sonuc = [ozet] + satirlar
        return self.sonuc
