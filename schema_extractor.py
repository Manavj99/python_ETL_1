"""
Extract schemas and tables from the database into a reusable structure.
Uses the given connection for reflection (single connection for everything).
"""
from dataclasses import dataclass, field
from typing import TYPE_CHECKING

from sqlalchemy import inspect

if TYPE_CHECKING:
    from sqlalchemy.engine import Connection


@dataclass
class ColumnInfo:
    """Reusable description of a column."""

    name: str
    type: str
    nullable: bool
    default: str | None = None
    comment: str | None = None


@dataclass
class TableInfo:
    """Reusable description of a table (name + columns)."""

    name: str
    schema: str
    columns: list[ColumnInfo] = field(default_factory=list)
    primary_key: list[str] = field(default_factory=list)


@dataclass
class SchemaInfo:
    """Reusable description of a schema (name + tables)."""

    name: str
    tables: list[TableInfo] = field(default_factory=list)


class SchemaExtractor:
    """
    Extracts all schemas and tables from the database into a reusable format.
    Uses the given connection (same connection for all DB work).
    """

    def __init__(self, connection: "Connection") -> None:
        self._connection = connection
        self._inspector = inspect(connection)

    def get_schema_names(self) -> list[str]:
        """Return all schema names (e.g. ['public', 'pg_catalog'])."""
        return self._inspector.get_schema_names()

    def get_table_names(self, schema: str = "public") -> list[str]:
        """Return table names in the given schema."""
        return self._inspector.get_table_names(schema=schema)

    def get_columns(self, table_name: str, schema: str = "public") -> list[ColumnInfo]:
        """Return column metadata for a table as reusable ColumnInfo objects."""
        raw = self._inspector.get_columns(table_name, schema=schema)
        out: list[ColumnInfo] = []
        for c in raw:
            default_val = c.get("default")
            out.append(
                ColumnInfo(
                    name=c["name"],
                    type=str(c["type"]),
                    nullable=c.get("nullable", True),
                    default=str(default_val) if default_val is not None else None,
                    comment=c.get("comment"),
                )
            )
        return out

    def get_primary_key(self, table_name: str, schema: str = "public") -> list[str]:
        """Return primary key column names for a table."""
        result = self._inspector.get_pk_constraint(table_name, schema=schema)
        return (result or {}).get("constrained_columns", [])

    def extract_table(self, table_name: str, schema: str = "public") -> TableInfo:
        """Build a single TableInfo (name, schema, columns, primary key)."""
        columns = self.get_columns(table_name, schema=schema)
        pk = self.get_primary_key(table_name, schema=schema)
        return TableInfo(name=table_name, schema=schema, columns=columns, primary_key=pk)

    def extract_schema(self, schema: str) -> SchemaInfo:
        """Extract one schema and all its tables (with columns) into SchemaInfo."""
        table_names = self.get_table_names(schema=schema)
        tables = [self.extract_table(name, schema=schema) for name in table_names]
        return SchemaInfo(name=schema, tables=tables)

    def extract_all(
        self,
        schemas: list[str] | None = None,
        *,
        include_system: bool = False,
    ) -> list[SchemaInfo]:
        """
        Extract all requested schemas and their tables into a reusable list of SchemaInfo.

        - schemas: If None, uses all user schemas (excludes pg_*, information_schema).
        - include_system: If True, also include system schemas (pg_catalog, etc.).
        """
        all_schemas = self.get_schema_names()
        if not include_system:
            all_schemas = [
                s
                for s in all_schemas
                if not s.startswith("pg_") and s != "information_schema"
            ]
        to_extract = schemas if schemas is not None else all_schemas
        return [self.extract_schema(s) for s in to_extract if s in all_schemas]
