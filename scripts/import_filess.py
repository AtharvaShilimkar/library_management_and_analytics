"""Initialize an empty hosted database using the checked-out repository."""
import csv
import os
import subprocess
from pathlib import Path

TABLES = ("authors", "categories", "books", "book_copies", "members", "loans", "fines")


def mysql(sql):
    command = [
        "mysql", "--batch", "--skip-column-names", "--ssl-mode=REQUIRED",
        "--protocol=TCP", "--connect-timeout=15", "--default-character-set=utf8mb4",
        "--host", os.environ["MYSQL_HOST"], "--port", os.environ["MYSQL_PORT"],
        "--user", os.environ["MYSQL_USER"], "--database", os.environ["MYSQL_DATABASE"],
    ]
    # Keep server errors useful without echoing INSERT batches into the job log.
    result = subprocess.run(command, input=sql, text=True, capture_output=True)
    if result.returncode:
        errors = [line for line in result.stderr.splitlines() if line.startswith("ERROR")]
        raise SystemExit(errors[-1] if errors else "MySQL client failed.")
    return result.stdout.strip()


def hosted_sql(path):
    local_only = {"CREATE DATABASE IF NOT EXISTS library_management;", "USE library_management;"}
    return "\n".join(line for line in Path(path).read_text().splitlines()
                     if line.strip() not in local_only)


def main():
    for key in ("MYSQL_HOST", "MYSQL_PORT", "MYSQL_USER", "MYSQL_DATABASE", "MYSQL_PWD"):
        if not os.getenv(key):
            raise SystemExit("Missing secret " + ("MYSQL_PASSWORD" if key == "MYSQL_PWD" else key))
    mode = os.getenv("FILESS_MODE", "check")
    print("Connected to MySQL", mysql("SELECT VERSION();"))
    if mode == "check":
        print("Tables and views:", mysql("SELECT COUNT(*) FROM information_schema.tables WHERE table_schema=DATABASE();"))
        print("Connection check passed. Run import on an empty database to test creation permissions.")
        return
    if mode != "import":
        raise SystemExit("Choose check or import.")
    if mysql("SHOW FULL TABLES;") or mysql(
        "SELECT routine_name FROM information_schema.routines WHERE routine_schema=DATABASE();"
    ):
        raise SystemExit("Import requires an empty database. Existing objects were preserved.")
    for path in ("schema/schema.sql", "views/analytical_views.sql", "procedures/procedures.sql"):
        print("Creating objects from", path, flush=True)
        mysql(hosted_sql(path))
    statements = ["START TRANSACTION;"]
    counts = {}
    for table in TABLES:
        with Path(f"data/{table}.csv").open(encoding="utf-8-sig", newline="") as source:
            rows = csv.reader(source)
            columns = ", ".join(f"`{column}`" for column in next(rows))
            values = []
            for row in rows:
                literals = ["X'" + value.encode().hex() + "'" if value else "NULL" for value in row]
                # Convert bytes to text before MySQL coerces numeric and date columns.
                literals = [f"CONVERT({v} USING utf8mb4)" if v != "NULL" else v for v in literals]
                values.append("(" + ", ".join(literals) + ")")
            counts[table] = len(values)
            for start in range(0, len(values), 100):
                batch = ", ".join(values[start:start + 100])
                statements.append(f"INSERT INTO {table} ({columns}) VALUES {batch};")
    statements.append("COMMIT;")
    mysql("\n".join(statements))
    for table, expected in counts.items():
        actual = int(mysql(f"SELECT COUNT(*) FROM {table};"))
        if actual != expected:
            raise SystemExit(f"{table}: expected {expected}, found {actual}")
        print(f"{table}: verified {actual} rows")
    mysql("SELECT * FROM monthly_library_activity LIMIT 1;")


if __name__ == "__main__":
    main()
