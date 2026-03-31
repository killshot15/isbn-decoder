"""Pure ISBN parsing helpers (no database)."""

import re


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


def validate_isbn10(isbn: str) -> bool:
    if len(isbn) != 10:
        return False
    body, check = isbn[:9], isbn[9].upper()
    if not body.isdigit() or check not in "0123456789X":
        return False
    total = sum((10 - i) * int(body[i]) for i in range(9))
    if check == "X":
        total += 10
    else:
        total += int(check)
    return total % 11 == 0


def isbn10_to_isbn13(isbn10: str) -> str:
    """Convert a valid ISBN-10 (with X allowed) to ISBN-13 under 978 prefix."""
    s = isbn10.strip().upper().replace("-", "").replace(" ", "")
    if len(s) != 10 or not validate_isbn10(s):
        raise ValueError("invalid ISBN-10")
    body = s[:9]
    core = "978" + body
    total = sum(
        int(d) * (1 if i % 2 == 0 else 3)
        for i, d in enumerate(core)
    )
    check = (10 - (total % 10)) % 10
    return core + str(check)


def normalize_to_isbn13(raw: str) -> tuple[str | None, str | None]:
    """
    Return (isbn13, error_message). error_message is None on success.
    Accepts ISBN-13 or ISBN-10 (hyphens/spaces stripped).
    """
    s = strip_isbn(raw)
    if not s:
        return None, "No ISBN provided."
    if len(s) == 10:
        s = s.upper()
        if not validate_isbn10(s):
            return None, "Invalid ISBN-10 (check digit or format)."
        try:
            return isbn10_to_isbn13(s), None
        except ValueError as e:
            return None, str(e)
    if len(s) == 13:
        if not s.isdigit():
            return None, "ISBN must contain digits only (hyphens/spaces are ok)."
        return s, None
    return None, f"Expected 10 or 13 digits, got {len(s)}."
