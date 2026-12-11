import json
from datetime import datetime
from pathlib import Path
from .config import REPORT_DIR


def save_json_report(data, prefix="report"):
    REPORT_DIR.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    destination = REPORT_DIR / f"{prefix}_{stamp}.json"
    destination.write_text(
        json.dumps(data, ensure_ascii=False, indent=2),
        encoding="utf-8"
    )
    return destination
