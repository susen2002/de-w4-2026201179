"""Transform: bronze → silver (Parquet, tiplər) → gold (sensor/gün aqreqatı)."""
import json
import logging
from pathlib import Path

import pandas as pd

from src.config import settings

log = logging.getLogger("w4.transform")


def to_silver(bronze_path: str, day: str) -> str:
    rows = []
    for f in sorted(Path(bronze_path).glob("page_*.json"), key=lambda p: int(p.stem.split("_")[1])):
        rows.extend(json.loads(f.read_text(encoding="utf-8"))["items"])
    n_in = len(rows)
    df = pd.DataFrame(rows)
    df["ts"] = pd.to_datetime(df["ts"])
    df["temp_c"] = df["temp_c"].astype("float64")
    df["pm25"] = df["pm25"].astype("float64")
    df["day"] = df["ts"].dt.strftime("%Y-%m-%d")
    df = df.drop_duplicates(subset=["sensor", "ts"]).sort_values(["sensor", "ts"]).reset_index(drop=True)
    validate_silver(df, day)
    out = settings.silver_dir / f"date={day}"
    out.mkdir(parents=True, exist_ok=True)
    path = out / "readings.parquet"
    df.to_parquet(path, index=False)
    log.info("TRANSFORM silver day=%s rows_in=%d rows_out=%d dropped=%d", day, n_in, len(df), n_in - len(df))
    return str(path)


def validate_silver(df: pd.DataFrame, day: str) -> None:
    if df.empty:
        raise ValueError(f"{day}: silver boşdur")
    if df[["sensor", "ts", "temp_c", "pm25"]].isna().any().any():
        raise ValueError(f"{day}: boş (NaN) dəyərlər var")
    if (df["day"] != day).any():
        raise ValueError(f"{day}: başqa günün sətirləri var")


def to_gold(silver_path: str) -> pd.DataFrame:
    df = pd.read_parquet(silver_path)
    gold = df.groupby(["sensor", "city", "day"], as_index=False).agg(
        avg_temp_c=("temp_c", "mean"),
        max_pm25=("pm25", "max"),
        hours_pm25_gt_35=("pm25", lambda s: int((s > settings.pm25_limit).sum())),
    )
    gold["avg_temp_c"] = gold["avg_temp_c"].round(2)
    log.info("TRANSFORM gold rows_in=%d rows_out=%d", len(df), len(gold))
    return gold
