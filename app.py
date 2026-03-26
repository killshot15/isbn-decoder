from flask import Flask, render_template, request, jsonify
import psycopg2
import psycopg2.extras
import os
import re

app = Flask(__name__)

DB_CONFIG = {
    "dbname":   os.getenv("DB_NAME",     "isbn_decoder"),
    "user":     os.getenv("DB_USER",     "postgres"),
    "password": os.getenv("DB_PASSWORD", ""),
    "host":     os.getenv("DB_HOST",     "localhost"),
    "port":     os.getenv("DB_PORT",     "5432"),
}

def get_conn():
    return psycopg2.connect(**DB_CONFIG)

# ── ISBN-13 helpers ──────────────────────────────────────────────────────────

def strip_isbn(raw: str) -> str:
    return re.sub(r"[\s\-]", "", raw.strip())

def validate_isbn13(isbn: str) -> bool:
    if len(isbn) != 13 or not isbn.isdigit():
        return False
    total = sum(
        int(d) * (1 if i % 2 == 0 else 3)
        for i, d in enumerate(isbn[:12])
    )
    check = (10 - (total % 10)) % 10
    return check == int(isbn[12])

def parse_isbn13(isbn: str) -> dict:
    """
    Split ISBN-13 into its structural parts.
    Returns prefix, group_code, registrant, publication, check_digit.
    Group code matching tries 1-digit → 2-digit → 3-digit.
    """
    prefix     = isbn[:3]
    remainder  = isbn[3:12]   # 9 digits before check
    check_digit = isbn[12]

    conn = get_conn()
    try:
        with conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor) as cur:
            group_row = None
            group_len = 0

            # Try 1, 2, then 3 digit group codes
            for length in (1, 2, 3):
                candidate = remainder[:length]
                cur.execute(
                    """
                    SELECT * FROM registration_group
                    WHERE prefix = %s AND group_code = %s
                    """,
                    (prefix, candidate),
                )
                row = cur.fetchone()
                if row:
                    group_row = row
                    group_len = length

            if group_row is None:
                return {
                    "prefix": prefix,
                    "group_code": None,
                    "registrant": None,
                    "publication": None,
                    "check_digit": check_digit,
                    "country_region": None,
                    "language": None,
                }

            after_group = remainder[group_len:]
            # Registrant is roughly the first half of what remains; publication the rest
            split = max(1, len(after_group) // 2)
            registrant  = after_group[:split]
            publication = after_group[split:]

            return {
                "prefix":        prefix,
                "group_code":    group_row["group_code"],
                "registrant":    registrant,
                "publication":   publication,
                "check_digit":   check_digit,
                "country_region": group_row["country_region"],
                "language":      group_row["language"],
            }
    finally:
        conn.close()

def log_decode(isbn: str, parsed: dict, valid: bool):
    conn = get_conn()
    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO decode_history
                    (isbn_input, prefix, group_code, registrant, publication,
                     check_digit, country_region, language, is_valid)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
                """,
                (
                    isbn,
                    parsed.get("prefix"),
                    parsed.get("group_code"),
                    parsed.get("registrant"),
                    parsed.get("publication"),
                    parsed.get("check_digit"),
                    parsed.get("country_region"),
                    parsed.get("language"),
                    valid,
                ),
            )
        conn.commit()
    finally:
        conn.close()

def get_history(limit=15):
    conn = get_conn()
    try:
        with conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor) as cur:
            cur.execute(
                """
                SELECT isbn_input, prefix, group_code, country_region,
                       language, is_valid,
                       TO_CHAR(decoded_at, 'YYYY-MM-DD HH24:MI:SS') AS decoded_at
                FROM decode_history
                ORDER BY decoded_at DESC
                LIMIT %s
                """,
                (limit,),
            )
            return [dict(r) for r in cur.fetchall()]
    finally:
        conn.close()

# ── Routes ───────────────────────────────────────────────────────────────────

@app.route("/")
def index():
    history = get_history()
    return render_template("index.html", history=history)

@app.route("/decode", methods=["POST"])
def decode():
    data  = request.get_json(silent=True) or {}
    raw   = data.get("isbn", "").strip()
    isbn  = strip_isbn(raw)

    if not isbn:
        return jsonify({"error": "No ISBN provided."}), 400

    if len(isbn) != 13:
        return jsonify({"error": f"Expected 13 digits, got {len(isbn)}."}), 400

    if not isbn.isdigit():
        return jsonify({"error": "ISBN must contain digits only (hyphens/spaces are ok)."}), 400

    valid  = validate_isbn13(isbn)
    parsed = parse_isbn13(isbn)
    log_decode(raw, parsed, valid)

    return jsonify({
        "isbn":          isbn,
        "is_valid":      valid,
        "prefix":        parsed["prefix"],
        "group_code":    parsed["group_code"],
        "registrant":    parsed["registrant"],
        "publication":   parsed["publication"],
        "check_digit":   parsed["check_digit"],
        "country_region": parsed["country_region"],
        "language":      parsed["language"],
        "history":       get_history(),
    })

if __name__ == "__main__":
    app.run(debug=True, port=5000)
