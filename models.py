"""
ORM models for ZIP code analysis. Tables are reflected from the database;
mapped classes are created after init_orm_models(engine, schema) is called.
All table/column names come from the actual database schema.
"""
from __future__ import annotations

from typing import Any

from sqlalchemy.orm import declarative_base

# Single Base so Session recognizes all mapped classes
Base = declarative_base()

# Table names used for reflection and repository
TABLE_NAMES = [
    "home_prices_tbl",
    "home_rents_tbl",
    "sf_home_prices_tbl",
    "zip_code_race_tbl",
    "zip_code_incpov_tbl",
    "zip_code_employment_tbl",
    "zip_code_mobility_tbl",
    "zip_code_geography_tbl",
    "home_prices_forecast_tbl",
]


def _table_to_class_name(table_name: str) -> str:
    """Convert table name to PascalCase class name (e.g. home_prices_tbl -> HomePricesTbl)."""
    return "".join(word.capitalize() for word in table_name.split("_"))


_models_cache: dict[tuple[int, str], dict[str, type]] = {}


def init_orm_models(engine: Any, schema: str = "public") -> dict[str, type]:
    """
    Reflect tables from the database and create ORM mapped classes.
    Returns a dict: table_name -> mapped class. Results are cached per (engine, schema).
    """
    cache_key = (id(engine), schema)
    if cache_key in _models_cache:
        return _models_cache[cache_key]

    Base.metadata.reflect(engine, schema=schema, only=TABLE_NAMES)
    classes: dict[str, type] = {}

    for table_name in TABLE_NAMES:
        key = f"{schema}.{table_name}"
        if key not in Base.metadata.tables:
            key = table_name
        if key not in Base.metadata.tables:
            continue
        table = Base.metadata.tables[key]
        class_name = _table_to_class_name(table_name)
        cls = type(class_name, (Base,), {"__table__": table, "__tablename__": table_name})
        classes[table_name] = cls

    _models_cache[cache_key] = classes
    return classes


def get_model(engine: Any, table_name: str, schema: str = "public") -> type:
    """
    Return the ORM mapped class for the given table. Uses cached init_orm_models(engine, schema).
    Example: HomePrice = get_model(engine, "home_prices_tbl")
    """
    models = init_orm_models(engine, schema)
    if table_name not in models:
        raise KeyError(f"Table {table_name!r} not found. Available: {list(models.keys())}")
    return models[table_name]
