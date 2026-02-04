# Python ETL Assignment

ETL (Extract, Transform, Load) project for ZIP code analysis using PostgreSQL and SQLAlchemy. Connects to a database, extracts schema metadata, and runs 10 analysis tasks on home prices, rent, demographics, employment, mobility, and geography—all using **pure SQLAlchemy ORM**.

## Features

- **Connection check** – Verifies database connectivity
- **Schema extraction** – Discovers schemas, tables, and columns
- **10 ZIP code analysis tasks:**
  1. Fetch home prices by ZIP code
  2. Average home price per ZIP
  3. Home prices as `HomePrice` objects
  4. Compare rent vs home prices
  5. San Francisco home prices above a threshold
  6. ZIP code demographics aggregation
  7. Employment vs home prices
  8. Mobility and geography analysis
  9. Forecast vs actual price difference (by %)
  10. Repository: all ZIPs, full profile, summary statistics

Equivalent raw SQL for each task is documented in `sql_queries.md`.

## Prerequisites

- Python 3.10+
- PostgreSQL database with the expected schema/tables
- Environment variables for DB credentials (see Setup)

## Setup

1. **Clone the repository**
   ```bash
   git clone https://github.com/Manavj99/python_ETL_1.git
   cd python_ETL_1
   ```

2. **Create a virtual environment**
   ```bash
   python -m venv .venv
   .venv\Scripts\activate   # Windows
   # source .venv/bin/activate   # macOS/Linux
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment**
   Create a `.env` file in the project root with your PostgreSQL credentials:
   ```
   HOST=localhost
   PORT=5432
   USERNAME=your_username
   PASSWORD=your_password
   DATABASE=your_database
   ```

## Usage

Run the main entry point (connection check, schema extraction, and all 10 tasks):

```bash
python main.py
```

Optional utilities:

- `python test_connection.py` – Test database connection only
- `python schema_extractor.py` – Run schema extraction only (if runnable as script)

## Project Structure

| File | Description |
|------|-------------|
| `main.py` | Single entry point: runs connection check, schema extraction, and all 10 ZIP code tasks |
| `db.py` | Database connection (SQLAlchemy + psycopg2), loads credentials from `.env` |
| `models.py` | ORM model registration and `get_model()` for dynamic table access |
| `schema_extractor.py` | Extracts schemas, tables, and column metadata from the database |
| `zipcode_analysis.py` | `ZipCodeRepository` and `HomePrice` – all 10 analysis tasks (pure ORM) |
| `sql_queries.md` | Raw SQL equivalents for each analysis task |
| `requirements.txt` | Dependencies: SQLAlchemy, psycopg2-binary, python-dotenv |

## Dependencies

- `sqlalchemy>=2.0.0`
- `psycopg2-binary>=2.9.0`
- `python-dotenv>=1.0.0`

## License

MIT (or as per your assignment/course terms).
