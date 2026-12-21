import json
import sys
from pathlib import Path


def validate_catalog(catalog_path: str) -> list[str]:
    errors = []
    path = Path(catalog_path)

    if not path.exists():
        return [f"Файл каталога не найден: {path}"]

    try:
        raw_text = path.read_text(encoding="utf-8")
        data = json.loads(raw_text)
    except json.JSONDecodeError as exc:
        return [f"Некорректный JSON в {path}: {exc}"]

    if not isinstance(data, dict) or not data:
        return ["Каталог пуст или корневой элемент не является объектом (dict)"]

    for key, value in data.items():
        if isinstance(value, list) and len(value) == 0:
            errors.append(f"Пустой список по ключу '{key}'")

    return errors


def main() -> int:
    target = sys.argv[1] if len(sys.argv) > 1 else "catalog.json"
    errors = validate_catalog(target)
    if errors:
        print("ВАЛИДАЦИЯ НЕ ПРОЙДЕНА:")
        for err in errors:
            print(f" - {err}")
        return 1

    print(f"OK: {target} существует, является валидным JSON и не содержит пустых списков.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())