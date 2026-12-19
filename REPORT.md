# Həftə 4 hesabatı — 2026201179

Şəhər: **Qəbələ**, sensor sayı: **6**, dövr: 2026-11-01 – 2026-11-07.
Bütün rəqəmlər `logs/pipeline.log` (`REQ ...` sətirləri) və `gold_sensor_daily` cədvəlindən `python -m src.report` ilə hesablanıb.

## Sorğu statistikası (log faylından, 2 pipeline işə salınması üzrə cəmi)
| Göstərici | Dəyər |
|---|---|
| Cəmi HTTP sorğusu | 140 |
| 429 cavabı | 5 |
| 503 cavabı | 23 |
| Digər xəta (şəbəkə/5xx) | 0 |
| Təkrar cəhd (uğursuz sorğu sayı) | 28 |
| Ən uzun gözləmə (san) | 8.98 (`date=2026-11-07 page=1`) |

## İdempotentlik sübutu
Gold cədvəlində son sətir sayı: **42** (= 6 sensor × 7 gün). Son `LOAD` log sətirləri (gold_total dəyişmir):
  - `INFO w4.load LOAD day=2026-11-01 upserted=6 gold_total=42`
  - `INFO w4.load LOAD day=2026-11-02 upserted=6 gold_total=42`
  - `INFO w4.load LOAD day=2026-11-03 upserted=6 gold_total=42`
  - `INFO w4.load LOAD day=2026-11-04 upserted=6 gold_total=42`
  - `INFO w4.load LOAD day=2026-11-05 upserted=6 gold_total=42`
  - `INFO w4.load LOAD day=2026-11-06 upserted=6 gold_total=42`
  - `INFO w4.load LOAD day=2026-11-07 upserted=6 gold_total=42`

## PM2.5 həddi (35 µg/m³)
- Ən çox saat həddi aşan: **S92-5**, **2026-11-04** — 10 saat (gündəlik maksimum 61.1)
- Ən yüksək pik dəyər: **S92-5**, **2026-11-04** — 61.1 (həddi aşan saat: 10)

## Öyrəndiklərim (maraqlı məsləhətlər)
- `curl -i` ilə gördüm ki, 429 cavabı `Retry-After: 2` başlığı ilə gəlir, 503-də isə belə başlıq yoxdur; buna görə 429-da serverin dediyi qədər gözləyirəm, 503-də isə eksponensial gecikmə (2, 4, 8... san) və jitter işlədirəm.
- Mock API kodunu oxuyanda gördüm ki, xəta ehtimalı ID-dən hesablanır (`0.15 + (ID % 10)/100`, mənim ID-mdə 0,24) və xətaların üçdə biri 429, qalanı 503-dür; deməli hər tələbənin API-si fərqli dərəcədə etibarsızdır.
