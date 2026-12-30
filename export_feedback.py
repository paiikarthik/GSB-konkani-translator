import sqlite3
import csv
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

DB_PATH = BASE_DIR / "feedback.db"


def export_csv(query, filename):

    conn = sqlite3.connect(DB_PATH)

    cursor = conn.cursor()

    cursor.execute(query)

    rows = cursor.fetchall()

    columns = [column[0] for column in cursor.description]

    with open(BASE_DIR / filename, "w",
              newline="", encoding="utf-8-sig") as file:

        writer = csv.writer(file)

        writer.writerow(columns)

        writer.writerows(rows)

    conn.close()

    print(f"{filename}: {len(rows)} records exported")


if __name__ == "__main__":

    export_csv(
        "SELECT * FROM feedback",
        "all_feedback.csv"
    )

    export_csv(
        "SELECT * FROM feedback WHERE is_correct = 0",
        "corrections.csv"
    )