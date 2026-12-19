# Həftə 4 — etibarsız API-dən idempotent pipeline (ID 2026201179)

```bash
pip install -r requirements.txt
python mock_api_w4.py 2026201179          # 1-ci terminal (localhost:8000)
python -m src.pipeline 2026-11-01 2026-11-07   # 2-ci terminal; təkrar işə salmaq təhlükəsizdir
python -m src.report                      # logs/pipeline.log + gold cədvəlindən REPORT.md
```
Struktur: `src/` (retry, extract, transform, load, pipeline, report), `dags/week4_2026201179.py`, `logs/pipeline.log`, `DECISIONS.md`, `REPORT.md`, `AI_USAGE.md`, `screenshots/`.

Airflow backfill: `airflow backfill create --dag-id week4_2026201179 --from-date 2026-11-01 --to-date 2026-11-07`
