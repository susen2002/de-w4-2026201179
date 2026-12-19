# AI istifadəsi — 2026201179

- **İlk variant:** skriptin strukturu (bronze/silver/gold, retry, upsert) AI köməyi ilə yazılıb; iki run lokal mock API ilə yoxlanıb (gold_total=42).
- **Sonradan:** AI monolit skripti `src/` modullarına (`retry`, `extract`, `transform`, `load`, `pipeline`) böldü, hər sorğunu loga yazan `REQ` sətirləri və `src/report.py` əlavə etdi, DAG-ı üç TaskFlow task-ına çevirdi, DECISIONS.md qaralamasını hazırladı. Nəticə scratch kopiyada mock API ilə iki dəfə işə salınaraq yoxlandı (gold_total=42 dəyişmədi, nəticələr əvvəlki ilə eyni).
- Koddakı hər hissəni izah edə bilməliyəm; izah edə bilmədiyim hissə mənim işim sayılmır.
