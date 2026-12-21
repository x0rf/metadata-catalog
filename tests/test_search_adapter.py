from src.search_adapter import adapt_sources_to_documents, table_to_text


def test_table_to_text_includes_table_and_column_context():
    source = {
        "id": "shop_db",
        "type": "sqlite",
    }
    table = {
        "name": "Customer",
        "row_count": 59,
        "columns": [
            {
                "name": "Email",
                "type": "NVARCHAR(60)",
                "pii_type": "email",
                "samples": ["luisg@embraer.com.br", "leonekohler@surfeu.de"],
            },
            {
                "name": "CustomerId",
                "type": "INTEGER",
                "samples": [1, 2],
            },
        ],
    }

    text = table_to_text(source, table)

    assert "shop_db" in text
    assert "sqlite" in text
    assert "Customer" in text
    assert "Email" in text
    assert "NVARCHAR(60)" in text
    assert "email" in text
    assert "luisg@embraer.com.br" in text
    assert "CustomerId" in text


def test_adapt_sources_to_documents_format_and_missing_fields():
    sources = [
        {
            "id": "csv_src",
            "type": "csv",
            "tables": [
                {
                    "name": "employees.csv",
                    "columns": [
                        {"name": "id", "type": "INTEGER"},
                        {"name": "role", "type": "TEXT", "samples": []},
                    ],
                }
            ],
        }
    ]

    docs = adapt_sources_to_documents(sources)

    assert len(docs) == 1
    doc = docs[0]

    assert doc["id"] == "csv_src:employees.csv"
    assert doc["source"] == "csv_src"
    assert doc["source_type"] == "csv"
    assert doc["table"] == "employees.csv"
    assert doc["row_count"] is None
    assert doc["columns"] == ["id", "role"]
    assert isinstance(doc["text"], str)
    assert "employees.csv" in doc["text"]