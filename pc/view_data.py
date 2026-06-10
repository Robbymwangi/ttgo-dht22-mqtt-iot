"""
view_data.py  --  quick way to SEE what is stored in the database.

Run it with:   python view_data.py
Prints the 20 most recent readings. Great for a report screenshot.
"""

import sqlite3

DB_FILE = "readings.db"


def show_recent(limit=20):
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()

    # Count how many rows we have in total.
    total = cursor.execute("SELECT COUNT(*) FROM readings").fetchone()[0]
    print("Total readings stored:", total)
    print("-" * 55)
    print("{:>4}  {:>8}  {:>8}  {:<19}".format("id", "temp", "hum", "timestamp"))
    print("-" * 55)

    # ORDER BY id DESC = newest first ; LIMIT = only this many rows.
    rows = cursor.execute(
        "SELECT id, temperature, humidity, timestamp "
        "FROM readings ORDER BY id DESC LIMIT ?",
        (limit,),
    ).fetchall()

    for row in rows:
        row_id, temp, hum, ts = row
        print("{:>4}  {:>8}  {:>8}  {:<19}".format(row_id, temp, hum, ts))

    conn.close()


if __name__ == "__main__":
    show_recent()
