#!/usr/bin/env python3
"""
Python SQLite Query Studio — companion CLI by Programmer Mortada (المبرمج مرتضى).

Real SQLite work with the Python standard library only (sqlite3, csv, json):

  python3 sqlite_studio.py demo [--db sample.db]
      Create a clearly-labelled synthetic sample database and run real queries.
  python3 sqlite_studio.py import data.csv --db app.db --table my_table
  python3 sqlite_studio.py import data.json --db app.db --table my_table
      Import a CSV (RFC 4180 quoting) or JSON (array of objects) file into a table.
  python3 sqlite_studio.py query "SELECT ..." --db app.db [--csv out.csv]
      Execute real SQL, print an aligned table, optionally export CSV.
  python3 sqlite_studio.py schema --db app.db
      List tables, columns, types and row counts.

Contact: Instagram @hd34 (https://instagram.com/hd34) · +17633422732 · +447576061496
"""

import argparse
import csv
import math
import json
import re
import sqlite3
import sys
import time
from pathlib import Path

SAMPLE_CUSTOMERS = [
    (1, "Ali Hassan", "Baghdad", 34),
    (2, "Sara Omar", "Basra", 28),
    (3, "Omar Khalid", "Baghdad", 41),
    (4, "Layla Nour", "Erbil", 25),
    (5, "Yusif Adel", "Basra", None),
    (6, "Maha Sami", "Mosul", 37),
    (7, "Karim Rami", "Baghdad", 29),
    (8, "Nada Fares", "Erbil", 31),
]
SAMPLE_ORDERS = [
    (101, 1, "Laptop", 1, 850, "2026-11-02"),
    (102, 1, "Mouse", 2, 25, "2026-11-03"),
    (103, 2, "Keyboard", 1, 60, "2026-11-05"),
    (104, 3, "Monitor", 2, 220, "2026-11-07"),
    (105, 3, "Laptop", 1, 850, "2026-11-09"),
    (106, 4, "Headphones", 1, 90, "2026-11-11"),
    (107, 6, "Mouse", 3, 25, "2026-11-12"),
    (108, 6, "Keyboard", 2, 60, "2026-11-14"),
    (109, 7, "Monitor", 1, 220, "2026-11-15"),
    (110, 2, "Headphones", 2, 90, "2026-11-18"),
    (111, 8, "Laptop", 1, 850, "2026-11-20"),
    (112, 7, "Mouse", 1, 25, "2026-11-21"),
]

DEMO_QUERIES = [
    (
        "Total spent per customer (LEFT JOIN + GROUP BY)",
        "SELECT c.name, COUNT(o.id) AS orders_count, "
        "COALESCE(SUM(o.quantity * o.price), 0) AS total_spent "
        "FROM customers c LEFT JOIN orders o ON o.customer_id = c.id "
        "GROUP BY c.name ORDER BY total_spent DESC",
    ),
    (
        "Products ordered at least twice (GROUP BY + HAVING)",
        "SELECT product, COUNT(*) AS times_ordered, SUM(quantity) AS units, "
        "AVG(price) AS avg_price FROM orders "
        "GROUP BY product HAVING COUNT(*) >= 2 ORDER BY units DESC",
    ),
    (
        "Customers with no orders (LEFT JOIN ... IS NULL)",
        "SELECT c.name, c.city FROM customers c "
        "LEFT JOIN orders o ON o.customer_id = c.id WHERE o.id IS NULL",
    ),
]


def quote_ident(name: str) -> str:
    return '"' + name.replace('"', '""') + '"'


def valid_table_name(name: str) -> bool:
    return bool(re.match(r"^[^\W\d]\w*$", name, re.UNICODE))


def print_table(columns, rows):
    text_rows = [["NULL" if v is None else str(v) for v in row] for row in rows]
    widths = [len(c) for c in columns]
    for row in text_rows:
        for i, cell in enumerate(row):
            widths[i] = max(widths[i], len(cell))
    header = " | ".join(c.ljust(widths[i]) for i, c in enumerate(columns))
    print(header)
    print("-+-".join("-" * w for w in widths))
    for row in text_rows:
        print(" | ".join(cell.ljust(widths[i]) for i, cell in enumerate(row)))
    print(f"({len(rows)} row{'s' if len(rows) != 1 else ''})")


def run_query(conn: sqlite3.Connection, sql: str, csv_out: str | None = None):
    started = time.perf_counter()
    cur = conn.execute(sql)
    if cur.description is None:
        conn.commit()
        print(f"OK — statement executed, {cur.rowcount} row(s) affected "
              f"in {(time.perf_counter() - started) * 1000:.2f} ms")
        return
    columns = [d[0] for d in cur.description]
    rows = cur.fetchall()
    elapsed = (time.perf_counter() - started) * 1000
    print_table(columns, rows)
    print(f"Executed in {elapsed:.2f} ms")
    if csv_out:
        with open(csv_out, "w", newline="", encoding="utf-8") as fh:
            writer = csv.writer(fh)
            writer.writerow(columns)
            writer.writerows(rows)
        print(f"Exported {len(rows)} rows to {csv_out}")


def infer_cell(text):
    if text is None:
        return None
    stripped = str(text).strip()
    if stripped == "":
        return None
    if re.fullmatch(r"[+-]?(\d+\.?\d*|\.\d+)([eE][+-]?\d+)?", stripped):
        value = float(stripped)
        if not math.isfinite(value):
            return text  # e.g. 1e400 stays text instead of silent Infinity
        return int(value) if value.is_integer() and "." not in stripped and "e" not in stripped.lower() else value
    return text


def dedupe_columns(names):
    seen, out = set(), []
    for i, raw in enumerate(names):
        name = str(raw).strip() or f"column_{i + 1}"
        base, k = name, 2
        while name.lower() in seen:
            name = f"{base}_{k}"
            k += 1
        seen.add(name.lower())
        out.append(name)
    return out


def read_csv(path: Path):
    with path.open(newline="", encoding="utf-8-sig") as fh:
        raw = [row for row in csv.reader(fh) if not (len(row) == 1 and row[0].strip() == "")]
    if not raw:
        raise ValueError("CSV file is empty")
    columns = dedupe_columns(raw[0])
    rows = []
    for lineno, row in enumerate(raw[1:], start=2):
        if len(row) > len(columns):
            raise ValueError(f"CSV row {lineno} has {len(row)} fields, header has {len(columns)}")
        values = [infer_cell(v) for v in row] + [None] * (len(columns) - len(row))
        rows.append(values)
    return columns, rows


def read_json(path: Path):
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, list) or not data:
        raise ValueError("JSON must be a non-empty array of objects")
    names = []
    for obj in data:
        if not isinstance(obj, dict):
            raise ValueError("Every JSON item must be an object")
        for key in obj:
            if key not in names:
                names.append(key)
    columns = dedupe_columns(names)
    rows = []
    for obj in data:
        row = []
        for key in names:
            value = obj.get(key)
            if isinstance(value, bool):
                value = int(value)
            elif isinstance(value, (dict, list)):
                value = json.dumps(value, ensure_ascii=False)
            row.append(value)
        rows.append(row)
    return columns, rows


def column_sql_type(values):
    saw_number = saw_text = False
    for value in values:
        if value is None:
            continue
        if isinstance(value, (int, float)):
            saw_number = True
        else:
            saw_text = True
    if saw_text:
        return "TEXT"
    if saw_number:
        return "REAL" if any(isinstance(v, float) for v in values if v is not None) else "INTEGER"
    return "TEXT"


def cmd_demo(args):
    db_path = args.db or "sample.db"
    conn = sqlite3.connect(db_path)
    try:
        conn.executescript(
            """
            DROP TABLE IF EXISTS orders;
            DROP TABLE IF EXISTS customers;
            CREATE TABLE customers (
                id INTEGER PRIMARY KEY, name TEXT, city TEXT, age INTEGER
            );
            CREATE TABLE orders (
                id INTEGER PRIMARY KEY, customer_id INTEGER, product TEXT,
                quantity INTEGER, price REAL, ordered_on TEXT
            );
            """
        )
        conn.executemany("INSERT INTO customers VALUES (?, ?, ?, ?)", SAMPLE_CUSTOMERS)
        conn.executemany("INSERT INTO orders VALUES (?, ?, ?, ?, ?, ?)", SAMPLE_ORDERS)
        conn.commit()
        print("=" * 72)
        print("Python SQLite Query Studio — demo (synthetic sample data, not real data)")
        print(f"Database: {db_path}  |  customers: {len(SAMPLE_CUSTOMERS)} rows  |  "
              f"orders: {len(SAMPLE_ORDERS)} rows")
        print("By Programmer Mortada (المبرمج مرتضى)")
        for title, sql in DEMO_QUERIES:
            print("\n" + "-" * 72)
            print(title)
            print(sql + ";")
            run_query(conn, sql)
        print("\nTry your own:  python3 sqlite_studio.py query \"SELECT * FROM customers\" "
              f"--db {db_path}")
    finally:
        conn.close()


def cmd_import(args):
    path = Path(args.file)
    if not path.exists():
        print(f"Error: file not found: {path}", file=sys.stderr)
        return 1
    table = args.table or re.sub(r"[^\w]+", "_", path.stem, flags=re.UNICODE).strip("_")
    if not valid_table_name(table):
        print(f"Error: invalid table name: {table!r} (use --table with letters/digits/underscore)",
              file=sys.stderr)
        return 1
    try:
        if path.suffix.lower() == ".json":
            columns, rows = read_json(path)
        else:
            columns, rows = read_csv(path)
    except (ValueError, json.JSONDecodeError, OSError, UnicodeDecodeError) as exc:
        print(f"Error: could not read {path}: {exc}", file=sys.stderr)
        return 1
    types = [column_sql_type([row[i] for row in rows]) for i in range(len(columns))]
    conn = sqlite3.connect(args.db)
    try:
        conn.execute(f"DROP TABLE IF EXISTS {quote_ident(table)}")
        defs = ", ".join(f"{quote_ident(c)} {t}" for c, t in zip(columns, types))
        conn.execute(f"CREATE TABLE {quote_ident(table)} ({defs})")
        placeholders = ", ".join("?" * len(columns))
        conn.executemany(f"INSERT INTO {quote_ident(table)} VALUES ({placeholders})", rows)
        conn.commit()
        print(f"Imported {len(rows)} rows x {len(columns)} columns into table "
              f"'{table}' in {args.db}")
        print("Columns: " + ", ".join(f"{c} {t}" for c, t in zip(columns, types)))
    finally:
        conn.close()
    return 0


def cmd_query(args):
    conn = sqlite3.connect(args.db)
    try:
        run_query(conn, args.sql, args.csv)
    except sqlite3.Error as exc:
        print(f"SQL error: {exc}", file=sys.stderr)
        return 1
    finally:
        conn.close()
    return 0


def cmd_schema(args):
    conn = sqlite3.connect(args.db)
    try:
        tables = [r[0] for r in conn.execute(
            "SELECT name FROM sqlite_master WHERE type='table' "
            "AND name NOT LIKE 'sqlite_%' ORDER BY name")]
        if not tables:
            print(f"No tables in {args.db} yet. Import one or run: "
                  f"python3 sqlite_studio.py demo --db {args.db}")
            return 0
        print(f"Schema of {args.db}: {len(tables)} table(s)")
        for table in tables:
            cols = conn.execute(f"PRAGMA table_info({quote_ident(table)})").fetchall()
            count = conn.execute(f"SELECT COUNT(*) FROM {quote_ident(table)}").fetchone()[0]
            print(f"\n{table}  ({count} rows)")
            for _cid, name, ctype, notnull, _default, pk in cols:
                flags = (" PRIMARY KEY" if pk else "") + (" NOT NULL" if notnull else "")
                print(f"  - {name}: {ctype or 'ANY'}{flags}")
    finally:
        conn.close()
    return 0


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Python SQLite Query Studio by Programmer Mortada — "
                    "real SQLite import/query/schema tools (standard library only).")
    sub = parser.add_subparsers(dest="command", required=True)

    p_demo = sub.add_parser("demo", help="Create synthetic sample DB and run real queries")
    p_demo.add_argument("--db", default="sample.db", help="Database file (default: sample.db)")
    p_demo.set_defaults(func=cmd_demo)

    p_import = sub.add_parser("import", help="Import CSV/JSON file into a table")
    p_import.add_argument("file", help="CSV or JSON file to import")
    p_import.add_argument("--db", default="app.db", help="Database file (default: app.db)")
    p_import.add_argument("--table", default=None, help="Table name (default: from file name)")
    p_import.set_defaults(func=cmd_import)

    p_query = sub.add_parser("query", help="Execute SQL against a database")
    p_query.add_argument("sql", help="SQL statement to execute")
    p_query.add_argument("--db", default="app.db", help="Database file (default: app.db)")
    p_query.add_argument("--csv", default=None, help="Also export the result to this CSV file")
    p_query.set_defaults(func=cmd_query)

    p_schema = sub.add_parser("schema", help="Show tables, columns and row counts")
    p_schema.add_argument("--db", default="app.db", help="Database file (default: app.db)")
    p_schema.set_defaults(func=cmd_schema)

    args = parser.parse_args(argv)
    try:
        result = args.func(args)
    except sqlite3.Error as exc:
        print(f"Error: database problem: {exc}", file=sys.stderr)
        return 1
    except (OSError, UnicodeDecodeError) as exc:
        print(f"Error: file problem: {exc}", file=sys.stderr)
        return 1
    return result if isinstance(result, int) else 0


if __name__ == "__main__":
    sys.exit(main())
