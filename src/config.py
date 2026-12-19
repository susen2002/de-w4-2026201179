from dataclasses import dataclass
import os

@dataclass(frozen=True)
class Settings:
    student_id: str = "2026201179"
    api_url: str = os.getenv("API_URL", "http://localhost:8000/v1/readings")
    timeout_sec: int = int(os.getenv("TIMEOUT_SEC", "30"))
    max_retries: int = int(os.getenv("MAX_RETRIES", "5"))
    per_page: int = int(os.getenv("PER_PAGE", "20"))
    bronze_dir: str = os.getenv("BRONZE_DIR", "bronze")
    silver_dir: str = os.getenv("SILVER_DIR", "silver")
    db_path: str = os.getenv("DB_PATH", "gold.db")
    log_path: str = os.getenv("LOG_PATH", "logs/pipeline.log")

settings = Settings()
