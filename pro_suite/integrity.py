import json
from datetime import datetime, timezone
from pathlib import Path

from .hashing import sha256_file


def collect_hashes(directory):
    root = Path(directory).resolve()
    hashes, errors = {}, []
    import os

    for current, dirs, names in os.walk(root, followlinks=False):
        current_path = Path(current)
        dirs[:] = [
            name for name in dirs
            if not (current_path / name).is_symlink()
        ]
        for name in names:
            path = current_path / name
            try:
                if path.is_symlink() or not path.is_file():
                    continue
                rel = path.relative_to(root).as_posix()
                hashes[rel] = sha256_file(path)
            except OSError as exc:
                errors.append({"path": str(path), "error": str(exc)})
    return hashes, errors


def create_baseline(directory, baseline_path):
    root = Path(directory).resolve(strict=True)
    if not root.is_dir():
        raise ValueError("المسار ليس مجلداً.")
    destination = Path(baseline_path).expanduser().resolve()
    if destination == root or root in destination.parents:
        raise ValueError("يجب حفظ سجل البصمات خارج المجلد الجاري فحصه.")

    hashes, errors = collect_hashes(root)
    data = {
        "format": "python-pro-suite-baseline",
        "version": 1,
        "algorithm": "SHA-256",
        "created_at": datetime.now(timezone.utc).isoformat(),
        "root": str(root),
        "files": hashes,
        "collection_errors": errors,
    }
    destination.parent.mkdir(parents=True, exist_ok=True)
    temp = destination.with_suffix(destination.suffix + ".tmp")
    temp.write_text(json.dumps(data, ensure_ascii=False, indent=2),
                    encoding="utf-8")
    temp.replace(destination)
    return {
        "baseline_path": str(destination),
        "files_recorded": len(hashes),
        "collection_errors": len(errors),
    }


def verify_baseline(directory, baseline_path):
    root = Path(directory).resolve(strict=True)
    source = Path(baseline_path)
    data = json.loads(source.read_text(encoding="utf-8"))

    if data.get("format") != "python-pro-suite-baseline":
        raise ValueError("ملف سجل البصمات غير معروف.")
    if data.get("algorithm") != "SHA-256":
        raise ValueError("خوارزمية البصمات غير مدعومة.")
    if data.get("root") != str(root):
        raise ValueError("المجلد لا يطابق المجلد المسجل.")
    previous = data.get("files")
    if not isinstance(previous, dict):
        raise ValueError("بيانات سجل البصمات غير سليمة.")

    current, errors = collect_hashes(root)
    old_keys, new_keys = set(previous), set(current)
    common = old_keys & new_keys

    return {
        "tool": "Python Pro Suite",
        "created_at": datetime.now(timezone.utc).isoformat(),
        "root": str(root),
        "baseline_created_at": data.get("created_at"),
        "summary": {
            "unchanged": sum(previous[k] == current[k] for k in common),
            "modified": sum(previous[k] != current[k] for k in common),
            "added": len(new_keys - old_keys),
            "missing": len(old_keys - new_keys),
            "read_errors": len(errors),
        },
        "unchanged": sorted(k for k in common if previous[k] == current[k]),
        "modified": sorted(k for k in common if previous[k] != current[k]),
        "added": sorted(new_keys - old_keys),
        "missing": sorted(old_keys - new_keys),
        "errors": errors,
    }
