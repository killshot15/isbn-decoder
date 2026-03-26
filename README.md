# ISBN-13 Decoder — DBMS Lab Project

A Flask web app that decodes ISBN-13 numbers using a PostgreSQL database
to resolve registration groups (country/language regions).

## Stack
- **Backend**: Python + Flask
- **Database**: PostgreSQL (3 tables, foreign keys, joins)
- **Frontend**: Vanilla HTML/CSS/JS (no framework)

## Database Schema

| Table | Purpose |
|---|---|
| `isbn_prefix` | Stores `978` / `979` EAN prefixes |
| `registration_group` | Maps group codes → country/region/language |
| `decode_history` | Logs every decode with timestamp |

## Setup

### 1. Install Python deps
```bash
pip install -r requirements.txt
```

### 2. Create the database
```bash
psql -U postgres -c "CREATE DATABASE isbn_decoder;"
psql -U postgres -d isbn_decoder -f schema.sql
```

### 3. Configure DB connection (optional)
The app reads these env vars (defaults shown):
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
Open http://localhost:5000

## Try these ISBNs
| ISBN | Expected |
|---|---|
| `978-3-16-148410-0` | Germany, German |
| `9780306406157` | English-speaking |
| `9784088820859` | Japan, Japanese |
| `9785170576739` | Russia, Russian |
| `9782070360024` | France, French |
