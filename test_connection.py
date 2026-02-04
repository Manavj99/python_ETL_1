"""Quick script to verify the database connection."""
from sqlalchemy import text
from db import engine

if __name__ == "__main__":
    with engine.connect() as conn:
        result = conn.execute(text("SELECT 1"))
        print("Connection successful:", result.scalar())
