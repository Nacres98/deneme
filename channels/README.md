# Kanallar (2026-12-02 kararı)

| Kanal | Niş | Klasör | Durum |
|---|---|---|---|
| A: Behind The Price (`@BehindThePrice`) | Ekonomi açıklayıcı, ABD kitlesi, uzun format + Shorts | `channels/behind-the-price/` | hesap açılıyor (3 gün ısınma) |
| B: Runway Logic (`@RunwayLogic`) | Havacılık ve ulaşım sistemleri, uzun format + Shorts | `channels/runway-logic/` | hesap açılıyor (3 gün ısınma) |

GTA ViceRushX (kök dizindeki `branding/`, `projects/gta6-*`) bu planın dışında.
Strateji ve politika kuralları: `knowledge/channel_strategy.md`.
Görseller: `python3 tools/brand_kit.py {economy|aviation} --name ... --accent-word ... --tagline ... --out channels/<slug>/branding`

## Yükleme paneli (şifreli)
Panel: https://claude.ai/artifact/UFKnRZb61qi5mvGadsrJTg (slug `dca6bb6d-3aef-40de-9de5-0d6155048f77`; yalnızca sahibine açık + parola).
claude.ai'de barınıyor: bu container silinse ya da oturum kapansa da yerinde kalır.

Her yeni video ya da Short bittiğinde:
1. Panel veritabanından silinenleri çek: `db_get` doc `panel/state` → `deleted` listesini `tools/panel/deleted.json` dosyasına ekle (bir daha eklenmez).
   Aynı belgede `requests` varsa (`{"<kanal>/<video>": {"kind": "shorts", "at": ...}}`): panelde "Shorts'unu oluştur" butonuna basılmış demektir;
   o videonun Shorts'larını hazırla (her Short'un edit.json'una `"parent": "<video klasörü>"` yaz, panel bağlantıyı buradan kurar).
   Oturum başında da bu belgeyi kontrol et.
2. `python3 -m tools.panel.build_panel` (parola `.panel_password` ya da `PANEL_PASSWORD`; git'e girmez; kayıpsa kullanıcıdan iste).
   `tools/panel/salt.txt` sabit kaldığı sürece dosya adları aynı kalır.
3. `panel_dist/` içeriğini `mode: replace` ile yayınla (çağrı başına 64 MiB sınırı: büyük video parçalarını sonraki patch çağrılarına böl).
   Replace, silinen videoların dosyalarını sunucudan da kaldırır. Kısa yol: dosya kimlikleri içerikten türetilir (IV rastgele, bu yüzden sha farklı görünür):
   `list_files` ile karşılaştırıp yalnızca sunucuda olmayan kimlikleri + `d/m.txt` yükle (`mode: patch`), olmayanları `remove` ile sil.
4. "Sırada" listesi: `channels/<slug>/ideas/NN_*.md` (videosu yoksa) + `channels/<slug>/upcoming.json`. Biten maddeyi upcoming.json'dan çıkar.
İsteğe bağlı `videos/<id>/panel.json`: `{"status": "uploaded", "url": "https://youtu.be/..."}`.
