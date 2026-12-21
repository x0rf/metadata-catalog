import sqlite3

from sqlalchemy import create_engine

from .base import BaseConnector
from ..quality import analyze_sql_column


def _quote_identifier(name):
    """Безопасно заключить имя таблицы/колонки SQLite в двойные кавычки."""
    return '"' + name.replace('"', '""') + '"'


class SQLiteConnector(BaseConnector):
    """Сканер схемы и примеров из SQLite."""

    def scan(self):
        result = {
            "id": self.source_id,
            "type": "sqlite",
            "path": self.path,
            "tables": [],
        }

        # Отдельное SQLAlchemy-соединение для статистики (quality.py ждёт его)
        engine = create_engine(f"sqlite:///{self.path}")

        # Контекстный менеджер гарантирует закрытие соединения.
        with sqlite3.connect(self.path) as connection, engine.connect() as sa_conn:
            connection.row_factory = sqlite3.Row
            table_rows = connection.execute(
                """
                SELECT name
                FROM sqlite_master
                WHERE type = 'table' AND name NOT LIKE 'sqlite_%'
                ORDER BY name
                """
            ).fetchall()

            for table_row in table_rows:
                table_name = table_row["name"]
                quoted_table = _quote_identifier(table_name)

                column_rows = connection.execute(
                    f"PRAGMA table_info({quoted_table})"
                ).fetchall()

                columns = []
                for column_row in column_rows:
                    column_name = column_row["name"]
                    quoted_column = _quote_identifier(column_name)

                    sample_rows = connection.execute(
                        f"""
                        SELECT {quoted_column}
                        FROM {quoted_table}
                        WHERE {quoted_column} IS NOT NULL
                        LIMIT 5
                        """
                    ).fetchall()

                    columns.append({
                        "name": column_name,
                        "type": column_row["type"] or "UNKNOWN",
                        "samples": [row[0] for row in sample_rows],
                        **analyze_sql_column(sa_conn, table_name, column_name),
                    })

                row_count = connection.execute(
                    f"SELECT COUNT(*) FROM {quoted_table}"
                ).fetchone()[0]

                result["tables"].append({
                    "name": table_name,
                    "row_count": row_count,
                    "columns": columns,
                })

        engine.dispose()
        return result
