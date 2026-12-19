import hashlib
import json
import logging
import sqlite3
from pathlib import Path
from typing import Dict, Any, List
from src.config import settings

log = logging.getLogger("pipeline.transform")

def _record_hash(day: str, item: Dict[str, Any]) -> str:
    raw = json.dumps({"day": day, "item": item}, sort_keys=True, ensure_ascii=False)
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()

def transform_day(day: str) -> Dict[str, Any]:
    bronze_dir = Path(settings.bronze_dir) / f"date={day}"
    silver_dir = Path(settings.silver_dir) / f"date={day}"
    silver_dir.mkdir(parents=True, exist_ok=True)

    rows: List[Dict[str, Any]] = []
    seen_keys = set()

    for path in sorted(bronze_dir.glob("page_*.json")):
        payload = json.loads(path.read_text(encoding="utf-8"))
        items = payload.get("items") or payload.get("data") or []
        for item in items:
            rec_id = str(item.get("id") or item.get("reading_id") or _record_hash(day, item))
            dedup_key = f"{day}:{rec_id}"
            if dedup_key in seen_keys:
                continue
            seen_keys.add(dedup_key)
            rows.append({
                "day": day,
                "record_id": rec_id,
                "payload_json": json.dumps(item, ensure_ascii=False, sort_keys=True),
                "content_hash": _record_hash(day, item),
            })

    out_path = silver_dir / "readings.jsonl"
    with out_path.open("w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")

    log.info("day=%s silver_rows=%s", day, len(rows))
    return {"day": day, "rows": len(rows), "path": str(out_path)}

def load_gold(day: str) -> Dict[str, Any]:
    silver_path = Path(settings.silver_dir) / f"date={day}" / "readings.jsonl"
    conn = sqlite3.connect(settings.db_path)
    try:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS gold_readings (
                day TEXT NOT NULL,
                record_id TEXT NOT NULL,
                payload_json TEXT NOT NULL,
                content_hash TEXT NOT NULL,
                PRIMARY KEY (day, record_id)
            )
        """)
        loaded = 0
        if silver_path.exists():
            with silver_path.open("r", encoding="utf-8") as f:
                for line in f:
                    if not line.strip():
                        continue
                    r = json.loads(line)
                    conn.execute("""
                        INSERT INTO gold_readings (day, record_id, payload_json, content_hash)
                        VALUES (?, ?, ?, ?)
                        ON CONFLICT(day, record_id) DO UPDATE SET
                            payload_json = excluded.payload_json,
                            content_hash = excluded.content_hash
                    """, (r["day"], r["record_id"], r["payload_json"], r["content_hash"]))
                    loaded += 1
        conn.commit()
    finally:
        conn.close()

    log.info("day=%s gold_loaded=%s db=%s", day, loaded, settings.db_path)
    return {"day": day, "loaded": loaded, "db": settings.db_path}

if __name__ == "__main__":
    import sys
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s %(message)s")
    d = sys.argv[1] if len(sys.argv) > 1 else "2026-01-05"
    print(transform_day(d))
    print(load_gold(d))