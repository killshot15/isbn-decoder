def test_decode_post_json(client):
    r = client.post("/decode", json={"isbn": "9780306406157"})
    assert r.status_code == 200
    data = r.get_json()
    assert data["isbn"] == "9780306406157"
    assert data["is_valid"] is True
    assert data["from_isbn10"] is False
    assert "registrant_split_note" in data


def test_decode_post_isbn10(client):
    r = client.post("/decode", json={"isbn": "0306406152"})
    assert r.status_code == 200
    data = r.get_json()
    assert data["isbn"] == "9780306406157"
    assert data["from_isbn10"] is True


def test_api_decode_get(client):
    r = client.get("/api/decode", query_string={"isbn": "9783161484100"})
    assert r.status_code == 200
    data = r.get_json()
    assert data["isbn"] == "9783161484100"
    assert data["is_valid"] is True


def test_api_decode_missing_param(client):
    r = client.get("/api/decode")
    assert r.status_code == 400
