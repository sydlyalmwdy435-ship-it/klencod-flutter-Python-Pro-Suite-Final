from pathlib import Path


def validate_directory(raw_path):
    if not raw_path or not str(raw_path).strip():
        raise ValueError("المسار فارغ.")
    path = Path(raw_path).expanduser().resolve(strict=True)
    if not path.is_dir():
        raise ValueError("المسار المحدد ليس مجلداً.")
    return path
