
import sqlite3
import json

DB = "findit.db"

def connect():
    return sqlite3.connect(DB)

def initialize():

    con = connect()

    con.execute("""
        CREATE TABLE IF NOT EXISTS items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            item_type TEXT,
            image TEXT,
            email TEXT,
            features TEXT
        )
    """)

    con.commit()
    con.close()


def save_item(item_type, image, email, features):

    con = connect()

    con.execute(
        """INSERT INTO items
        (item_type, image, email, features)
        VALUES (?, ?, ?, ?)""",
        (
            item_type,
            image,
            email,
            json.dumps(features)
        )
    )

    con.commit()
    con.close()


def get_items(item_type):

    con = connect()
    con.row_factory = sqlite3.Row

    rows = con.execute(
        "SELECT * FROM items WHERE item_type = ?",
        (item_type,)
    ).fetchall()

    con.close()

    return [
        {
            "id": row["id"],
            "image": row["image"],
            "email": row["email"],
            "features": json.loads(row["features"])
        }
        for row in rows
    ]
