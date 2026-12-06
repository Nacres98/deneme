# Behind The Price: kanal kurulumu

## 1. İsim ve kullanıcı adı (handle)
| # | Kanal adı | Handle | Not |
|---|---|---|---|
| ⭐ 1 | **Behind The Price** | `@BehindThePrice` | Format vaadi isimde: "bu fiyatın arkasında ne var?" Fiyat, şirket, ekonomi, hepsini kapsar. |
| 2 | Dollar Logic | `@DollarLogic` | Kısa, akılda kalıcı |
| 3 | The Price Desk | `@ThePriceDesk` | Haber masası havası |
| 4 | Cost Explained | `@CostExplained` | Aranabilir ama jenerik |

> **Durum (2026-12-02):** `@BehindThePrice`, `...HQ`, `...TV`, `..._Price` dolu; `@BehindThePric` boş. Karar bekliyor (bkz. sohbet):
> önce mevcut `@BehindThePrice` kanalının ne olduğuna bakılacak; benzer nişteyse isim değişecek.

Handle doluysa sırayla `@BehindThePriceHQ`, `@BehindThePriceTV`, `@BehindThe_Price` dene. İsim değişirse görseller tek komutla yeniden üretilir.

## 2. Görseller (`branding/`)
- `avatar_800.jpg` → Profil resmi (önizleme: `avatar_preview_98px.png`)
- `banner_2560x1440.jpg` → Banner. Yazı mobil güvenli alanın içinde (`banner_preview_mobile.jpg`); "NEW VIDEOS WEEKLY" sadece masaüstü/TV'de görünür.
- `avatar_800.jpg` → Video filigranı (Özelleştirme → Marka → "Videonun sonunda")

## 3. Açıklama (Özelleştirme → Temel bilgiler)
```
Why does everything cost so much? Behind The Price breaks down the real economics behind what you pay: groceries, rent, cars, flights, streaming, healthcare and the companies that set the prices.

Every video is researched from public data (BLS, Federal Reserve, company filings, official reports) and every source is linked in the description. We explain how things work. We never give financial advice.

📊 Price breakdowns: where your money actually goes
🏢 How big companies really make money
🇺🇸 The US economy, explained simply

New videos twice a week.

Business inquiries: [kanal iş e-postası]

Educational content only. Not financial advice.
```

## 4. Ayarlar (Studio → Ayarlar)
| Ayar | Değer |
|---|---|
| Kanal → Ülke | **Gerçekte yaşadığın ülke (Türkiye).** Ödeme ve vergi buna bağlı; kitleyi etkilemez |
| Kanal → Anahtar kelimeler | `economics explained, why is everything so expensive, cost of living, inflation explained, how companies make money, US economy, price breakdown, business explained` |
| Kanal → Gelişmiş → Kitle | Hayır, çocuklara özel değil |
| Yükleme varsayılanları → Kategori | Education |
| Video dili / başlık dili | English (United States) |
| Yükleme varsayılanları → Açıklama sonu | `Sources are linked above. Educational content, not financial advice.` |
| Lisans / yorumlar | Standart YouTube Lisansı / Tümü (uygunsuz olabilecekleri incelemeye tut) |

## 5. Hesap açma ve ısınma (3 gün)
- Her kanal ayrı bir **Brand Account** (Google hesabı → YouTube → Ayarlar → "Kanal oluştur"). 2 adımlı doğrulamayı aç.
- Telefon doğrulaması yap (15 dk üstü video yükleme ve özel küçük resim için gerekli).
- Isınma sırasında: kanalı doğal kullan. Ekonomi videoları izle, birkaç anlamlı yorum yaz, abone ol. **Bot, toplu abonelik, VPN ile ülke değiştirme, sahte izlenme yok.**
  (Isınmanın resmi bir etkisi kanıtlanmış değil ama zararı da yok; asıl önemli olan ilk videoların kalitesi.)
- İlk video hazır olunca: kanal fragmanı olarak sabitle, Shorts'u aynı gün değil ertesi gün yükle.
