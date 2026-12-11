from datetime import datetime, timezone
from pathlib import Path
import os
import stat

from .config import MAX_FILE_SIZE, REVIEW_EXTENSIONS, DEFAULT_EXCLUDES


def scan_directory(directory, include_hidden=True):
    root = Path(directory).resolve()
    if not root.is_dir():
        raise ValueError("المسار ليس مجلداً صالحاً.")

    report = {
        "tool": "Python Pro Suite",
        "version": "1.0.0",
        "created_at": datetime.now(timezone.utc).isoformat(),
        "root": str(root),
        "summary": {
            "files_scanned": 0,
            "hidden_files": 0,
            "large_files": 0,
            "review_extensions": 0,
            "world_writable_files": 0,
            "unreadable_files": 0,
        },
        "findings": [],
        "errors": [],
    }

    for current, dirs, names in os.walk(root, followlinks=False):
        current_path = Path(current)
        dirs[:] = [
            name for name in dirs
            if name not in DEFAULT_EXCLUDES
            and not (current_path / name).is_symlink()
        ]

        for name in names:
            path = current_path / name
            try:
                if path.is_symlink() or not path.is_file():
                    continue
                info = path.stat()
                report["summary"]["files_scanned"] += 1
                relative = path.relative_to(root).as_posix()

                def finding(kind, severity, detail=None):
                    item = {
                        "path": relative,
                        "type": kind,
                        "severity": severity,
                    }
                    if detail is not None:
                        item["detail"] = detail
                    report["findings"].append(item)

                if name.startswith("."):
                    report["summary"]["hidden_files"] += 1
                    if include_hidden:
                        finding("hidden_file", "info")

                if info.st_size > MAX_FILE_SIZE:
                    report["summary"]["large_files"] += 1
                    finding("large_file", "info",
                            f"{info.st_size} bytes")

                if path.suffix.lower() in REVIEW_EXTENSIONS:
                    report["summary"]["review_extensions"] += 1
                    finding("review_extension", "review",
                            path.suffix.lower())

                if os.name == "posix":
                    mode = stat.S_IMODE(info.st_mode)
                    if mode & stat.S_IWOTH:
                        report["summary"]["world_writable_files"] += 1
                        finding("world_writable", "warning",
                                oct(mode))
            except OSError as exc:
                report["summary"]["unreadable_files"] += 1
                report["errors"].append({
                    "path": str(path),
                    "error": str(exc),
                })

    return report
