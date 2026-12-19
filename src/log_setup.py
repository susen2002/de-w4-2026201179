"""Strukturlu logging: həm fayla (logs/pipeline.log), həm konsola."""
import logging

from src.config import settings

_FORMAT = "%(asctime)s %(levelname)s %(name)s %(message)s"


def setup_logging() -> None:
    root = logging.getLogger()
    if any(getattr(h, "_w4", False) for h in root.handlers):
        return  # təkrar qurma (Airflow taskları eyni prosesdə ola bilər)
    settings.log_path.parent.mkdir(parents=True, exist_ok=True)
    root.setLevel(logging.INFO)
    for handler in (logging.FileHandler(settings.log_path, encoding="utf-8"), logging.StreamHandler()):
        handler.setFormatter(logging.Formatter(_FORMAT))
        handler._w4 = True  # type: ignore[attr-defined]
        root.addHandler(handler)
