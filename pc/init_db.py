"""
init_db.py  --  run ONCE on your PC to create the SQLite database.

SQLite is a database that lives in a single file (here: readings.db).
Python has it built in via the 'sqlite3' module, so there is nothing to install.

Run it with:   python init_db.py
It is safe to run more than once (it will not delete existing data).
"""

import sqlite3

DB_FILE = "readings.db"


def create_database():
    conn = sqlite3.connect(DB_FILE)   # open (and create if missing) the .db file
    cursor = conn.cursor()            # a cursor runs SQL commands

    # Create the table only if it does not already exist.
    #   id          -> unique number for each row, filled in automatically
    #   temperature -> REAL means a decimal number (e.g. 24.5)
    #   humidity    -> REAL
    #   timestamp   -> TEXT, the date/time we received the reading
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS readings (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            temperature REAL,
            humidity    REAL,
            timestamp   TEXT
        )
        """
    )

    conn.commit()   # save the change to disk (without this, nothing is saved!)
    conn.close()    # close the connection
    print("OK: database '{}' is ready with table 'readings'.".format(DB_FILE))


if __name__ == "__main__":
    create_database()
