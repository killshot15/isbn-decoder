from flask import Flask, render_template, request, jsonify
import psycopg2
import psycopg2.extras
import os

from isbn_utils import normalize_to_isbn13, strip_isbn, validate_isbn13
from open_library import fetch_open_library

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


def parse_isbn13(isbn: str) -> dict:
    """
    Split ISBN-13 into its structural parts.
    Returns prefix, group_code, registrant, publication, check_digit.
    Group code matching tries 1-digit → 2-digit → 3-digit.
    Registrant/publication use a demo 50/50 split (not agency ranges).
    """
    prefix = isbn[:3]
    remainder = isbn[3:12]
    check_digit = isbn[12]

    conn = get_conn()
    try:
        with conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor) as cur:
            group_row = None
            group_len = 0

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
            split = max(1, len(after_group) // 2)
            registrant = after_group[:split]
            publication = after_group[split:]

            return {
                "prefix": prefix,
                "group_code": group_row["group_code"],
                "registrant": registrant,
                "publication": publication,
                "check_digit": check_digit,
                "country_region": group_row["country_region"],
                "language": group_row["language"],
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


def _open_library_enabled() -> bool:
    return os.getenv("OPEN_LIBRARY", "1").lower() not in ("0", "false", "no")


def run_decode(raw: str):
    """
    Normalize input, parse, optional Open Library fetch.
    Returns (response_dict, error_message, http_status).
    error_message None => success; response_dict always complete on success.
    """
    isbn, err = normalize_to_isbn13(raw)
    if err:
        return None, err, 400

    valid = validate_isbn13(isbn)
    parsed = parse_isbn13(isbn)

    book = None
    if _open_library_enabled():
        book = fetch_open_library(isbn)

    raw_stripped = strip_isbn(raw)
    from_isbn10 = len(raw_stripped) == 10

    return {
        "isbn": isbn,
        "from_isbn10": from_isbn10,
        "is_valid": valid,
        "registrant_split_note": (
            "Demo split: registrant/publication are a rough 50/50 partition "
            "for display, not official ISBN agency ranges."
        ),
        "prefix": parsed["prefix"],
        "group_code": parsed["group_code"],
        "registrant": parsed["registrant"],
        "publication": parsed["publication"],
        "check_digit": parsed["check_digit"],
        "country_region": parsed["country_region"],
        "language": parsed["language"],
        "book": book,
    }, None, 200


@app.route("/")
def index():
    history = get_history()
    return render_template("index.html", history=history)


@app.route("/decode", methods=["POST"])
def decode():
    data = request.get_json(silent=True) or {}
    raw = data.get("isbn", "").strip()
    if not raw.strip():
        return jsonify({"error": "No ISBN provided."}), 400

    payload, err, status = run_decode(raw)
    if err:
        return jsonify({"error": err}), status

    log_decode(raw, payload, payload["is_valid"])
    payload["history"] = get_history()
    return jsonify(payload)


@app.route("/api/decode", methods=["GET"])
def api_decode_get():
    raw = (request.args.get("isbn") or "").strip()
    if not raw:
        return jsonify({"error": "Missing isbn query parameter."}), 400

    payload, err, status = run_decode(raw)
    if err:
        return jsonify({"error": err}), status

    log_decode(raw, payload, payload["is_valid"])
    payload["history"] = get_history()
    return jsonify(payload)


if __name__ == "__main__":
    host = os.getenv("APP_HOST", "127.0.0.1")
    port = int(os.getenv("PORT", "5000"))
    debug = os.getenv("FLASK_DEBUG", "0") == "1"
    app.run(debug=debug, host=host, port=port)
