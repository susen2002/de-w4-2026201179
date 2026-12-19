import json
import logging
from pathlib import Path
from typing import Dict, Any
from src.config import settings
from src.client import iter_pages

log = logging.getLogger("pipeline.extract")

def extract_day(day: str) -> Dict[str, Any]:
    out_dir = Path(settings.bronze_dir) / f"date={day}"
    out_dir.mkdir(parents=True, exist_ok=True)
    pages_saved = 0
    records_total = 0

    for page, payload in iter_pages(day):
        out_path = out_dir / f"page_{page:04d}.json"
        out_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
        items = payload.get("items") or payload.get("data") or []
        pages_saved += 1
        records_total += len(items)

    log.info("day=%s pages=%s records=%s", day, pages_saved, records_total)
    return {"day": day, "pages": pages_saved, "records": records_total, "dir": str(out_dir)}

if __name__ == "__main__":
    import sys
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s %(message)s")
    d = sys.argv[1] if len(sys.argv) > 1 else "2026-01-05"
    print(extract_day(d))