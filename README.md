# Python Pro Suite

**Version:** 1.0.0  
**Type:** Offline defensive file-auditing toolkit  
**Python:** 3.10 or newer

## Features
- Local directory inventory and review.
- Hidden-file, large-file and selected-extension indicators.
- Basic world-writable permission checks on POSIX systems.
- SHA-256 integrity baselines.
- Detection of changed, added, missing and unchanged files.
- Timestamped JSON reports.
- Unit tests.

## Run on Android
1. Install a Python environment such as Pydroid 3 or Termux.
2. Extract the ZIP archive.
3. Open the extracted `Python-Pro-Suite-Final` folder.
4. Run `python main.py` from that folder.

Termux command:
```sh
pkg install python
cd ~/storage/downloads/Python-Pro-Suite-Final
python main.py
```
If storage is not set up in Termux, run `termux-setup-storage` and approve Android's prompt.

## Run tests
```sh
python -m unittest discover -s tests -v
```

## Safety and limitations
- The program is offline and performs no network scanning or remote access.
- It does not delete, quarantine, or modify scanned files.
- Scan only folders you own or are authorized to inspect.
- Extension, hidden-file and permission findings are review indicators, not proof of malware.
- SHA-256 baselines detect changes relative to the saved baseline; protect the baseline file from tampering.
- Android storage permissions vary by Android version and Python environment.
