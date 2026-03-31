"""Optional metadata from Open Library (https://openlibrary.org/dev/docs/api/books)."""

from __future__ import annotations

import json
import urllib.error
import urllib.request


def fetch_open_library(isbn13: str, timeout: float = 3.0) -> dict | None:
    """
    Return a small dict for UI/API, or None if unavailable / no match / error.
    """
    url = (
        "https://openlibrary.org/api/books?"
        f"bibkeys=ISBN:{isbn13}&format=json&jscmd=data"
    )
    req = urllib.request.Request(
        url,
        headers={"User-Agent": "isbn-decoder-lab/1.0"},
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            data = json.load(resp)
    except (urllib.error.URLError, TimeoutError, json.JSONDecodeError, OSError):
        return None

    entry = data.get(f"ISBN:{isbn13}")
    if not entry or not isinstance(entry, dict):
        return None

    authors: list[str] = []
    for a in entry.get("authors") or []:
        if isinstance(a, dict) and a.get("name"):
            authors.append(a["name"])

    cover_url = None
    cover_obj = entry.get("cover")
    if isinstance(cover_obj, dict):
        cover_url = cover_obj.get("medium") or cover_obj.get("small")

    return {
        "title": entry.get("title"),
        "authors": authors,
        "publish_date": entry.get("publish_date"),
        "cover_url": cover_url,
        "url": entry.get("url"),
    }
