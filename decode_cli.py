#!/usr/bin/env python3
"""
Small CLI for the ISBN decoder HTTP API.

  python decode_cli.py
  python decode_cli.py 9780306406157
  python decode_cli.py --url http://127.0.0.1:5000 --json 9780306406157

Requires the Flask app to be running (local or Docker). Uses only the stdlib.
"""

from __future__ import annotations

import argparse
import json
import sys
import urllib.error
import urllib.parse
import urllib.request


def fetch_decode(base_url: str, isbn: str, timeout: float = 30.0) -> dict:
    base = base_url.rstrip("/")
    query = urllib.parse.urlencode({"isbn": isbn.strip()})
    url = f"{base}/api/decode?{query}"
    req = urllib.request.Request(url, headers={"User-Agent": "isbn-decoder-cli/1.0"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.load(resp)


def _yn(val: bool | None) -> str:
    if val is True:
        return "yes"
    if val is False:
        return "no"
    return "—"


def _text(val: str | None) -> str:
    return val if val else "—"


def format_report(data: dict) -> str:
    lines: list[str] = []
    w = 18  # label column width

    def line(label: str, value: str) -> None:
        lines.append(f"{label:<{w}} {value}")

    lines.append("ISBN Decoder (from API)")
    lines.append("-" * 56)
    line("ISBN", _text(data.get("isbn")))
    if data.get("from_isbn10"):
        line("", "(normalized from ISBN-10)")
    line("Checksum OK", _yn(data.get("is_valid")))
    line("Prefix", _text(data.get("prefix")))
    line("Group code", _text(data.get("group_code")))
    line("Country / region", _text(data.get("country_region")))
    line("Language", _text(data.get("language")))
    line("Registrant *", _text(data.get("registrant")))
    line("Publication *", _text(data.get("publication")))
    line("Check digit", _text(data.get("check_digit")))

    note = data.get("registrant_split_note")
    if note:
        lines.append("")
        lines.append("* " + note)

    book = data.get("book")
    if isinstance(book, dict) and book.get("title"):
        lines.append("")
        lines.append("Open Library")
        lines.append("-" * 56)
        line("Title", book["title"])
        authors = book.get("authors") or []
        line("Authors", "; ".join(authors) if authors else "—")
        line("Published", _text(book.get("publish_date")))
        if book.get("cover_url"):
            line("Cover", book["cover_url"])
        if book.get("url"):
            line("Web", book["url"])

    hist = data.get("history")
    if isinstance(hist, list) and hist:
        lines.append("")
        lines.append("Recent decodes (server log)")
        lines.append("-" * 56)
        for row in hist[:8]:
            ts = row.get("decoded_at") or "?"
            inp = row.get("isbn_input") or "?"
            ok = "ok" if row.get("is_valid") else "bad"
            region = row.get("country_region") or "—"
            lines.append(f"  [{ok}] {inp}  |  {region}  |  {ts}")

    lines.append("")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description="Decode an ISBN via the local decoder API.")
    p.add_argument(
        "isbn",
        nargs="?",
        help="ISBN-13 or ISBN-10 (if omitted, you will be prompted)",
    )
    p.add_argument(
        "--url",
        default="http://127.0.0.1:5000",
        help="API base URL (default: %(default)s)",
    )
    p.add_argument(
        "--json",
        action="store_true",
        help="Print pretty JSON instead of the formatted report",
    )
    args = p.parse_args(argv)

    isbn = (args.isbn or "").strip()
    if not isbn:
        isbn = input("ISBN (10 or 13 digits, hyphens ok): ").strip()
    if not isbn:
        print("No ISBN entered.", file=sys.stderr)
        return 1

    try:
        data = fetch_decode(args.url, isbn)
    except urllib.error.HTTPError as e:
        try:
            payload = json.loads(e.read().decode())
            msg = payload.get("error", e.reason)
        except (json.JSONDecodeError, OSError):
            msg = e.reason
        print(f"API error ({e.code}): {msg}", file=sys.stderr)
        return 1
    except urllib.error.URLError as e:
        print(
            f"Could not reach {args.url!r} — is the app running?\n{e.reason}",
            file=sys.stderr,
        )
        return 1

    if args.json:
        print(json.dumps(data, indent=2, ensure_ascii=False))
    else:
        print(format_report(data))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
