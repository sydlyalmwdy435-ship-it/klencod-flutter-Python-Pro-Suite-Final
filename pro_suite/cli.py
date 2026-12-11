from pathlib import Path
import json

from .config import APP_NAME, VERSION, BASELINE_DIR, prepare_directories
from .paths import validate_directory
from .scanner import scan_directory
from .integrity import create_baseline, verify_baseline
from .reports import save_json_report


def ask_directory():
    raw = input("أدخل مسار المجلد: ").strip()
    try:
        return validate_directory(raw)
    except (ValueError, OSError) as exc:
        print(f"تعذر قبول المسار: {exc}")
        return None


def menu():
    print("\n" + "=" * 52)
    print(f" {APP_NAME} v{VERSION}")
    print(" أداة تدقيق دفاعية محلية")
    print("=" * 52)
    print("1) فحص مجلد محلي")
    print("2) إنشاء سجل سلامة SHA-256")
    print("3) مقارنة المجلد بسجل سابق")
    print("4) معلومات البرنامج")
    print("0) خروج")


def run_scan():
    folder = ask_directory()
    if folder is None:
        return
    print("جارٍ الفحص...")
    result = scan_directory(folder)
    output = save_json_report(result, "audit")
    print(json.dumps(result["summary"], ensure_ascii=False, indent=2))
    print(f"التقرير محفوظ: {output}")


def run_baseline():
    folder = ask_directory()
    if folder is None:
        return
    name = input("اسم سجل البصمات (مثال my_files): ").strip()
    if not name or Path(name).name != name:
        print("اسم غير صالح.")
        return
    destination = BASELINE_DIR / f"{name}.json"
    try:
        result = create_baseline(folder, destination)
        print(json.dumps(result, ensure_ascii=False, indent=2))
    except (OSError, ValueError) as exc:
        print(f"تعذر إنشاء السجل: {exc}")


def run_verify():
    folder = ask_directory()
    if folder is None:
        return
    baselines = sorted(BASELINE_DIR.glob("*.json"))
    if not baselines:
        print("لا توجد سجلات. أنشئ سجلاً أولاً.")
        return
    print("\nالسجلات المتاحة:")
    for index, path in enumerate(baselines, 1):
        print(f"{index}) {path.name}")
    choice = input("اختر رقم السجل: ").strip()
    if not choice.isdigit() or not 1 <= int(choice) <= len(baselines):
        print("اختيار غير صالح.")
        return
    try:
        result = verify_baseline(folder, baselines[int(choice) - 1])
        output = save_json_report(result, "integrity")
        print(json.dumps(result["summary"], ensure_ascii=False, indent=2))
        print(f"التقرير محفوظ: {output}")
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print(f"تعذر التحقق: {exc}")


def main():
    prepare_directories()
    while True:
        menu()
        choice = input("اختيارك: ").strip()
        if choice == "1":
            run_scan()
        elif choice == "2":
            run_baseline()
        elif choice == "3":
            run_verify()
        elif choice == "4":
            print(f"{APP_NAME} v{VERSION}")
            print("يعمل محلياً ولا يتصل بالإنترنت.")
            print("لا يحذف الملفات ولا يعدلها.")
            print("النتائج مؤشرات للمراجعة وليست حكماً بوجود برمجية ضارة.")
        elif choice == "0":
            print("إلى اللقاء.")
            return 0
        else:
            print("اختيار غير معروف.")
        input("\nاضغط Enter للعودة للقائمة...")


if __name__ == "__main__":
    raise SystemExit(main())
