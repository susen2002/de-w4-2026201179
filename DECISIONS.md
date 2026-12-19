# Qərar jurnalı — 2026201179 (Qəbələ, 6 sensor, xəta ehtimalı ≈ 24%)

## 1. Retry sayı və gecikmə
- **Seçim:** `max_tries=6`, gecikmə `2^cəhd` san (tavan 30 san) + 0–1 san jitter; 429-da serverin `Retry-After` başlığı. 400/401/403/404 təkrarlanmır. Parametrlər `RETRY_MAX_TRIES`, `RETRY_BASE_S`, `RETRY_CAP_S` mühit dəyişənləri ilə dəyişir.
- **Niyə 6:** API-nin xəta ehtimalı 0,24-dür; 6 ardıcıl uğursuzluq ≈ 0,24⁶ ≈ 0,02% səhifə başına. Bir run ≈ 56 səhifədir, deməli run-ın yıxılma ehtimalı ≈ 1%. 3 cəhd olsaydı bu ≈ 0,24³ ≈ 1,4% səhifə başına, yəni run-ların təxminən yarısı yıxılardı.
- **Rədd edildi:** sabit `sleep(2)` — çoxlu klient eyni anda təkrar göndərər (thundering herd), jitter yoxdur. Həmçinin `tenacity` — hər cəhdi `status` və `wait` ilə loga yazmaq lazım idi (REPORT.md bu sətirlərdən hesablanır), əl ilə yazılmış dövrdə bu birbaşadır.

## 2. İdempotentlik üsulu
- **Seçim:** gold cədvəlinə `(sensor, day)` açarı ilə upsert: `INSERT ... ON CONFLICT (sensor, day) DO UPDATE`. Eyni gün iki dəfə işə düşəndə `COUNT(*)` 42 olaraq qalır.
- **Rədd edildi:** *append* — iki run = iki qat sətir. *Delete + insert* — işləyir, amma silmə ilə yazma arasında yıxılsa gün boş qalır; tranzaksiya lazımdır. Upsert tək əmrdir.

## 3. Partisiyalama və inkremental yükləmə
- **Seçim:** hər run yalnız bir günü (`ds`) emal edir: `bronze/<tarix>/page_<n>.json`, `silver/date=<tarix>/readings.parquet`, gold-da `day` sütunu. Gün CLI arqumentindən və ya Airflow-un `ds`-dən gəlir, `datetime.now()` heç yerdə yoxdur, ona görə backfill düzgün günü emal edir.
- **Rədd edildi:** hər dəfə bütün tarixçəni yükləmək (full load) — data böyüdükcə mümkünsüzdür. Watermark (`updated_at`) — mənbədə belə sütun yoxdur, API `date` parametri ilə işləyir.

## 4. Airflow: 3 task və `max_active_runs=1`
- **Seçim:** TaskFlow API ilə `extract → transform → load`; task-lar arasında data yox, fayl yolu ötürülür (XCom). `retries=3`. `max_active_runs=1`, çünki DuckDB eyni anda yalnız bir yazıcıya icazə verir; backfill run-ları paralel getsə fayl kilidinə düşər.
- **Rədd edildi:** bütün pipeline-ı bir `BashOperator`-da işə salmaq (ilk variant) — xəta olanda yalnız uğursuz addım deyil, hamısı təkrarlanır, addım loqları ayrılmır. PostgreSQL-ə keçmək — bu tapşırıq üçün artıq mürəkkəbdir.
