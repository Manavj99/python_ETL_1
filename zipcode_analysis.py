"""
ZIP code analysis: home prices, rent, demographics, employment, mobility, geography.

All database access is Pure ORM in the same format as the example:
  get_model(engine, "table_name"), with Session(engine) as session, session.query(...).filter(...).group_by(...).
Equivalent raw SQL for each task is in sql_queries.md.
"""
from __future__ import annotations

from typing import Any

from sqlalchemy import func
from sqlalchemy.orm import Session

from models import get_model


def _find_column(columns: Any, *substrings: str) -> Any:
    """Return first column whose name contains any of the substrings (case-insensitive). Tries substrings in order so more specific names win (e.g. 'home_price' before 'price')."""
    col_list = list(columns)
    for sub in substrings:
        sub_lower = sub.lower()
        for col in col_list:
            name = getattr(col, "name", str(col)).lower()
            if sub_lower in name:
                return col
    return None


def _get_zip_column(model: type) -> Any:
    """Return the ZIP-code column from a model's table."""
    cols = model.__table__.c
    col = _find_column(cols, "zip")
    return col if col is not None else list(cols)[0]


def _get_price_column(model: type) -> Any:
    """Return the home-price column from a model's table."""
    cols = model.__table__.c
    col = _find_column(cols, "home_price", "price", "value")
    return col if col is not None else (list(cols)[1] if len(cols) > 1 else list(cols)[0])


def _get_rent_column(model: type) -> Any:
    """Return the rent column from a model's table."""
    cols = model.__table__.c
    col = _find_column(cols, "rent")
    return col if col is not None else (list(cols)[1] if len(cols) > 1 else list(cols)[0])


def _get_employment_rate_column(model: type) -> Any:
    """Return the employment-rate column from a model's table."""
    cols = model.__table__.c
    col = _find_column(cols, "employment", "rate")
    return col if col is not None else (list(cols)[1] if len(cols) > 1 else list(cols)[0])


def _get_forecast_column(model: type) -> Any:
    """Return the forecast price column from a model's table."""
    cols = model.__table__.c
    col = _find_column(cols, "yearly_forecast", "quarterly_forecast", "monthly_forecast", "forecast", "value")
    return col if col is not None else (list(cols)[1] if len(cols) > 1 else list(cols)[0])


def _row_to_dict(row: Any) -> dict[str, Any]:
    """Convert ORM mapped instance or Row to dict."""
    if isinstance(row, dict):
        return row
    if hasattr(row, "_mapping"):
        return dict(row._mapping)
    if hasattr(row, "__table__"):
        return {c.key: getattr(row, c.key) for c in row.__table__.c}
    return {}


class HomePrice:
    """Represents a row from home_prices_tbl. Attributes match column names from the table."""

    def __init__(self, **kwargs: Any) -> None:
        for k, v in kwargs.items():
            setattr(self, k, v)

    def as_dict(self) -> dict[str, Any]:
        return {k: v for k, v in self.__dict__.items() if not k.startswith("_")}


def results_to_home_prices(results: list[Any]) -> list[HomePrice]:
    """Convert query results (list of dicts or ORM row mappings) into a list of HomePrice objects."""
    out: list[HomePrice] = []
    for row in results:
        if isinstance(row, dict):
            out.append(HomePrice(**row))
        elif hasattr(row, "_mapping"):
            out.append(HomePrice(**dict(row._mapping)))
        else:
            out.append(HomePrice(**dict(row._mapping)))
    return out


class MobilityGeographyResult:
    """Combined result from zip_code_mobility_tbl and zip_code_geography_tbl for a ZIP code."""

    def __init__(self, mobility: dict[str, Any], geography: dict[str, Any]) -> None:
        self.mobility = mobility
        self.geography = geography


class ZipCodeRepository:
    """
    Repository for ZIP code analysis. All SQL is Pure ORM in example format:
    get_model(engine, table), with Session(engine) as session, session.query(...).
    """

    def __init__(self, engine: Any, schema: str = "public") -> None:
        self._engine = engine
        self._schema = schema

    # --- Task 1: Fetch Home Prices by ZIP Code (see sql_queries.md Task 1) ---
    def fetch_home_prices_by_zip(self, zip_code: str | int) -> list[dict[str, Any]]:
        """Retrieves all rows from home_prices_tbl for a given ZIP code as list of dicts."""
        HomePriceTbl = get_model(self._engine, "home_prices_tbl", self._schema)
        zip_col = _get_zip_column(HomePriceTbl)

        with Session(self._engine) as session:
            rows = (
                session.query(HomePriceTbl)
                .filter(zip_col == str(zip_code))
                .all()
            )
        return [_row_to_dict(r) for r in rows]

    # --- Task 2: Average Home Price per ZIP (see sql_queries.md Task 2) ---
    def average_home_price_per_zip(self) -> list[dict[str, Any]]:
        """Calculates and returns the average home price per ZIP code from home_prices_tbl."""
        HomePriceTbl = get_model(self._engine, "home_prices_tbl", self._schema)
        zip_col = _get_zip_column(HomePriceTbl)
        price_col = _get_price_column(HomePriceTbl)

        with Session(self._engine) as session:
            rows = (
                session.query(
                    zip_col.label("zip_code"),
                    func.avg(price_col).label("avg_home_price"),
                )
                .group_by(zip_col)
                .all()
            )
        return [{"zip_code": r.zip_code, "avg_home_price": r.avg_home_price} for r in rows]

    # --- Task 3: Home prices as list of HomePrice objects (see sql_queries.md Task 3) ---
    def get_home_prices_as_objects(self, zip_code: str | int) -> list[HomePrice]:
        """Retrieves home_prices_tbl rows for a ZIP and returns list of HomePrice objects."""
        rows = self.fetch_home_prices_by_zip(zip_code)
        return results_to_home_prices(rows)

    # --- Task 4: Compare Rent vs Home Prices (see sql_queries.md Task 4) ---
    def compare_rent_vs_home_prices(self) -> list[dict[str, Any]]:
        """Joins home_prices_tbl and home_rents_tbl by ZIP; returns zip_code, avg home price, avg rent."""
        HomePriceTbl = get_model(self._engine, "home_prices_tbl", self._schema)
        HomeRentTbl = get_model(self._engine, "home_rents_tbl", self._schema)
        hp_zip = _get_zip_column(HomePriceTbl)
        hr_zip = _get_zip_column(HomeRentTbl)
        hp_price = _get_price_column(HomePriceTbl)
        hr_rent = _get_rent_column(HomeRentTbl)

        with Session(self._engine) as session:
            rows = (
                session.query(
                    hp_zip.label("zip_code"),
                    func.avg(hp_price).label("average_home_price"),
                    func.avg(hr_rent).label("average_rent"),
                )
                .select_from(HomePriceTbl)
                .join(HomeRentTbl, hp_zip == hr_zip)
                .group_by(hp_zip)
                .all()
            )
        return [
            {"zip_code": r.zip_code, "average_home_price": r.average_home_price, "average_rent": r.average_rent}
            for r in rows
        ]

    # --- Task 5: San Francisco Home Price Filter (see sql_queries.md Task 5) ---
    def sf_home_prices_above_threshold(self, threshold: float) -> list[dict[str, Any]]:
        """Retrieves all records from sf_home_prices_tbl where home price is above the given threshold."""
        SFHomePriceTbl = get_model(self._engine, "sf_home_prices_tbl", self._schema)
        price_col = _get_price_column(SFHomePriceTbl)

        with Session(self._engine) as session:
            rows = (
                session.query(SFHomePriceTbl)
                .filter(price_col > threshold)
                .all()
            )
        return [_row_to_dict(r) for r in rows]

    # --- Task 6: ZIP Code Demographics Aggregation (see sql_queries.md Task 6) ---
    def zip_demographics(self, zip_code: str | int) -> dict[str, Any]:
        """Joins zip_code_race_tbl and zip_code_incpov_tbl for a ZIP; returns demographic and income data."""
        RaceTbl = get_model(self._engine, "zip_code_race_tbl", self._schema)
        IncpovTbl = get_model(self._engine, "zip_code_incpov_tbl", self._schema)
        race_zip = _get_zip_column(RaceTbl)
        incpov_zip = _get_zip_column(IncpovTbl)
        race_cols = list(RaceTbl.__table__.c)
        incpov_cols = [c for c in IncpovTbl.__table__.c if c.name != race_zip.name]

        with Session(self._engine) as session:
            row = (
                session.query(*race_cols, *incpov_cols)
                .select_from(RaceTbl)
                .join(IncpovTbl, race_zip == incpov_zip)
                .filter(race_zip == str(zip_code))
                .first()
            )
        if row is None:
            return {}
        return dict(row._mapping) if hasattr(row, "_mapping") else _row_to_dict(row)

    # --- Task 7: Employment vs Home Prices (see sql_queries.md Task 7) ---
    def employment_vs_home_prices(self) -> list[dict[str, Any]]:
        """Joins zip_code_employment_tbl with home_prices_tbl; returns employment rate and avg home price per ZIP."""
        EmpTbl = get_model(self._engine, "zip_code_employment_tbl", self._schema)
        HomePriceTbl = get_model(self._engine, "home_prices_tbl", self._schema)
        emp_zip = _get_zip_column(EmpTbl)
        hp_zip = _get_zip_column(HomePriceTbl)
        emp_rate = _get_employment_rate_column(EmpTbl)
        hp_price = _get_price_column(HomePriceTbl)

        with Session(self._engine) as session:
            rows = (
                session.query(
                    emp_zip.label("zip_code"),
                    emp_rate.label("employment_rate"),
                    func.avg(hp_price).label("avg_home_price"),
                )
                .select_from(EmpTbl)
                .join(HomePriceTbl, emp_zip == hp_zip)
                .group_by(emp_zip, emp_rate)
                .all()
            )
        return [
            {"zip_code": r.zip_code, "employment_rate": r.employment_rate, "avg_home_price": r.avg_home_price}
            for r in rows
        ]

    # --- Task 8: Mobility and Geography Analysis (see sql_queries.md Task 8) ---
    def mobility_and_geography(self, zip_code: str | int) -> MobilityGeographyResult:
        """Retrieves data from zip_code_mobility_tbl and zip_code_geography_tbl for a ZIP; returns combined object."""
        MobTbl = get_model(self._engine, "zip_code_mobility_tbl", self._schema)
        GeoTbl = get_model(self._engine, "zip_code_geography_tbl", self._schema)
        mob_zip = _get_zip_column(MobTbl)
        geo_zip = _get_zip_column(GeoTbl)

        with Session(self._engine) as session:
            mob_row = (
                session.query(MobTbl)
                .filter(mob_zip == str(zip_code))
                .first()
            )
            geo_row = (
                session.query(GeoTbl)
                .filter(geo_zip == str(zip_code))
                .first()
            )
        mobility = _row_to_dict(mob_row) if mob_row else {}
        geography = _row_to_dict(geo_row) if geo_row else {}
        return MobilityGeographyResult(mobility=mobility, geography=geography)

    # --- Task 9: Forecast vs Actual Prices (see sql_queries.md Task 9) ---
    def forecast_vs_actual_diff_pct(self, percentage: float) -> list[dict[str, Any]]:
        """Compares actual (home_prices_tbl) with forecast (home_prices_forecast_tbl); returns ZIPs where diff > percentage."""
        HomePriceTbl = get_model(self._engine, "home_prices_tbl", self._schema)
        HomePriceForecastTbl = get_model(self._engine, "home_prices_forecast_tbl", self._schema)
        hp_zip = _get_zip_column(HomePriceTbl)
        fc_zip = _get_zip_column(HomePriceForecastTbl)
        hp_price = _get_price_column(HomePriceTbl)
        fc_price = _get_forecast_column(HomePriceForecastTbl)

        with Session(self._engine) as session:
            actual_subq = (
                session.query(
                    hp_zip.label("zip_code"),
                    func.avg(hp_price).label("avg_actual"),
                )
                .select_from(HomePriceTbl)
                .group_by(hp_zip)
                .subquery()
            )
            forecast_subq = (
                session.query(
                    fc_zip.label("zip_code"),
                    func.avg(fc_price).label("avg_forecast"),
                )
                .select_from(HomePriceForecastTbl)
                .group_by(fc_zip)
                .subquery()
            )
            a = actual_subq.c
            f = forecast_subq.c
            pct_expr = func.abs(a.avg_actual - f.avg_forecast) / func.nullif(a.avg_actual, 0) * 100
            rows = (
                session.query(
                    a.zip_code,
                    a.avg_actual,
                    f.avg_forecast,
                    pct_expr.label("pct_diff"),
                )
                .select_from(actual_subq)
                .join(forecast_subq, a.zip_code == f.zip_code)
                .filter(pct_expr > percentage)
                .all()
            )
        return [
            {"zip_code": r.zip_code, "avg_actual": r.avg_actual, "avg_forecast": r.avg_forecast, "pct_diff": r.pct_diff}
            for r in rows
        ]

    # --- Task 10: Repository methods (see sql_queries.md Task 10) ---

    def get_all_zip_codes(self) -> list[str]:
        """Retrieve all distinct ZIP codes (from home_prices_tbl)."""
        HomePriceTbl = get_model(self._engine, "home_prices_tbl", self._schema)
        zip_col = _get_zip_column(HomePriceTbl)

        with Session(self._engine) as session:
            rows = (
                session.query(zip_col)
                .distinct()
                .order_by(zip_col)
                .all()
            )
        return [str(r[0]) for r in rows]

    def get_full_zip_profile(self, zip_code: str | int) -> dict[str, Any]:
        """Fetch full ZIP profile: prices, rent, employment, race, income. Uses Task 2, 4, 7, 6 for this ZIP."""
        profile: dict[str, Any] = {"zip_code": str(zip_code)}
        zip_str = str(zip_code)
        for row in self.average_home_price_per_zip():
            if str(row.get("zip_code")) == zip_str:
                profile["avg_home_price"] = row.get("avg_home_price")
                break
        try:
            for row in self.compare_rent_vs_home_prices():
                if str(row.get("zip_code")) == zip_str:
                    profile["average_rent"] = row.get("average_rent")
                    break
        except Exception:
            pass
        try:
            for row in self.employment_vs_home_prices():
                if str(row.get("zip_code")) == zip_str:
                    profile["employment_rate"] = row.get("employment_rate")
                    break
        except Exception:
            pass
        try:
            demo = self.zip_demographics(zip_code)
            if demo:
                profile["demographics"] = demo
        except Exception:
            pass
        return profile

    def get_zip_summary_statistics(self, zip_code: str | int) -> dict[str, Any]:
        """Calculate summary statistics for a ZIP code. Uses Task 1 (fetch by zip), then Python min/max/avg."""
        stats: dict[str, Any] = {"zip_code": str(zip_code)}
        prices = self.fetch_home_prices_by_zip(zip_code)
        if not prices:
            return stats
        HomePriceTbl = get_model(self._engine, "home_prices_tbl", self._schema)
        price_col = _get_price_column(HomePriceTbl)
        price_key = price_col.name
        values = [float(r[price_key]) for r in prices if r.get(price_key) is not None]
        if values:
            stats["count"] = len(values)
            stats["min_price"] = min(values)
            stats["max_price"] = max(values)
            stats["avg_price"] = sum(values) / len(values)
        return stats
