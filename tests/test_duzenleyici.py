"""Yalnızca test için oluşturulan geçici dosyalarla çalışır."""

import unittest
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from main import islem_yap, main
from src.analiz import istatistik, kategori_bul
from src.duzenleyici import DosyaDuzenleyici
from src.rapor import rapor_yaz


class DuzenlemeTesti(unittest.TestCase):
    """Her deneyi bağımsız bir klasörde başlatır."""

    def setUp(self):
        """Boş bir çalışma alanı hazırlar."""
        gecici = TemporaryDirectory()
        self.addCleanup(gecici.cleanup)
        self.yol = Path(gecici.name).resolve()
        self.duzen = DosyaDuzenleyici(self.yol)
        self.notlar = self.yol / "notlar.txt"
        self.hedef = self.yol / "Belgeler" / "notlar.txt"

    def test_kategori(self):
        """Büyük harf, birden fazla nokta ve uzantısız adı sınar."""
        self.assertEqual(kategori_bul(Path("a.b.JPG")), "Resimler")
        self.assertEqual(kategori_bul(Path("not")), "Diğer")
        self.assertEqual(kategori_bul(Path("ders.xyz")), "Diğer")

    def test_gecersiz(self):
        """Boş yolları, dosyaları ve bulunmayan klasörleri reddeder."""
        self.notlar.touch()
        for yol in ("", self.notlar, self.yol / "yok"):
            with self.assertRaises(ValueError):
                DosyaDuzenleyici(yol)

    def test_bos(self):
        """Boş klasörde plan ve rapor oluşmadığını doğrular."""
        self.assertEqual(self.duzen.planla(), [])
        with self.assertRaises(ValueError):
            rapor_yaz(self.duzen)

    def test_onizleme(self):
        """Önizleme klasör açmaz; alt klasör ve gizli adlar hariçtir."""
        self.notlar.write_bytes(b"abc")
        (self.yol / ".gizli").touch()
        (self.yol / "alt").mkdir()
        (self.yol / "alt" / "ders.txt").touch()
        self.assertEqual(istatistik(self.duzen.planla()), ({"Belgeler": 1}, 3))
        self.assertFalse(self.hedef.parent.exists())

    def test_iptal(self):
        """Boş yanıt taşımaya izin vermez."""
        self.notlar.touch()
        with patch("builtins.input", return_value=""), redirect_stdout(
                StringIO()):
            islem_yap("4", self.duzen)
        self.assertTrue(self.notlar.exists())
        self.assertFalse(self.hedef.exists())

    def test_cakisma(self):
        """Hedefte aynı ad varsa iki içeriği de korur."""
        self.notlar.write_bytes(b"yeni")
        plan = self.duzen.planla()
        self.hedef.parent.mkdir()
        self.hedef.write_bytes(b"eski")
        self.duzen.uygula(plan)
        self.assertEqual(self.notlar.read_bytes(), b"yeni")
        self.assertEqual(self.hedef.read_bytes(), b"eski")
        self.assertFalse(self.duzen.geri_plani)

    def test_hedef_degisti(self):
        """Önizlemede atlanacak dosya, hedefi boşalınca taşınmaz."""
        self.notlar.touch()
        self.hedef.parent.mkdir()
        self.hedef.touch()

        def yanit(soru):
            """Kullanıcı onay verirken hedefin değişmesini canlandırır."""
            self.hedef.rename(self.hedef.parent / "eski.txt")
            return "e"

        with patch("builtins.input", yanit), redirect_stdout(StringIO()):
            islem_yap("4", self.duzen)
        self.assertTrue(self.notlar.exists())
        self.assertFalse(self.hedef.exists())

    def test_geri(self):
        """Geri almanın dosya içeriğini koruduğunu doğrular."""
        self.notlar.write_bytes(b"abc")
        self.duzen.uygula(self.duzen.planla())
        self.assertEqual(self.hedef.read_bytes(), b"abc")
        self.duzen.uygula(self.duzen.geri_plani, geri=True)
        self.assertEqual(self.notlar.read_bytes(), b"abc")
        self.assertFalse(self.duzen.geri_plani)

    def test_degisim(self):
        """Taşındıktan sonra değişen bir dosyayı geri taşımaz."""
        self.notlar.touch()
        self.duzen.uygula(self.duzen.planla())
        self.hedef.write_bytes(b"yeni")
        self.duzen.uygula(self.duzen.geri_plani, geri=True)
        self.assertTrue(self.hedef.exists())
        self.assertFalse(self.notlar.exists())

    def test_eksilen(self):
        """Kaynak taşınmış olsa bile diğer dosyaları işler."""
        self.notlar.touch()
        (self.yol / "resim.png").touch()
        plan = self.duzen.planla()
        self.notlar.rename(self.yol / "baska.txt")
        sonuc = self.duzen.uygula(plan)
        self.assertEqual(sonuc[0], "Taşındı: 1 | Atlandı: 1")

    def test_dolu_klasor_adi(self):
        """Kategori adında bir dosya varsa onu değiştirmez."""
        self.notlar.touch()
        self.hedef.parent.write_bytes(b"engel")
        self.duzen.uygula(self.duzen.planla())
        self.assertTrue(self.notlar.exists())
        self.assertEqual(self.hedef.parent.read_bytes(), b"engel")

    def test_rapor(self):
        """Türkçe raporun içeriğini ve tarama dışında kaldığını sınar."""
        self.notlar.touch()
        self.duzen.uygula(self.duzen.planla())
        rapor = rapor_yaz(self.duzen)
        metin = rapor.read_text(encoding="utf-8")
        self.assertIn("Taşındı: 1", metin)
        self.assertEqual(self.duzen.planla(), [])

    def test_menu(self):
        """Hatalı seçimden sonra menü kullanılabilir kalır."""
        ekran = StringIO()
        yanit = ["x", "3", "1", str(self.yol), "4", "0"]
        with patch("builtins.input", side_effect=yanit):
            with redirect_stdout(ekran):
                main()
        self.assertIn("Dosya bulunamadı.", ekran.getvalue())
