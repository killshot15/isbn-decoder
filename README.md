# ISBN-13 Decoder — DBMS Lab Project

A Flask web app that decodes ISBN-13 numbers using a PostgreSQL database
to resolve registration groups (country/language regions). Optional metadata
(title, authors, cover) is fetched from [Open Library](https://openlibrary.org/)
when enabled.

## Stack

- **Backend**: Python + Flask
- **Database**: PostgreSQL (3 tables, foreign keys, joins)
- **Frontend**: Vanilla HTML/CSS/JS (no framework)

## Scope and limitations

- **Registration group** (prefix + group code → country / language) comes from your
  `registration_group` table and matches the longest group code (1 → 2 → 3 digits).
- **Registrant vs publication** segments are a **demo split** only: the app divides
  the remainder after the group into two parts with a rough 50/50 length heuristic.
  Real publishers use **variable-length registrant ranges** assigned by each ISBN
  agency. Treat these two fields as illustrative, not authoritative. See below for
  how a future version could use official range data.

## Database schema

| Table | Purpose |
| --- | --- |
| `isbn_prefix` | Stores `978` / `979` EAN prefixes |
| `registration_group` | Maps group codes → country/region/language |
| `decode_history` | Logs every decode with timestamp |

An index on `decode_history(decoded_at DESC)` speeds up the history listing.

## Setup (local)

### 1. Virtual environment and Python deps

```bash
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Create the database

```bash
psql -U postgres -c "CREATE DATABASE isbn_decoder;"
psql -U postgres -d isbn_decoder -f schema.sql
```

If you already created the database before the index was added, run:

```bash
psql -U postgres -d isbn_decoder -c \
  'CREATE INDEX IF NOT EXISTS idx_decode_history_decoded_at ON decode_history (decoded_at DESC);'
```

### 3. Configure DB connection (optional)

```bash
export DB_NAME=isbn_decoder
export DB_USER=postgres
export DB_PASSWORD=
export DB_HOST=localhost
export DB_PORT=5432
```

### 4. Run

```bash
python app.py
```

Open http://127.0.0.1:5000

For Docker, set `APP_HOST=0.0.0.0` (see Compose). Enable debug with `FLASK_DEBUG=1`.

### Environment: Open Library

- **`OPEN_LIBRARY`** (default `1`): set to `0`, `false`, or `no` to skip HTTP calls
  (offline, tests, or CI).

### HTTP API

- **`POST /decode`** — JSON body `{ "isbn": "…" }` (ISBN-13 or ISBN-10).
- **`GET /api/decode?isbn=…`** — same logic for scripts and `curl`.

Responses include `isbn`, `from_isbn10`, `is_valid`, parsed fields, optional `book`
(Open Library), `registrant_split_note`, and (for `POST`) refreshed `history`.

Example:

```bash
curl -sS 'http://127.0.0.1:5000/api/decode?isbn=9780306406157' | python -m json.tool
```

### CLI helper (readable output)

With the app running, you can use a small **stdlib-only** client that calls the same
API and prints a **labeled report** (or pretty JSON with `--json`):

```bash
python decode_cli.py
python decode_cli.py 9780306406157
python decode_cli.py --url http://127.0.0.1:5000 --json 0306406152
```

If you omit the ISBN, the script asks you to type it. Use `--url` when the API is
not on the default host/port.

## Docker Compose

From the project root:

```bash
docker compose up --build
```

Then open http://localhost:5000 The `db` service runs `schema.sql` on first init.
`web` waits for Postgres health before starting.

**Host Postgres port:** the database is published on **`localhost:5433`** → container
`5432`, so Compose does not fight a system PostgreSQL already bound to `5432`.
From your shell you can use e.g. `psql -h localhost -p 5433 -U postgres -d isbn_decoder`.
To use host port `5432` instead, stop the other service using it or change the first
number in `docker-compose.yml` under `db.ports`.

## Tests

```bash
pytest
```

`tests/conftest.py` sets `OPEN_LIBRARY=0` so tests do not hit the network.

Route tests stub database access; `isbn_utils` tests need no Postgres.

## Official registrant ranges (future work)

ISBN agencies publish machine-readable **range** data (historically “ISBN Range
Message” XML) that defines, for each registration group, which digit sequences
belong to which registrant and how long the registrant and publication elements are.
A production-grade decoder loads that dataset (or a derived JSON/CSV), not a 50/50
split.

**Schema direction (research sketch):** add tables keyed by `(prefix, group_code)`
that store non-overlapping numeric ranges over the “remainder” after the group, for
example:

| Column | Role |
| --- | --- |
| `range_start`, `range_end` | Inclusive bounds on the prefix of the remaining digit string, as bigint or zero-padded text |
| `registrant_len`, `publication_len` | Lengths implied by the range row |

Ingest pipelines typically parse the official file into such rows and refresh on a
schedule. This lab intentionally keeps the database small and the split heuristic
explicit in the UI and API.

## Try these ISBNs

| ISBN | Expected |
| --- | --- |
| `978-3-16-148410-0` | Germany, German |
| `9780306406157` | English-speaking |
| `9784088820859` | Japan, Japanese |
| `9785170576739` | Russia, Russian |
| `9782070360024` | France, French |

ISBN-10 example: `0306406152` normalizes to `9780306406157`.
