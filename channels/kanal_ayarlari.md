# Yüklemeden önce kanal ayarları (iki kanal için kontrol listesi)

Her iki kanal için ayrı ayrı yap: **Behind The Price** ve **Runway Logic**.
İsim, açıklama ve anahtar kelime metinleri: `behind-the-price/channel_setup.md`, `runway-logic/channel_setup.md`.
YouTube menü adları zamanla değişebilir. Bir şey bulamazsan Studio'nun arama kutusuna ayarın adını yaz.

## A. Hesap ve güvenlik (bir kez)
1. Her kanal ayrı bir **Brand Account** olsun (aynı Google hesabı altında olabilir).
2. Google hesabında **2 adımlı doğrulama** açık olsun.
3. Kanal için ayrı bir **iş e-postası** aç. Açıklamada ve "İletişim"de bunu kullan, kişisel adresini değil.
4. **Telefon doğrulaması**: Studio → Ayarlar → Kanal → Özelliğe uygunluk → "Orta düzey özellikler".
   Bu olmadan **özel küçük resim (kapak) yüklenemez** ve 15 dakikadan uzun video yüklenemez.
5. Aynı yerde **"Gelişmiş özellikler"** için başvuru düğmesi varsa yap (video ile doğrulama veya kimlik).
   Hemen açılmazsa sorun değil, kanal geçmişi biriktikçe kendiliğinden açılır.

## B. Kanal görünümü (Studio → Özelleştirme)
**Temel bilgiler**
- **Ad**: Behind The Price / Runway Logic
- **Handle**: setup dosyalarındaki sıraya göre
- **Açıklama**: setup dosyalarındaki İngilizce metin. `[kanal iş e-postası]` yerine A3'teki adresi yaz.
- **Bağlantılar**: şimdilik boş bırakabilirsin. Diğer kanalı eklemek iyi olur (BTP ↔ RL çapraz bağlantı).
- **İletişim bilgileri**: iş e-postası

**Marka**
- **Profil resmi**: `branding/avatar_800.jpg`
- **Banner**: `branding/banner_2560x1440.jpg`
- **Video filigranı**: `branding/avatar_800.jpg`, görünme zamanı "Tüm video boyunca" veya "Videonun sonunda"

**Düzen**
- **Kanal fragmanı** (abone olmayanlara): ilk uzun video yayınlanınca o.
- **Öne çıkan video** (abonelere): en son uzun video.
- **Bölümler**:
  - Videolar
  - Shorts
  - Oynatma listeleri (C maddesinde)

## C. Oynatma listeleri (yüklemeden önce boş olarak açılabilir)
- **BTP**:
  - "Where Your Money Goes" (Costco, popcorn)
  - "Why Prices Went Up in 2026" (benzin)
  - "Behind The Price Shorts"
- **RL**:
  - "How Airlines Price Tickets" (bilet kutuları, uçak bileti + yakıt)
  - "How the Sky Works" (ATC)
  - "Holiday Travel" (Noel Shorts)
  - "Runway Logic Shorts"

Her yüklemede videoyu ilgili listeye ekle. Listeler izlenme süresini artırır.

## D. Studio → Ayarlar
**Genel**
- **Para birimi**: istediğin (USD önerilir; gelir raporları için)

**Kanal → Temel bilgiler**
- **Ülke**: Türkiye (gerçekte yaşadığın yer; ödeme ve vergi buna bağlı, izleyici kitleni etkilemez)
- **Anahtar kelimeler**: setup dosyalarındaki listeler

**Kanal → Gelişmiş ayarlar**
- **Kitle**: "Hayır, kanalım çocuklara özel değil". Çok önemli: "çocuklara özel" seçilirse yorumlar ve bildirimler kapanır, reklam geliri düşer.
- **Reklam kampanyası bağlantısı / otomatik bölümler**: varsayılan kalabilir.

**Yükleme varsayılanları → Temel bilgiler**
- **Açıklama** (her videoya otomatik eklenir):
  - BTP: `Sources are linked above. Educational content, not financial advice.`
  - RL: `Sources are linked above. Not affiliated with any airline or manufacturer.`
- **Görünürlük**: Gizli (Private). Yükledikten sonra "Planla" ile yayın saatini kurarsın.

**Yükleme varsayılanları → Gelişmiş ayarlar**
- **Lisans**: Standart YouTube Lisansı
- **Kategori**: Education (iki kanal da)
- **Video dili + başlık/açıklama dili**: English (United States)
- **Altyazı sertifikası**: "Bu içerik ABD televizyonunda yayınlanmadı"
- **Yerleştirmeye izin ver**: açık
- **Abonelik akışında yayınla ve abonelere bildir**: açık
- **Yorumlar**: "Uygunsuz olabilecek yorumları incelemeye tut"
- **Değiştirilmiş veya yapay içerik**: Hayır. Bunun sebebi: çizim animasyon, karikatür maskot ve tasarlanmış anlatıcı sesi kullanıyoruz. Gerçek kişi, gerçek olay ya da gerçekçi sahte görüntü yok.

**Topluluk → Otomatik filtreler**
- **Engellenen kelimeler**: spam ifadeleri ("crypto", "whatsapp", "telegram", "investment plan" gibi)
- **Bağlantılar**: "Bağlantı içeren yorumları incelemeye tut" açık. Ekonomi kanallarına çok dolandırıcı bot yorumu gelir.

**İzinler**
- Başka biri yardım edecekse ona "Editör" ver, şifre paylaşma.

## E. Her yüklemede (video başına, `youtube_upload.md` sayfası adım adım yazıyor)
1. Videoyu yükle → başlık A, açıklama (bölümler + kaynaklar), etiketler.
2. **Küçük resim**: `build/thumbnail_A.jpg`.
   - "Test & compare" (A/B testi) görünüyorsa B ve C'yi de ekle.
   - Görünmüyorsa A ile başla, 2-3 gün sonra tıklanma oranı (CTR) düşükse B'ye geç.
3. **Oynatma listesi**: C maddesindeki uygun liste.
4. **Altyazı**: `build/captions.srt` yükle (Altyazılar → Dosya yükle → "Zamanlamalı").
5. **Bitiş ekranı**: son 10-20 sn, "Abone ol" + bir önceki video veya "izleyiciye en uygun" video.
6. **Kartlar**: video içinde başka videodan söz edilen yere kart ekle.
   - RL03, bilet kutuları anlatılırken RL01'e.
   - BTP03 ↔ RL03 çapraz bağlantı.
7. **Shorts için**: "İlgili video" alanına bağlı uzun videoyu seç (Short'tan uzun videoya izleyici akar).
8. **Görünürlük**: Planla. Saatler panelin "Takvim" sekmesinde (uzun videolar TR 23:00, Shorts TR 20:00/21:00).
9. Yayından sonra panelde videoyu sil: "yapıldı" sayılır, takvimden düşer.

## F. Yükleme öncesi son kontrol (her video)
- `facts.md`'de "recheck before upload" yazan rakamları resmi sitede bir kez kontrol et (AAA, EIA, BLS, BTS).
  Bu container o sitelere erişemedi, rakamlar arama sonuçlarından alındı.
- Benzin videosunun s28 sahnesi (boğazda saldırılar sürüyor): yayın haftası büyük bir değişiklik olduysa haber ver, güncellerim.
- Noel Shorts'ları 18 Aralık'tan önce yayında olmalı (takvimde 8 ve 9 Aralık).

## G. Para kazanma (sonra; şimdi bir şey yapma)
- YouTube İş Ortağı Programı (YPP) eşikleri zaman zaman değişir. Studio → "Para kazanma" sekmesi güncel şartı gösterir.
  Bilinen eşikler:
  - **İlk kademe**: yaklaşık 500 abone + son 90 günde 3 yükleme + 3.000 saat izlenme ya da 3 milyon Shorts izlenmesi
  - **Reklam geliri**: yaklaşık 1.000 abone + 4.000 saat ya da 10 milyon Shorts izlenmesi
- Şart dolunca: AdSense hesabı (tek AdSense, iki kanal da ona bağlanabilir) ve vergi bilgileri.
  Türkiye'de YouTube geliri için bir mali müşavire danışmanı öneririm.
- Kurallar: aynı videoyu iki kanala yükleme. Başkasının videosunu kullanma. Bizim videolar tamamen kendi çizimimiz ve kendi metnimiz, bu yüzden "tekrar kullanılan içerik" riski düşük.

## H. Yapmaman gerekenler
- Bot, abone/izlenme satın alma, "sub4sub", VPN ile ülke değiştirme.
- Videoyu yayınladıktan sonra başlığı ve kapağı ilk 48 saatte sık sık değiştirme (en fazla bir kez, CTR'ye bakarak).
- Açıklamaya kaynak dışında alakasız link ya da etiket yığını koyma (en fazla 3 hashtag; sayfalarda hazır).
