import pytest

from isbn_utils import (
    isbn10_to_isbn13,
    normalize_to_isbn13,
    strip_isbn,
    validate_isbn10,
    validate_isbn13,
)


def test_strip_isbn():
    assert strip_isbn(" 978-3-16-148410-0 \n") == "9783161484100"


def test_validate_isbn13_known_good():
    assert validate_isbn13("9783161484100") is True


def test_validate_isbn13_bad_check():
    assert validate_isbn13("9783161484101") is False


def test_validate_isbn10_and_convert_to_13():
    # ISBN-10 from README-style English-language example
    assert validate_isbn10("0306406152") is True
    assert isbn10_to_isbn13("0306406152") == "9780306406157"
    assert validate_isbn13("9780306406157") is True


def test_normalize_isbn10_hyphenated():
    out, err = normalize_to_isbn13("0-306-40615-2")
    assert err is None
    assert out == "9780306406157"


def test_normalize_to_isbn13_errors():
    assert normalize_to_isbn13("")[1] == "No ISBN provided."
    assert normalize_to_isbn13("123")[1].startswith("Expected")
    bad10, err = normalize_to_isbn13("0306406153")
    assert bad10 is None and "invalid" in err.lower()


@pytest.mark.parametrize(
    "raw,expected13",
    [
        ("978-3-16-148410-0", "9783161484100"),
        ("9784088820859", "9784088820859"),
    ],
)
def test_normalize_preserves_isbn13(raw, expected13):
    out, err = normalize_to_isbn13(raw)
    assert err is None
    assert out == expected13
