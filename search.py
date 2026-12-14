
import argparse
import json

from src.search_engine import SearchEngine


def main():
    parser = argparse.ArgumentParser(
        description="Data Discovery Tool — умный поиск"
    )

    parser.add_argument(
        "--query",
        type=str,
        required=True,
        help="Поисковый запрос",
    )

    parser.add_argument(
        "--top-k",
        type=int,
        default=10,
        help="Количество результатов",
    )

    parser.add_argument(
        "--catalog",
        type=str,
        default="catalog.json",
        help="Путь к каталогу",
    )

    args = parser.parse_args()

    engine = SearchEngine(
        catalog_path=args.catalog
    )

    result = engine.search(
        query=args.query,
        top_k=args.top_k,
    )

    print("\nРЕЗУЛЬТАТ ПОИСКА:")
    print(
        json.dumps(
            result,
            ensure_ascii=False,
            indent=4,
        )
    )


if __name__ == "__main__":
    main()
