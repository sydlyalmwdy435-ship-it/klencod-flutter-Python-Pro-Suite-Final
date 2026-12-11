from pathlib import Path

APP_NAME = "Python Pro Suite"
VERSION = "1.0.0"
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
REPORT_DIR = DATA_DIR / "reports"
BASELINE_DIR = DATA_DIR / "baselines"
MAX_FILE_SIZE = 100 * 1024 * 1024
CHUNK_SIZE = 1024 * 1024

REVIEW_EXTENSIONS = {
    ".exe", ".dll", ".bat", ".cmd", ".ps1", ".vbs",
    ".js", ".jar", ".apk", ".scr", ".com", ".msi"
}

DEFAULT_EXCLUDES = {
    ".git", "__pycache__", ".venv", "venv", "node_modules"
}


def prepare_directories():
    REPORT_DIR.mkdir(parents=True, exist_ok=True)
    BASELINE_DIR.mkdir(parents=True, exist_ok=True)
