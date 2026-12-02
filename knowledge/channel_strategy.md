# Yeni kanallar: araştırma ve yol planı (taslak v1, 2026-12-02)

> **Kararlar (2026-12-02):** Kanal A = Ekonomi açıklayıcı (uzun format + Shorts). GTA ViceRushX bu plana dahil değil;
> Kanal B sıfırdan, farklı bir niş (seçim bekliyor).
>
> Durum: **fikir alışverişi aşaması.** Niş ve format kararları kullanıcıyla birlikte verilecek; kararlar bu dosyaya işlenecek,
> sonra üretim adımları bir skill'e (`.claude/skills/`) dönüştürülecek.

## 1. Kaynaklar ve güvenilirlik
- **İki ekran görüntüsü** (X gönderilerinden): "30 günden genç, en çok kazanan İngilizce uzun format kanallar" ve
  "en çok kazanan yeni yüzsüz kanallar (AI hikâye kanalları hariç)". Rakamlar **tahmin** (üçüncü taraf araç), YouTube verisi değil.
- X gönderilerinin metni bu ortamdan okunamadı (x.com ağ izninde yok). Kullanıcı metni yapıştırırsa buraya eklenecek.
- YouTube politikaları: YouTube Help sayfaları (arama sonuçları üzerinden; sayfaların kendisi bu ortamdan açılamadı).

## 2. Ekran görüntülerinden çıkan desenler
**Uyarı: hayatta kalan yanlılığı.** Listeler binlerce yeni kanalın en iyi 80-100'ü. Bir analizde 12 aydan genç 14.335 kanalın
medyan tahmini geliri ayda ~19 $ (VidRush). Yani hedef "listeye girmek" değil, sağlam ve tekrarlanabilir bir sistem kurmak.

| Küme | Örnek kanallar (görüntülerden) | Neden kazanıyor | Bizim için risk |
|---|---|---|---|
| ABD hava / bölgesel haber | American Weather System, Forecast Atlas, Weather Alert Wire, DAILY WEATHER, StatewideNYC | ABD kitlesi, yüksek RPM, sürekli konu | Güncel olmak zorunda; yanlış bilgi riski; günlük emek |
| Ekonomi / para / "X neden böyle" açıklayıcı | economy lives matter, US Explains 168, Real Life Money, Benchmark Data, Civic Scope, Regret Ledger, Finance Stack, Paper Billions | Finans/eğitim RPM en yüksekler arasında | Yatırım tavsiyesi gibi görünmemeli |
| Harita / gelecek / coğrafya | Britain 2050, Lie of the Land, Dead End America, The Hidden Map, World Exposed, UK Skies Uncovered | Grafik + harita = özgün görsel | Veri doğruluğu |
| Havacılık / ulaşım / sistemler | Airline Outlook, Flight Across Canada, Flight Investigator, Last Altitude | Yüksek izlenme süresi, meraklı yetişkin kitle | Kaza anlatımında hassasiyet |
| Tarih / belgesel / uyku belgeseli | Where America Sleeps (1.!), The WW2 Desk, Hollywood Archives, The Forgotten Kiwiland, Ethiopian Bible Decoded | Uzun izlenme süresi (uyku içerikleri saatlerce) | Arşiv görüntü lisansı |
| Suç / bodycam / mahkeme | 1Detail Missing, Alpha Bodycam, Verdict Voltage, Courtroom Alexa, Dispatch Zero, FOIA Logs, TheRavenTapes | Çok yüksek izlenme | **Başkasının görüntüsünü yeniden kullanma (reused content)**, reklam uygunluğu, gerçek kişiler: **kaçınıyoruz** |
| Kraliyet / ünlü dramaları | Royalty Family International, THE WINDSORS, Paris Never Ages | Duygusal hikâye | Uydurma/yanıltıcı iddia riski: **kaçınıyoruz** |
| Çocuk / tekerleme | PeppaPigPlays, Tiki Timo Nursery Rhymes | Dev izlenme | Telif + "çocuklara özel" düşük RPM: **kaçınıyoruz** |

İki listede de görünen kanallar (tutarlı performans): economy lives matter, American Weather System, 1Detail Missing,
TheRavenTapes, Tapes & Numbers, US Explains 168, Ballen Of File. Ortak noktaları: **uzun format, ABD kitlesi, anlatıcı ses + araştırma.**

## 3. Para tarafı (gerçekçi rakamlar)
- **Shorts RPM, uzun formatın ~%3-14'ü** (AIR Media-Tech, 274 kanal). Shorts keşif için, para uzun formatta.
- Uzun format RPM tahminleri: finans ~9-15 $, eğitim ~15-18 $, oyun ~2-4 $ (blog tahminleri, kesin değil).
- **YPP eşikleri (şu an):** 1.000 abone + (son 365 günde 4.000 uzun format izlenme saati **veya** son 90 günde 10 M Shorts izlenmesi).
  500 abone seviyesi: üyelik/Super Thanks (reklam geliri yok).
- **ÖNEMLİ, 1 Şubat 2027:** yeni başvurularda eşik **iki katına çıkıyor**: 8.000 saat veya 20 M Shorts izlenmesi (YouTube Help,
  11 Ağustos 2026 duyurusu; ayrıntıları bazı kaynaklarda çelişkili). İki ayda 4.000 saate yeni kanalla ulaşmak gerçekçi değil;
  **planı 8.000 saate göre kuruyoruz.** 8.000 saat ≈ 10 dk ortalama izlenmeyle ~48.000 tam izlenme; 20 M Shorts'tan çok daha ulaşılabilir.
- Eşik sonrası da **insan incelemesi** var: kanal bütün olarak değerlendirilir.

## 4. Kanal kapanmasın / para kapanmasın: kurallar (zorunlu)
YouTube "inauthentic content" (Temmuz 2025'te "repetitious content"in yeni adı): **seri üretilmiş veya tekrarlayan** içerik para kazanamaz.
"Reused content": başkasının içeriğini anlamlı katkı olmadan kullanmak; telif izninden bağımsız değerlendirilir. AI kullanmak tek başına sorun değil.

1. **Her video özgün senaryo**: aynı metin/kalıbın kelime değiştirilmiş hali yok. Her videoda yeni araştırma, yeni bilgi, kaynaklar açıklamada.
2. **Görselin çoğu bizim ürettiğimiz**: kodla çizilen haritalar, grafikler, zaman çizelgeleri, animasyonlu metin. Stok/kamu malı görüntü
   sadece destek (Pexels/Pixabay lisansı, NASA/NOAA/ABD hükümeti kamu malı, Wikimedia lisansı kayıtlı). Başkasının YouTube videosu **asla.**
3. **Statik görsel + AI ses + başka bir şey yok** formatı yasak (en çok demonetize edilen tip).
4. **Şablon var, kopya yok**: aynı intro/outro kalıbı serbest; ama yapı, uzunluk, görsel dil videodan videoya değişmeli.
5. **Yükleme temposu**: uzun format haftada 2-3, Shorts günde 1-2. Bir günde 10 video basmak spam sinyali.
6. **Bilgi doğruluğu**: her iddiaya kaynak, onaylı / iddia / söylenti etiketi (zaten `facts.md` kuralımız). Sağlık, seçim, finans tavsiyesi yok.
7. **Başlık / küçük resim videoda olanı vaat etmeli** (yanıltıcı metadata = spam politikası).
8. **AI açıklaması**: gerçekçi görünen sentetik insan/olay görüntüsü kullanırsak "altered or synthetic content" kutusu işaretlenir.
   Biz gerçekçi sahte görüntü üretmiyoruz; AI anlatıcı ses için genelde gerekmez ama gerçek bir kişinin sesini taklit etmeyiz.
9. **Müzik**: sadece YouTube Ses Kütüphanesi / lisanslı müzik.
10. **İki kanal birbirinin kopyası olmaz**, aynı videoyu iki kanala yüklemeyiz. Sahte izlenme/abone, sub4sub yok.
11. Her kanal ayrı bir **Brand Account**; 2 adımlı doğrulama açık.

## 5. Bizim avantajımız ve sınırlarımız
- Avantaj: araştırma + senaryo + kodla görsel (harita, grafik) + mevcut pipeline (`tools/shorts/build`, ElevenLabs ses, altyazı).
- Sınır: **ElevenLabs Starter** ayda ~30 bin karakter ≈ 10 dakikalık ~3 video. Uzun formata geçince Creator planı gerekebilir
  (veya taslaklar Kokoro ile, final ElevenLabs).
- Sınır: Pipeline şu an dikey Shorts için; yatay 16:9 uzun format desteği eklenmeli.

## 6. Önerilen yol planı (karar bekliyor)
**Kanal A (ana gelir kanalı): uzun format, yüzsüz, veri/harita destekli açıklayıcı, ABD kitlesi.** Öneri nişler:
- (a) "Ekonomi neden böyle?": ABD ekonomisi, şirketler, fiyatlar (finans RPM, bilgi amaçlı, tavsiye değil)
- (b) Harita/coğrafya açıklayıcı: "Neden ABD'nin yarısı boş?", "2050'de ... "
- (c) Havacılık/ulaşım sistemleri: "Havayolları nasıl para kazanır?"
- (d) Tarih uyku belgeseli: 1-2 saatlik sakin anlatım (izlenme saati makinesi, ama ses kotası çok yer)
Her uzun videodan 2-3 Shorts kesilir (aynı kanalda, keşif için).

**Kanal B:** iki seçenek:
- Mevcut **GTA ViceRushX**'i ikinci kanal sayıp oyun Shorts + haftalık uzun format "GTA 6 rehber/detay" videoları, veya
- Kanal A'dan farklı ikinci bir niş (ör. a + c).

**Takvim taslağı**
- Hafta 0: niş, isim, logo/banner, Brand Account, pipeline'a 16:9 + grafik/harita modülü, ilk 10 konuluk fikir bankası.
- Hafta 1-4: haftada 2 uzun video + günde 1 Short; `analytics/scoreboard.csv`'ye kayıt; başlık/küçük resim A/B testi.
- Ay 2-3: en çok izlenen 2 formatı ikiye katla, zayıfları bırak. 500 aboneye ulaşınca fan funding.
- Ay 4-9: 1.000 abone + 8.000 saat hedefi → YPP başvurusu.
- Sonra: bu süreç `/produce-video` benzeri bir skill olur (araştırma → kaynak → senaryo → görsel → ses → render → politika kontrol listesi → yükleme notu).

## Kaynaklar
- YouTube kanal para kazanma politikaları: https://support.google.com/youtube/answer/1311392
- Temmuz 2025 YPP açıklaması (inauthentic content): https://support.google.com/youtube/blog/356734251
- Shorts para kazanma politikaları: https://support.google.com/youtube/answer/12504220
- YPP genel bakış ve şartlar: https://support.google.com/youtube/answer/72851
- 2027 değişiklikleri (üçüncü taraf özetleri): https://www.techtimes.com/articles/323954/20260811/youtube-partner-program-doubles-entry-bar-adds-monthly-shorts-earnings-gate.htm
- Shorts vs uzun format RPM: https://air.io/en/air-data-findings/youtube-shorts-rpm-vs-long-form-how-much-do-shorts-earn-in-2026
- Yeni kanal medyan geliri: https://vidrush.ai/blog/how-to-make-money-on-youtube-without-showing-your-face
