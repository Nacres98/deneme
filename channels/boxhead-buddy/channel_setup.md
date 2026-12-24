# Boxhead Buddy: kanal kurulumu

Aynı YouTube kanalı (eski Behind The Price / Anchor Logic), 2026-12-16'da yeniden adlandırıldı.

## 1. İsim ve kullanıcı adı (handle)
| # | Kanal adı | Handle | Not |
|---|---|---|---|
| ⭐ 1 | **Boxhead Buddy** | `@BoxheadBuddy` | Karakterin adı = kanal adı; kısa, akılda kalır, aranabilir |
| 2 | Boxhead Buddy | `@BoxheadBuddyShorts` | `@BoxheadBuddy` doluysa |
| 3 | Boxhead Buddy | `@BoxheadBuddyTV` | ikinci yedek |

**Durum:** YouTube Studio → Özelleştirme → Temel bilgiler'den adı ve handle'ı sen değiştiriyorsun.
Handle 14 gün içinde en fazla 2 kez değiştirilebilir; bu yüzden ilk denemede ⭐ olanı dene.

## 2. Görseller (`branding/`, `python3 -m tools.skit.brand`)
| Dosya | Nerede | Not |
|---|---|---|
| `avatar_800.jpg` | Profil resmi + video filigranı | Buddy'nin küp kafası; 98 px'te de okunuyor (`avatar_preview_98px.png`) |
| `banner_2560x1440.jpg` | Banner | Yazı ve karakterler 1235×338 güvenli alanda; önizlemeler `banner_preview_desktop.jpg`, `banner_preview_mobile.jpg` |

Banner yazısı: **BOXHEAD BUDDY** ve hemen altında yeşil rozet "NEW SHORTS DAILY" (kullanıcı tercihi 2026-12-16; başka alt satır yok). Solda el sallayan Buddy,
sağda çaldığı cipsle Grump. Tüm çizimler bizim (Roblox/Minecraft karakteri, logo ya da gerçek marka yok).

## Açıklama
```
Boxhead Buddy just wants a snack. Grump the frog has other plans. 🐸
Funny animated Shorts: $1 vs $1M, 2000 vs 2026 vs 2050, expectation vs reality and everyday snack fails, starring a blocky cartoon guy and his grumpy frog.

🍦 $1 vs $1,000,000 food challenges
⏳ Then vs now: 2000 vs 2026 vs 2050
😅 Expectation vs reality, kid vs adult, Monday vs Saturday

New Shorts every Monday, Wednesday, Friday and Sunday.
Original characters and animation. All brands in the videos are made up.

Business inquiries: [kanal iş e-postası]
```

## 3. Ayarlar
| Ayar | Değer |
|---|---|
| Ülke | Gerçekte yaşadığın ülke (Türkiye) |
| Anahtar kelimeler | §4'teki liste |
| Kitle | Hayır, çocuklara özel değil (genel komedi kitlesi); kitle gençleşirse yeniden bak |
| Kategori | Comedy |
| Video / başlık dili | English (United States) |
| Filigran | `avatar_800.jpg`, "videonun sonunda" |
| Öne çıkan bölüm | "Shorts" sekmesi ilk sırada; ilk 3 Short'u bir oynatma listesinde topla: "Buddy vs Grump" |

## 4. SEO (2026-12-16)
Kaynak: kanalın formatları (fiyat merdiveni, dönem merdiveni, beklenti/gerçek) ve bu formatların YouTube'daki yaygın
arama ifadeleri. Kanal anahtar kelimeleri küçük bir sinyal; asıl etki başlık, açıklamanın ilk satırı, kapak karesi ve
izlenme oranından gelir.

**Kanal anahtar kelimeleri** (Studio → Ayarlar → Kanal → Temel bilgiler → Anahtar kelimeler; 456/500 karakter):
```
boxhead buddy, funny animation, funny shorts, cartoon shorts, animated comedy, $1 vs $1000000, $1 vs $1M, cheap vs expensive, 2000 vs 2026 vs 2050, then vs now, expectation vs reality, shrinkflation, snack fails, food shorts, funny frog, blocky animation, 3d cartoon, animation meme, relatable shorts, comedy skit, cartoon animation, funny animated shorts, 1 dollar vs 1 million dollar, cheap vs expensive food, poor vs rich, food comparison, funny cartoon
```

**Ana kelime grupları:** her Short'un başlığı bunlardan birini taşır, açıklamanın ilk satırı aynı ifadeyi tekrarlar.
| Grup | Güçlü aramalar | Short'larımız |
|---|---|---|
| Fiyat merdiveni | $1 vs $1M, $1 vs $1,000,000, cheap vs expensive | 01 Ice Cream, Gift Box, Birthday Cake |
| Dönem merdiveni | 2000 vs 2026 vs 2050, then vs now, shrinkflation | 02 Chips, Cereal Box |
| Beklenti / gerçek | expectation vs reality, kid vs adult, monday vs saturday | Pizza Night, Sandwich, Alarm |
| Karakter | boxhead buddy, funny frog, buddy vs grump | hepsi (seri adı) |

**Başlık kuralı:** `<Nesne>: <karşılaştırma>` ya da `<karşılaştırma> <nesne>`, en fazla 40 karakter (telefonda kesilmesin).
İyi: "Chips: 2000 vs 2026 vs 2050", "$1 vs $1M Ice Cream". Gerçek marka adı yok (Oreo, Lay's vb.); "GTA 6", "Roblox",
"Minecraft" gibi tuzak kelimeler yok.

**Açıklama şablonu** (ilk satır aramada görünür):
```
<başlıktaki karşılaştırma tek cümlede> + <şakanın ipucu, sonu vermeden>
Boxhead Buddy: funny animated Shorts, new ones 4x a week.
Original animation and characters. All brands are made up.

#shorts #animation #funny
```
**Hashtag:** her zaman `#shorts #animation #funny`; formata göre üçüncüyü değiştir: `#thenvsnow`, `#expectationvsreality`, `#1vs1m`.

**Etiketler (video başına):** grup ifadeleri + nesne ("chips", "ice cream") + "boxhead buddy", "funny frog".

**Sabit yorum:** izleyiciye seçim sorusu ("Which one would YOU pick?"). Yorum sayısı Shorts akışında güçlü bir sinyal.

## Notlar
- Yalnız kendi karakterlerimiz: Roblox'un Noob'u, Minecraft'ın Steve'i, GTA ya da başka oyunların karakter/logoları yok.
- Referans videolar panelden gelir; yalnız yapı alınır, görüntü/ses/metin/başlık kopyalanmaz.

## TikTok (2026-12-24)
- Profile photo: `branding/avatar3d_1080.jpg` (3D Buddy + Grump, rendered with `branding/render_avatar3d.py`; TikTok shows it as a
  circle, preview `branding/avatar3d_preview_200.png`). TikTok has no profile banner.
- Name: Boxhead Buddy · Username: @boxheadbuddy
- Bio (≤ 80 chars): `Buddy + Grump the frog 🐸 Funny 3D skits you'll relate to. New ones often!`
- Link in bio (needs 1,000 followers): the YouTube channel @BoxheadBuddy
