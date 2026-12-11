# Ses testi: ElevenLabs yerine ücretsiz anlatıcı (11 Aralık 2026)

Bu yalnızca bir test. Final sesi değiştirme kararı kullanıcının; kanalların ayarları değişmedi.

## Ne yapıldı
- **Referans:** her kanalın mevcut ElevenLabs anlatımından 13 saniyelik bir kesit (RL06 ve BTP06'nın s02–s04 sahneleri, `ref_*.mp3`).
- **Chatterbox** (Resemble AI, açık kaynak, `chatterbox-tts` 0.1.7, CPU): referanstan sıfır atış klon. İki ayarla denendi:
  - `std`: exaggeration 0.5, cfg 0.5 (varsayılan)
  - `calm`: exaggeration 0.35, cfg 0.4
- **Kokoro:** mevcut taslak sesler (RL `am_michael` hız 0.95, BTP `am_fenrir` hız 0.92).
- **ElevenLabs:** aynı metin, kanalın kendi sesi ve ayarlarıyla (RL `imYGistiISjmRQiK1FeE`, BTP `ZnK8QixO3gwLqbwIh5NX`), yaklaşık 400 karakter.
- Test metinleri yeni yazıldı; referans kesitte geçmiyor.
  - RL: "Every airliner carries two of almost everything. Two engines, two pilots, two radios. And when one of them quits at thirty thousand feet, the other one is already doing the job. That's not luck. That's the plan."
  - BTP: "A bottle of water costs a few cents to make. At the stadium, it's six dollars. You're not paying for the water. You're paying for the fact that you can't leave, and they know it."

## Dinleme
`AB_rl_...mp3` ve `AB_bt_...mp3`: aynı metin sırayla **1) ElevenLabs, 2) Chatterbox (std), 3) Kokoro**, aralarda 1.2 saniye sessizlik.

## Ölçümler
Konuşmacı benzerliği: kanalın aynı metinli ElevenLabs örneğine cosine benzerlik (Chatterbox'ın kendi VoiceEncoder'ı ile; 1.0 aynı ses demek).

| Örnek | RL | BTP |
|---|---|---|
| ElevenLabs referans kesiti (aynı ses, farklı metin) | 0.970 | 0.964 |
| Chatterbox std | **0.970** | **0.957** |
| Chatterbox calm | 0.966 | 0.958 |
| Kokoro (mevcut taslak) | 0.613 | 0.699 |
| Öbür kanalın ElevenLabs sesi (farklı kişi) | 0.634 | 0.634 |

- Bu ölçümde Chatterbox klonu ElevenLabs'ın kendi kaydı kadar yakın. Kokoro ise ayrı bir kişi düzeyinde.
- Ölçüm Chatterbox'ın kendi kodlayıcısıyla yapıldığı için onun lehine olabilir. Son söz kulağın.

| Süre (saniye) | ElevenLabs | Chatterbox std | Chatterbox calm | Kokoro |
|---|---|---|---|---|
| RL | 15.1 | 11.7 | 12.7 | 15.7 |
| BTP | 10.8 | 8.1 | 9.6 | 10.8 |

## Gözlemler
- **Metne sadakat:** Whisper dökümünde std örneklerinin ikisi de tam. RL `calm` son cümleyi ("That's the plan.") atladı. Chatterbox'ta uzun metinlerde bu tür kayıplar bilinen bir risk. Kullanılırsa her sahne Whisper ile metne karşı kontrol edilmeli; QA'daki altyazı kontrolü bunu zaten yakalar.
- **Tempo:** Chatterbox ElevenLabs'tan yaklaşık %20–25 hızlı konuşuyor. Gerekirse sahne başına `atempo` ile yavaşlatılabilir.
- **Hız:** CPU'da (4 çekirdek) 1 saniye ses yaklaşık 4 saniyede üretiliyor; 3.5 dakikalık bir video yaklaşık 15 dakika sürer. Kurulum yaklaşık 6 GB (PyTorch dahil).
- **Filigran:** Chatterbox her çıktıya duyulmayan PerTh filigranı ekliyor. Doğrulandı: Chatterbox örneklerinde 1.0, ElevenLabs ve Kokoro örneklerinde 0.0.

## Lisans ve şartlar notu
- **Chatterbox:** Hugging Face README'sine göre MIT lisanslı; ticari kullanım serbest. Filigran kapatılmamalı.
- **ElevenLabs:** Şartlar indirilen çıktının dışarıda kullanılmasına izin veriyor. Ancak bu çıktıyı başka bir modelle ses klonlamak için referans olarak kullanmayı açıkça düzenleyen bir madde bulunamadı. Bu sesler hesapta "Voice Design" ile üretilmiş tasarım sesleri, gerçek bir kişinin sesi değil. Yine de bu gri bir alan. Kalıcı geçişten önce ElevenLabs şartlarını ya da desteğini kontrol etmek mantıklı.
  - Daha temiz bir yol: Chatterbox'a referans olarak ElevenLabs çıktısı yerine Kokoro ya da başka lisansı net bir ses vermek. Ama o zaman bugünkü anlatıcı sesi korunmaz.

## Karar ve uygulama (11 Aralık 2026)
Kullanıcı, Behind The Price ve Runway Logic'in final sesi olarak Chatterbox klonunu seçti. Uygulama:
- **Ayarlar:** `channels/<slug>/channel.json` içinde `voice_final.engine = "chatterbox"`. Eski ElevenLabs ayarları `voice_final_elevenlabs` anahtarında, geri dönüş için duruyor.
- **Referans ses:** testteki 13 saniyelik kesitin aynısı, `channels/<slug>/voice/narrator_ref.flac`.
- **Ortam:** `.venv-cb` (git dışı). Kayıpsa yeniden kurulum: `uv venv -p 3.11 .venv-cb && VIRTUAL_ENV=$PWD/.venv-cb uv pip install chatterbox-tts "setuptools<81"`.
- **Hız riski:** metin cümle cümle okunuyor, cümle arası 0.25 sn, ardından `atempo=0.84`. Test metinlerinde süreler ElevenLabs'la aynı çıktı: RL 15.0 / 15.1 sn, BTP 10.8 / 10.8 sn. RL06'nın ilk 4 sahnesi 21.4 / 20.9 sn.
  - Rubberband filtresi tınıyı bozduğu için kullanılmıyor: BTP benzerliği 0.86'ya düşüyordu, atempo ile 0.95'te kalıyor.
- **Atlanan cümle riski:** tek seferde uzun metin yerine cümle cümle üretim (atlama riski en çok uzun girdide). Ayrıca her sahne Whisper ile metne karşı kontrol ediliyor: eşleşme ≥ 0.93 ve son kelime yerinde olmalı. Olmazsa farklı seed ile en fazla 3 deneme yapılıyor ve en iyisi tutuluyor. QA'daki altyazı kontrolü ikinci bir güvence.
- **Filigran:** PerTh filigranı cümle birleştirme ve atempo sonrasında da duruyor (1.0).
- **Önbellek:** ses `audio/chatterbox/` altında saklanıyor. Daha önce ElevenLabs ile bitmiş videolar (`audio/elevenlabs/`) yeniden render edilmedikçe değişmez.
