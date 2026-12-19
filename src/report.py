"""REPORT.md-i logs/pipeline.log və gold cədvəlindən hesablayır: python -m src.report"""
import re
from pathlib import Path

import duckdb

from src.config import BASE_DIR, settings

REQ = re.compile(r"REQ (?P<tag>.*?) attempt=(?P<attempt>\d+) status=(?P<status>\w+) wait=(?P<wait>[\d.]+)")


def build() -> str:
    lines = settings.log_path.read_text(encoding="utf-8").splitlines()
    reqs = [m.groupdict() for m in map(REQ.search, lines) if m]
    total = len(reqs)
    n429 = sum(r["status"] == "429" for r in reqs)
    n503 = sum(r["status"] == "503" for r in reqs)
    other = sum(r["status"] not in ("200", "429", "503") for r in reqs)
    retries = sum(r["status"] != "200" for r in reqs)
    longest = max((float(r["wait"]) for r in reqs), default=0.0)
    longest_req = max(reqs, key=lambda r: float(r["wait"]))["tag"] if reqs else "-"
    runs = sum("RUN_START" in ln for ln in lines)
    loads = [ln for ln in lines if " LOAD day=" in ln]

    con = duckdb.connect(str(settings.db_path), read_only=True)
    try:
        total_rows = con.execute("SELECT COUNT(*) FROM gold_sensor_daily").fetchone()[0]
        city, n_sensors = con.execute("SELECT ANY_VALUE(city), COUNT(DISTINCT sensor) FROM gold_sensor_daily").fetchone()
        days = con.execute("SELECT MIN(day), MAX(day) FROM gold_sensor_daily").fetchone()
        top_hours = con.execute(
            "SELECT sensor, day, hours_pm25_gt_35, max_pm25 FROM gold_sensor_daily "
            "ORDER BY hours_pm25_gt_35 DESC, max_pm25 DESC LIMIT 1"
        ).fetchone()
        top_peak = con.execute(
            "SELECT sensor, day, max_pm25, hours_pm25_gt_35 FROM gold_sensor_daily ORDER BY max_pm25 DESC LIMIT 1"
        ).fetchone()
    finally:
        con.close()

    last_loads = "\n".join(f"  - `{ln.split(' ', 2)[2][:120]}`" for ln in loads[-7:])
    return f"""# Həftə 4 hesabatı — 2026201179

Şəhər: **{city}**, sensor sayı: **{n_sensors}**, dövr: {days[0]} – {days[1]}.
Bütün rəqəmlər `logs/pipeline.log` (`REQ ...` sətirləri) və `gold_sensor_daily` cədvəlindən `python -m src.report` ilə hesablanıb.

## Sorğu statistikası (log faylından, {runs} pipeline işə salınması üzrə cəmi)
| Göstərici | Dəyər |
|---|---|
| Cəmi HTTP sorğusu | {total} |
| 429 cavabı | {n429} |
| 503 cavabı | {n503} |
| Digər xəta (şəbəkə/5xx) | {other} |
| Təkrar cəhd (uğursuz sorğu sayı) | {retries} |
| Ən uzun gözləmə (san) | {longest:.2f} (`{longest_req}`) |

## İdempotentlik sübutu
Gold cədvəlində son sətir sayı: **{total_rows}** (= {n_sensors} sensor × 7 gün). Son `LOAD` log sətirləri (gold_total dəyişmir):
{last_loads}

## PM2.5 həddi ({settings.pm25_limit:g} µg/m³)
- Ən çox saat həddi aşan: **{top_hours[0]}**, **{top_hours[1]}** — {top_hours[2]} saat (gündəlik maksimum {top_hours[3]})
- Ən yüksək pik dəyər: **{top_peak[0]}**, **{top_peak[1]}** — {top_peak[2]} (həddi aşan saat: {top_peak[3]})
"""


if __name__ == "__main__":
    Path(BASE_DIR / "REPORT.md").write_text(build(), encoding="utf-8")
    print("REPORT.md yazıldı")
