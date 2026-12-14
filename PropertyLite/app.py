import os

import pymysql
from flask import Flask, jsonify, request

app = Flask(__name__)

DB_CONFIG = {
    "host": os.environ["DB_HOST"],
    "user": os.environ["DB_USER"],
    "password": os.environ["DB_PASSWORD"],
    "database": os.environ["DB_NAME"],
    "cursorclass": pymysql.cursors.DictCursor,
}

SEED_ROWS = [
    ("R100234", "Sacramento", 3, 450000, "Active"),
    ("R100235", "Fresno", 4, 395000, "Active"),
    ("R100236", "Sacramento", 2, 299000, "Pending"),
]


def get_conn():
    return pymysql.connect(**DB_CONFIG)


def init_db():
    """Create the table and seed it if empty. Safe to run on every start."""
    with get_conn() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                CREATE TABLE IF NOT EXISTS Properties (
                    L_ListingID   VARCHAR(32) PRIMARY KEY,
                    L_City        VARCHAR(64),
                    L_Keyword2    INT,
                    L_SystemPrice INT,
                    L_Status      VARCHAR(32)
                )
            """)
            cur.execute("SELECT COUNT(*) AS n FROM Properties")
            if cur.fetchone()["n"] == 0:
                cur.executemany(
                    "INSERT INTO Properties VALUES (%s, %s, %s, %s, %s)",
                    SEED_ROWS,
                )
        conn.commit()


@app.route("/health")
def health():
    return jsonify(status="ok", version="2.2")


@app.route("/properties")
def list_properties():
    city = request.args.get("city")
    with get_conn() as conn:
        with conn.cursor() as cur:
            if city:
                cur.execute(
                    "SELECT * FROM Properties WHERE L_City = %s LIMIT 50", (city,)
                )
            else:
                cur.execute("SELECT * FROM Properties LIMIT 50")
            return jsonify(cur.fetchall())


@app.route("/properties/<listing_id>")
def get_property(listing_id):
    with get_conn() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT * FROM Properties WHERE L_ListingID = %s", (listing_id,)
            )
            row = cur.fetchone()
    if not row:
        return jsonify(error="not found"), 404
    return jsonify(row)


init_db()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8080)