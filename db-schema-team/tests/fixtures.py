"""Готові відповіді агентів для тестів системи проєктування БД."""

REQUEST = "Система онлайн-бібліотеки: читачі можуть брати книги та залишати відгуки."

GOOD_SCHEMA = {
    "title": "Онлайн-бібліотека",
    "domain_summary": "Схема БД для обліку читачів, книг та видач.",
    "tables": [
        {
            "name": "readers",
            "description": "Зареєстровані читачі бібліотеки",
            "columns": [
                {
                    "name": "id",
                    "data_type": "BIGINT",
                    "nullable": False,
                    "is_primary_key": True,
                    "unique": True,
                },
                {
                    "name": "email",
                    "data_type": "VARCHAR(255)",
                    "nullable": False,
                    "is_primary_key": False,
                    "unique": True,
                },
            ],
            "foreign_keys": [],
        },
        {
            "name": "books",
            "description": "Каталог книг",
            "columns": [
                {
                    "name": "id",
                    "data_type": "BIGINT",
                    "nullable": False,
                    "is_primary_key": True,
                    "unique": True,
                },
                {
                    "name": "title",
                    "data_type": "VARCHAR(255)",
                    "nullable": False,
                    "is_primary_key": False,
                    "unique": False,
                },
            ],
            "foreign_keys": [],
        },
        {
            "name": "loans",
            "description": "Факти видачі книг читачам",
            "columns": [
                {
                    "name": "id",
                    "data_type": "BIGINT",
                    "nullable": False,
                    "is_primary_key": True,
                    "unique": True,
                },
                {
                    "name": "reader_id",
                    "data_type": "BIGINT",
                    "nullable": False,
                    "is_primary_key": False,
                    "unique": False,
                },
                {
                    "name": "book_id",
                    "data_type": "BIGINT",
                    "nullable": False,
                    "is_primary_key": False,
                    "unique": False,
                },
            ],
            "foreign_keys": [
                {
                    "column": "reader_id",
                    "ref_table": "readers",
                    "ref_column": "id",
                    "on_delete": "RESTRICT",
                },
                {
                    "column": "book_id",
                    "ref_table": "books",
                    "ref_column": "id",
                    "on_delete": "RESTRICT",
                },
            ],
        },
    ],
    "assumptions": ["Одна книга може бути видана одному читачеві в момент часу."],
}

NORM_OK = {
    "score": 5,
    "issues": [],
    "summary": "Схема відповідає 3NF, транзитивних залежностей немає.",
}

INDEX_OK = {
    "recommendations": [
        {
            "table": "loans",
            "columns": ["reader_id"],
            "index_type": "BTREE",
            "reason": "Швидкий пошук усіх видач конкретного читача",
        },
        {
            "table": "loans",
            "columns": ["book_id"],
            "index_type": "BTREE",
            "reason": "Перевірка статусу книги та історії видач",
        },
    ],
    "query_notes": ["Для історії видач варто передбачити фільтрацію за датою повернення."],
}

APPROVE = {"decision": "APPROVE", "comments": []}
