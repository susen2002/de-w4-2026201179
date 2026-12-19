from dataclasses import dataclass
from pathlib import Path
BASE_DIR = Path(__file__).resolve().parent.parent
@dataclass(frozen=True)
class Settings:
    student_id: int = 2026201179
    api_url: str = 'http://localhost:8000/v1/readings'
    bronze_dir: Path = BASE_DIR / 'data' / 'bronze'
    silver_dir: Path = BASE_DIR / 'data' / 'silver'
    db_path: Path = BASE_DIR / 'warehouse_w4.duckdb'
    log_path: Path = BASE_DIR / 'logs' / 'pipeline.log'
    per_page: int = 20
    timeout_s: int = 15
    max_retries: int = 6
settings = Settings()
