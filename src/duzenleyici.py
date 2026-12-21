"""Seçilen klasör için bir taşıma planı hazırlar."""

from pathlib import Path
from stat import FILE_ATTRIBUTE_HIDDEN, FILE_ATTRIBUTE_SYSTEM

from src.analiz import kategori_bul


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

    def planla(self):
        """Alt klasörlere girmeden kaynak, hedef ve dosya bilgisini toplar."""
        plan = []
        gizli = FILE_ATTRIBUTE_HIDDEN | FILE_ATTRIBUTE_SYSTEM
        for dosya in sorted(self.klasor.iterdir()):
            if dosya.name.startswith(".") or baglanti_mi(dosya):
                continue
            if not dosya.is_file():
                continue
            bilgi = dosya.stat()
            if getattr(bilgi, "st_file_attributes", 0) & gizli:
                continue
            hedef = self.klasor / kategori_bul(dosya) / dosya.name
            plan.append((dosya, hedef, bilgi))
        return plan
