# metadata-catalog

Сканер метаданных. Обходит базу SQLite и CSV-файлы, собирает имена таблиц, типы колонок, количество строк и примеры значений и сохраняет результат в `catalog.json`. Сами данные не обрабатываются.

## Установка

Нужен Python 3.9 или новее.

```bash
git clone https://github.com/x0rf/metadata-catalog.git
cd metadata-catalog
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

## Запуск

```bash
python main.py
```

Источники данных задаются в `sources.yaml`. Результат сохраняется в `catalog.json`.

## Тесты

```bash
python -m pytest
```
