# Kanallar (2026-12-02 kararı)

| Kanal | Niş | Klasör | Durum |
|---|---|---|---|
| A: Behind The Price (`@BehindThePrice`) | Ekonomi açıklayıcı, ABD kitlesi, uzun format + Shorts | `channels/behind-the-price/` | hesap açılıyor (3 gün ısınma) |
| B: Runway Logic (`@RunwayLogic`) | Havacılık ve ulaşım sistemleri, uzun format + Shorts | `channels/runway-logic/` | hesap açılıyor (3 gün ısınma) |

GTA ViceRushX (kök dizindeki `branding/`, `projects/gta6-*`) bu planın dışında.
Strateji ve politika kuralları: `knowledge/channel_strategy.md`.
Görseller: `python3 tools/brand_kit.py {economy|aviation} --name ... --accent-word ... --tagline ... --out channels/<slug>/branding`

## Yükleme paneli (şifreli)
Panel: https://claude.ai/artifact/UFKnRZb61qi5mvGadsrJTg (yalnızca sahibine açık + parola).
Yeni video sonrası güncelleme: `python3 -m tools.panel.build_panel` (parola `.panel_password` dosyasında ya da `PANEL_PASSWORD`;
ikisi de git'e girmez), sonra `panel_dist/` aynı artifact'a yayınlanır. Video durumu için isteğe bağlı
`videos/<id>/panel.json`: `{"status": "uploaded", "url": "https://youtu.be/..."}`.
