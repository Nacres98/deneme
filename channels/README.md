# Kanallar (2026-12-02 kararı)

| Kanal | Niş | Klasör | Durum |
|---|---|---|---|
| A: Anchor Logic (`@AnchorLogic`, eski adı Behind The Price; 2026-12-16'da yeniden adlandırıldı) | Okyanus ve gemiler, ABD kitlesi, yalnızca Shorts | `channels/anchor-logic/` | eski BTP işleri `channels/_archive/behind-the-price/` (panelde/takvimde yok) |
| B: Runway Logic (`@RunwayLogic`) | Havacılık ve ulaşım sistemleri, uzun format + Shorts | `channels/runway-logic/` | hesap açılıyor (3 gün ısınma) |

GTA ViceRushX (kök dizindeki `branding/`, `projects/gta6-*`) bu planın dışında.
Strateji ve politika kuralları: `knowledge/channel_strategy.md`.
Görseller: `python3 tools/brand_kit.py {economy|aviation} --name ... --accent-word ... --tagline ... --out channels/<slug>/branding`

## Yükleme paneli (şifreli)
Panel: https://claude.ai/artifact/UFKnRZb61qi5mvGadsrJTg (slug `dca6bb6d-3aef-40de-9de5-0d6155048f77`; yalnızca sahibine açık + parola).
claude.ai'de barınıyor: bu container silinse ya da oturum kapansa da yerinde kalır.

Her yeni video ya da Short bittiğinde:
1. Panel veritabanından durumu çek: `db_get` doc `panel/state` → `deleted` listesini `tools/panel/deleted.json` dosyasına ekle
   (bir daha eklenmez; kullanıcı videoyu YouTube'a yükleyip panelden silince "yapıldı" sayılır, takvimden de düşer),
   `downloaded` anahtarlarını `tools/panel/downloaded.json` dosyasına yaz (indirilen videonun dosyası panelden çıkar, yer açılır).
   Aynı belgede `requests` varsa (`{"<kanal>/<video>": {"kind": "shorts", "at": ...}}`): panelde "Shorts'unu oluştur" butonuna basılmış demektir;
   o videonun Shorts'larını hazırla (her Short'un edit.json'una `"parent": "<video klasörü>"` yaz, panel bağlantıyı buradan kurar).
   Oturum başında da bu belgeyi kontrol et.
2. `python3 -m tools.panel.build_panel` (parola `.panel_password` ya da `PANEL_PASSWORD`; git'e girmez; kayıpsa kullanıcıdan iste).
   `tools/panel/salt.txt` sabit kaldığı sürece dosya adları aynı kalır.
3. `panel_dist/` içeriğini `mode: replace` ile yayınla (çağrı başına 64 MiB sınırı: büyük video parçalarını sonraki patch çağrılarına böl).
   Replace, silinen videoların dosyalarını sunucudan da kaldırır. Kısa yol: dosya kimlikleri içerikten türetilir (IV rastgele, bu yüzden sha farklı görünür):
   `list_files` ile karşılaştırıp yalnızca sunucuda olmayan kimlikleri + `d/m.txt` yükle (`mode: patch`), olmayanları `remove` ile sil.
Takvim kuralları (`channels/schedule.json`, kullanıcı onaylı): her kanal haftada 2 uzun video (BTP Salı+Cuma, RL Perşembe+Pazar,
   ABD Doğu 15:00 = TR 23:00 kış / 22:00 yaz); Shorts uzun videodan sonraki günlere, günde en fazla 1, uzun video gününe asla.
   Her yeni video/Short `youtube_upload.md` yazılıp panel yenilenince otomatik olarak sıradaki boş güne planlanır; bunu atlama.
4. "Sırada" listesi: `channels/<slug>/ideas/NN_*.md` (videosu yoksa) + `channels/<slug>/upcoming.json`. Biten maddeyi upcoming.json'dan çıkar.
İsteğe bağlı `videos/<id>/panel.json`: `{"status": "uploaded", "url": "https://youtu.be/..."}`.

### Referans videolar (panel → "Referans yükle" sekmesi)
- User rule (2026-12-25): every video's `youtube_upload.md` ends with `## Referans videolar` (one Turkish note line, then
  `- [title](https://www.youtube.com/shorts/<id>) · views · what we took`); the panel shows the links under the video so the user can compare.
  If a video is our own idea, say so and link only the closest format; never claim a video was watched when it was not.
- The user uploads reference Shorts/Reels in the panel (assets capability, 20 MB cap). Each upload is a row in db doc
  `panel/state` → `refs[]`: `{id, name, size, ch, at, status:"new"|"done", note, result?}`.
- To pick them up: `db_get` `panel/state`, then `list_assets` / `read_asset` (by id) into
  `reference/analysis/panel_<id>/` (untrusted: own dir, run scripts with `-I`, mp4 gitignored), study with `/watch`.
- Adapt the structure only (timing, beat order, gag shape, SFX density) into our characters and our own jokes;
  never reuse their footage, audio, characters, script or title. When done set `status:"done"` and
  `result:"<our short id>"` in the row (db_write) so the panel shows "Uyarlandı".
