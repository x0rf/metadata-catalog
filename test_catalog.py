
from src.catalog import DataCatalog

catalog = DataCatalog()

# Создаем тестовый источник
catalog.add_source({
    "id": "test_db",
    "type": "sqlite",
    "tables": [
        {
            "name": "Customer",
            "row_count": 59,
            "columns": [
                {"name": "CustomerId", "type": "INTEGER"},
                {"name": "Email",
    "type": "TEXT",
    "null_count": 2,
    "unique_count": 57}
            ]
        },
        {
            "name": "Album",
            "row_count": 347,
            "columns": [
                {"name": "Title", "type": "TEXT"}
            ]
        }
    ]
})

# Проверяем добавление источника
print("Источников:", len(catalog.sources))

# Проверяем получение схемы
print("\nСхема Customer:")
print(catalog.get_schema("Customer"))

# Проверяем поиск таблиц
print("\nПоиск Customer:")
print(catalog.search_tables("customer"))

# Проверяем поиск колонок
print("\nПоиск Email:")
print(catalog.search_columns("email"))

# Проверяем загрузку JSON
print("\nПроверка загрузки JSON:")
loaded = DataCatalog.load_json("catalog.json")
print("Источников в JSON:", len(loaded.sources))


print("\nПроверка дополнительной статистики:")

schema = catalog.get_schema("Customer")

email_column = schema["columns"][1]

print("Количество пустых:", email_column["null_count"])
print("Уникальных значений:", email_column["unique_count"])