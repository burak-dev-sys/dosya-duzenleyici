# Otomatik Dosya Düzenleyici

Programlama 1 · 2026–2027 Güz · Burak Demir

[Proje raporu (5 sayfa)](docs/Proje-Raporu.pdf) ·
[Sunum (PDF)](docs/Sunum.pdf) · [Sunum (PowerPoint)](docs/Sunum.pptx) ·
[Yedek demo](docs/demo/)

Bir klasörde biriken ders notlarını, fotoğrafları ve diğer dosyaları
uzantılarına göre ayıran Türkçe konsol uygulaması. Kullanıcı önce taşıma
planını görür. Hedefte aynı adlı bir dosya varsa iki kopya da korunur.

## Kurulum ve ilk deneme

Windows 10/11 ve Python **3.12 veya üzeri** gerekir. Uygulama yalnızca
standart kütüphaneyi kullanır. İnternet ve paket kurulumu gerekmez.
GitHub'dan **Code → Download ZIP** ile indirip arşivi yazılabilir bir
klasöre çıkarın. `main.py` bulunan klasörde terminal açın:

```powershell
py -V
py main.py
```

`py` bulunamazsa `python --version` ve `python main.py` komutlarını deneyin.
İlk denemede `8` yazıp Enter'a basın. Her deneme `ornekler/` altında
ayrı bir `demo-...` klasörü açar. Örnekler uzantıları farklı kısa metin
dosyalarıdır; film, resim veya PDF içeriği taşımazlar.

1. `2` ile boyutlara, `5` ile kategori sayılarına bakın.
2. `3` ile planı görüntüleyin. `notlar.txt` iki yerde bulunduğu için atlanır.
3. `4` ve `h` ile iptali deneyin. Sonra `4` ve `e` ile onaylayın.
4. `6` ile işlem kaydını seçilen klasörün `Düzenleme Raporları/` dizinine yazın.
5. `7` ve `e` ile geri alın. `5` ile yedi dosyayı tekrar sayın. `0` ile çıkın.

### Örnek çıktı

```text
Toplam: 7 dosya | 119 bayt
Taşındı: 6 | Atlandı: 1
Tamam: afis.JPG -> Resimler\afis.JPG
Atlandı: notlar.txt | Hedefte aynı ad var
Tamam: veri.xyz -> Diğer\veri.xyz
Geri alındı: 6 | Atlandı: 0
```

![Örnek çalışmada altı dosya taşındı, notlar.txt atlandı](docs/demo/05-sonuc.png)

Yedek görseller, örnek klasörde çalıştırılan konsol uygulamasının giriş ve
çıkışlarından sunum için oluşturuldu. Adımlar sırasıyla
[başlangıç](docs/demo/01-baslangic.png), [sayım](docs/demo/02-sayim.png),
[önizleme](docs/demo/03-plan.png), [iptal](docs/demo/04-iptal.png),
[taşıma](docs/demo/05-sonuc.png), [rapor](docs/demo/06-rapor.png),
[geri alma](docs/demo/07-geri-al.png) ve [son kontrol](docs/demo/08-kontrol.png).

## Kendi klasörümde nasıl kullanırım?

Önce yedek alın. `1` ile klasör yolunu girin, `3` ile taşıma planına
bakın. `4` güncel planı yeniden gösterir. Sadece `e` veya `evet`
yanıtı taşıma başlatır. Proje ve sistem klasörlerini düzenlemeyin.

- Son uzantı küçük harfe çevrilir. Belgeler, Resimler, Videolar, Müzikler
  ve Arşivler dışındaki uzantılar ile uzantısız dosyalar **Diğer**'e gider.
  Dosya içeriği analiz edilmez.
- Alt klasörler, bağlantılar, noktayla başlayan adlar, gizli ve sistem
  dosyaları ile kategori adlarına ayrılan yollar taramaya katılmaz.
- Hedef doluysa üzerine yazılmaz. Bir dosyanın kimliği, boyutu veya
  son değişiklik zamanı değişirse o dosya atlanır. İşlem sırasında
  seçilen klasörü başka bir programla değiştirmeyin.
- `5` yalnızca o anda üst düzeyde kalan dosyaları sayar. `6` son işlemi
  kaydeder. Rapor, dosya adlarını içerir; paylaşmadan önce inceleyin.
- `7` aynı oturumdaki son başarılı grubun yerlerini geri yükler. Yeniden
  düzenleme, klasör değiştirme veya çıkış bu listeyi yeniler ya da kapatır.
  Oluşturulan boş klasörler ve raporlar korunur. Geri alma yedekleme sağlamaz.

## Ekip, görevler ve mimari

**Burak Demir · bireysel proje.** Konu, uygulama, test, rapor ve sunumdan
sorumludur. Yapay zekâ desteği: OpenCode üzerinden GPT-6.3 Astra ile proje
tasarımı, kod, test, hata giderme, Git işlemleri ve belgelerin hazırlanması.

- `main.py`: menü, girdi doğrulama, önizleme ve kullanıcı onayı.
- `src/analiz.py`: `kategori_bul`, `istatistik` ve uzantı sözlüğü.
- `src/duzenleyici.py`: `DosyaDuzenleyici`, dosya kontrolleri, taşıma ve geri alma.
- `src/demo.py`: `ornek_hazirla` ile bağımsız örnek klasör.
- `src/rapor.py`: `rapor_yaz` ile zaman damgalı TXT çıktısı.
- `tests/test_duzenleyici.py`: `unittest` ile geçici klasörlerde 13 sınama.

```powershell
py -m unittest discover -s tests -v
```
