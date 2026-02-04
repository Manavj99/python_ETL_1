"""
Database access using SQLAlchemy with psycopg2 driver.
Loads credentials from .env. Single entry point: get_connection().
"""
import os
from urllib.parse import quote_plus

from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.engine import Connection, Engine

load_dotenv(override=True)  # override=True so .env wins over system USERNAME (e.g. Windows "Manav")


class Database:
    def __init__(self):
        def _get(key: str, default: str | None = None) -> str | None:
            v = os.getenv(key, default)
            return v.strip() if isinstance(v, str) else v

        self.HOST = _get("HOST")
        self.PORT = _get("PORT")
        self.USERNAME = _get("USERNAME")
        self.PASSWORD = _get("PASSWORD")
        self.DATABASE = _get("DATABASE")
        self._engine: Engine | None = None

    def _get_engine(self) -> Engine:
        if self._engine is None:
            user = quote_plus(self.USERNAME or "")
            password = quote_plus(self.PASSWORD or "")
            url = f"postgresql+psycopg2://{user}:{password}@{self.HOST}:{self.PORT}/{self.DATABASE}"
            self._engine = create_engine(
                url,
                pool_pre_ping=True,
                pool_size=5,
                max_overflow=10,
            )
        return self._engine

    def get_connection(self) -> Connection:
        """Single entry point for DB access. Use this connection for all work, then close it."""
        return self._get_engine().connect()
