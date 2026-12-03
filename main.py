"""Сканер метаданных: читает sources.yaml, обходит источники, пишет catalog.json.

Контракт для коннекторов (их пишет Никос):
  src/connectors/__init__.py должен содержать функцию
      get_connector(source: dict)
  где source — один элемент из sources.yaml (id, type, path).
  Она возвращает объект с методом scan(), который отдаёт dict:
      {"id": ..., "type": ..., "path": ...,
       "tables": [{"name": ..., "row_count": ...,
                   "columns": [{"name": ..., "type": ..., "samples": [...]}]}]}
Пока коннекторов нет, main.py записывает источники с пустым списком tables.
"""
import argparse
import json
import logging
import sys
from datetime import datetime, timezone

import yaml

try:
    from src.connectors import get_connector
except ImportError:
    get_connector = None

log = logging.getLogger("main")


def parse_args():
    p = argparse.ArgumentParser(description="Сбор метаданных из источников данных")
    p.add_argument("--config", default="sources.yaml", help="путь к YAML-конфигу")
    p.add_argument("--output", default="catalog.json", help="куда сохранить каталог")
    return p.parse_args()


def scan_source(source: dict) -> dict:
    if get_connector is None:
        log.warning("Коннекторы не подключены, источник %s пропущен без сканирования",
                    source["id"])
        return {"id": source["id"], "type": source["type"],
                "path": source["path"], "tables": []}
    return get_connector(source).scan()


def main() -> int:
    logging.basicConfig(level=logging.INFO,
                        format="%(asctime)s [%(levelname)s] %(message)s")
    args = parse_args()

    log.info("Читаю конфиг %s", args.config)
    with open(args.config, encoding="utf-8") as f:
        sources = yaml.safe_load(f)["sources"]
    log.info("Источников в конфиге: %d", len(sources))

    catalog = {"generated_at": datetime.now(timezone.utc).isoformat(), "sources": []}
    errors = 0
    for source in sources:
        log.info("Обрабатываю источник %s (%s)", source["id"], source["type"])
        try:
            catalog["sources"].append(scan_source(source))
        except Exception:
            errors += 1
            log.exception("Не удалось обработать источник %s", source["id"])

    with open(args.output, "w", encoding="utf-8") as f:
        json.dump(catalog, f, ensure_ascii=False, indent=2, default=str)
    log.info("Готово: %d источников, ошибок %d. Результат: %s",
             len(catalog["sources"]), errors, args.output)
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
