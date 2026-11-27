
from pathlib import Path
from datetime import datetime
from decimal import Decimal
import json

from sqlalchemy import text

from backend.core.database import engine


TABLES = ["analysis_history", "analysis_foods"]

BACKUP_DIR = Path(__file__).resolve().parents[2] / "backups"


def sql_literal(value):
    if value is None:
        return "NULL"

    if isinstance(value, bool):
        return "1" if value else "0"

    if isinstance(value, (int, float, Decimal)):
        return str(value)

    if isinstance(value, (datetime,)):
        value = value.strftime("%Y-%m-%d %H:%M:%S")

    if isinstance(value, (dict, list)):
        value = json.dumps(value, ensure_ascii=False)

    value = str(value)

    # MySQL string escaping
    value = (
        value.replace("\\", "\\\\")
        .replace("'", "''")
        .replace("\0", "\\0")
        .replace("\n", "\\n")
        .replace("\r", "\\r")
        .replace("\x1a", "\\Z")
    )

    return f"'{value}'"


def main():
    BACKUP_DIR.mkdir(parents=True, exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_path = BACKUP_DIR / f"analysis_backup_{timestamp}.sql"

    with engine.connect() as conn:
        with backup_path.open("w", encoding="utf-8") as output:
            output.write(
                "-- FoodCalorieAI analysis backup\n"
                "SET NAMES utf8mb4;\n"
                "SET FOREIGN_KEY_CHECKS=0;\n\n"
            )

            for table in TABLES:
                create_sql = conn.execute(
                    text(f"SHOW CREATE TABLE `{table}`")
                ).fetchone()[1]

                output.write(f"-- Table: {table}\n")
                output.write(f"DROP TABLE IF EXISTS `{table}`;\n")
                output.write(create_sql + ";\n\n")

                result = conn.execute(
                    text(f"SELECT * FROM `{table}`")
                )

                columns = list(result.keys())
                column_sql = ", ".join(
                    f"`{column}`" for column in columns
                )

                count = 0

                for row in result:
                    values = ", ".join(
                        sql_literal(value) for value in row
                    )

                    output.write(
                        f"INSERT INTO `{table}` "
                        f"({column_sql}) VALUES ({values});\n"
                    )

                    count += 1

                output.write("\n")
                print(f"{table}: {count} records")

            output.write("SET FOREIGN_KEY_CHECKS=1;\n")

    print(f"Backup created: {backup_path}")


if __name__ == "__main__":
    main()
