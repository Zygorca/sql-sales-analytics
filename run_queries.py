"""Build retail.db, create the view, and run every query in queries.sql.

Run: python run_queries.py
Uses only the Python standard library.
"""
import sqlite3
from pathlib import Path

import build_database


HERE = Path(__file__).parent


def load_queries() -> list[tuple[str, str]]:
    """Split queries.sql into (title, sql) pairs using '-- Q' title lines."""
    queries, title, lines = [], None, []
    for line in (HERE / "queries.sql").read_text().splitlines():
        if line.startswith("-- Q"):
            if title:
                queries.append((title, "\n".join(lines).strip()))
            title = line[3:].strip()
            lines = []
        elif title:
            lines.append(line)
    if title:
        queries.append((title, "\n".join(lines).strip()))
    return queries


def print_table(columns: list[str], rows: list[tuple]) -> None:
    if not rows:
        print("  (no rows)")
        return

    text = [
        [
            ""
            if value is None
            else f"{value:,.1f}" if isinstance(value, float) else str(value)
            for value in row
        ]
        for row in rows
    ]
    widths = [
        max(len(column), *(len(row[index]) for row in text))
        for index, column in enumerate(columns)
    ]
    print("  " + " | ".join(
        column.ljust(width)
        for column, width in zip(columns, widths)
    ))
    print("  " + "-+-".join("-" * width for width in widths))
    for row in text:
        print("  " + " | ".join(
            value.ljust(width)
            for value, width in zip(row, widths)
        ))


def main() -> None:
    build_database.main()
    conn = sqlite3.connect(build_database.DB_FILE)
    conn.executescript((HERE / "views.sql").read_text())

    for title, sql in load_queries():
        print(f"\n{title}")
        cursor = conn.execute(sql)
        columns = [description[0] for description in cursor.description]
        print_table(columns, cursor.fetchall())

    conn.close()


if __name__ == "__main__":
    main()
