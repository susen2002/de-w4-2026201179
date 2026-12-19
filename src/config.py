"""Konfiqurasiya: kodda sabit yox, mühit dəyişənləri ilə dəyişdirilə bilən parametrlər."""
import os
from dataclasses import dataclass
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent


def _path(env: str, default: Path) -> Path:
    return Path(os.getenv(env, str(default)))


@dataclass(frozen=True)
class Settings:
    student_id: int = 2026201179
    api_url: str = os.getenv("API_URL", "http://localhost:8000/v1/readings")
    bronze_dir: Path = _path("BRONZE_DIR", BASE_DIR / "data" / "bronze")
    silver_dir: Path = _path("SILVER_DIR", BASE_DIR / "data" / "silver")
    db_path: Path = _path("DB_PATH", BASE_DIR / "warehouse_w4.duckdb")
    log_path: Path = _path("LOG_PATH", BASE_DIR / "logs" / "pipeline.log")
    per_page: int = int(os.getenv("PER_PAGE", "20"))
    timeout_s: float = float(os.getenv("TIMEOUT_S", "15"))
    # Müdafiədə dəyişdirilə bilən retry parametrləri
    max_tries: int = int(os.getenv("RETRY_MAX_TRIES", "6"))
    backoff_base_s: float = float(os.getenv("RETRY_BASE_S", "2"))
    backoff_cap_s: float = float(os.getenv("RETRY_CAP_S", "30"))
    pm25_limit: float = 35.0


settings = Settings()
