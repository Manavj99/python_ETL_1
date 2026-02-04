"""
Single entry point: runs connection check, schema extraction, and all 10 ZIP code tasks.
Each task returns and displays its required data separately. All SQL is Pure ORM.
Usage: python main.py
"""
from sqlalchemy import text

from db import Database
from models import init_orm_models
from schema_extractor import SchemaExtractor, SchemaInfo
from zipcode_analysis import HomePrice, ZipCodeRepository


def main() -> None:
    db = Database()
    with db.get_connection() as conn:
        conn.execute(text("SELECT 1"))
        print("Connection OK\n")

        extractor = SchemaExtractor(conn)
        schemas: list[SchemaInfo] = extractor.extract_all()
        print(f"Found {len(schemas)} schema(s)\n")
        # Build table -> column names from extracted schemas (single source of truth)
        table_columns: dict[str, list[str]] = {}
        for schema in schemas:
            print(f"Schema: {schema.name}")
            for table in schema.tables:
                cols = [c.name for c in table.columns]
                table_columns[table.name] = cols
                print(f"  Table: {table.name}  columns={cols}")
            print()

        schema_name = schemas[0].name if schemas else "public"
        init_orm_models(conn.engine, schema_name)  # cache models for get_model()
        repo = ZipCodeRepository(conn.engine, schema=schema_name)

        # Sample ZIP and params for tasks that need them
        all_zips = repo.get_all_zip_codes()
        sample_zip = all_zips[0] if all_zips else "01001"
        price_threshold = 500_000
        forecast_diff_pct = 10.0

        # --- Task 1: Fetch Home Prices by ZIP Code ---
        print("=" * 60)
        print("TASK 1: Fetch Home Prices by ZIP Code")
        print("  Returns: list of dictionaries (all rows for given ZIP)")
        task1_result: list[dict] = repo.fetch_home_prices_by_zip(sample_zip)
        print(f"  ZIP: {sample_zip} -> {len(task1_result)} row(s)")
        if task1_result:
            print(f"  Sample row: {task1_result[0]}")
        print()

        # --- Task 2: Average Home Price per ZIP ---
        print("=" * 60)
        print("TASK 2: Average Home Price Calculation")
        print("  Returns: list of dicts (zip_code, avg_home_price)")
        task2_result: list[dict] = repo.average_home_price_per_zip()
        print(f"  Total ZIPs: {len(task2_result)}")
        if task2_result:
            print(f"  First 3: {task2_result[:3]}")
        print()

        # --- Task 3: HomePrice class + list of HomePrice objects ---
        print("=" * 60)
        print("TASK 3: Class for Home Prices")
        print("  Returns: list of HomePrice objects")
        task3_result: list[HomePrice] = repo.get_home_prices_as_objects(sample_zip)
        print(f"  ZIP: {sample_zip} -> {len(task3_result)} HomePrice object(s)")
        if task3_result:
            print(f"  First object .as_dict(): {task3_result[0].as_dict()}")
        print()

        # --- Task 4: Compare Rent vs Home Prices ---
        print("=" * 60)
        print("TASK 4: Compare Rent vs Home Prices")
        print("  Returns: list of dicts (zip_code, average_home_price, average_rent)")
        task4_result: list[dict] = repo.compare_rent_vs_home_prices()
        print(f"  Total ZIPs: {len(task4_result)}")
        if task4_result:
            print(f"  First 3: {task4_result[:3]}")
        print()

        # --- Task 5: SF Home Price Filter ---
        print("=" * 60)
        print("TASK 5: San Francisco Home Price Filter")
        print("  Returns: list of dicts (price > threshold)")
        task5_result: list[dict] = repo.sf_home_prices_above_threshold(price_threshold)
        print(f"  Threshold: {price_threshold} -> {len(task5_result)} row(s)")
        if task5_result:
            print(f"  First 2: {task5_result[:2]}")
        print()

        # --- Task 6: ZIP Code Demographics ---
        print("=" * 60)
        print("TASK 6: ZIP Code Demographics Aggregation")
        print("  Returns: dict (demographic and income data for ZIP)")
        task6_result: dict = repo.zip_demographics(sample_zip)
        print(f"  ZIP: {sample_zip}")
        print(f"  Keys: {list(task6_result.keys())[:10]}..." if len(task6_result) > 10 else f"  Data: {task6_result}")
        if task6_result and len(task6_result) <= 15:
            print(f"  Full: {task6_result}")
        print()

        # --- Task 7: Employment vs Home Prices ---
        print("=" * 60)
        print("TASK 7: Employment vs Home Prices")
        print("  Returns: list of dicts (zip_code, employment_rate, avg_home_price)")
        task7_result: list[dict] = repo.employment_vs_home_prices()
        print(f"  Total ZIPs: {len(task7_result)}")
        if task7_result:
            print(f"  First 3: {task7_result[:3]}")
        print()

        # --- Task 8: Mobility and Geography ---
        print("=" * 60)
        print("TASK 8: Mobility and Geography Analysis")
        print("  Returns: custom object (mobility + geography dicts)")
        task8_result = repo.mobility_and_geography(sample_zip)
        print(f"  ZIP: {sample_zip}")
        print(f"  .mobility keys: {list(task8_result.mobility.keys())}")
        print(f"  .geography keys: {list(task8_result.geography.keys())}")
        if task8_result.mobility:
            print(f"  mobility sample: {dict(list(task8_result.mobility.items())[:3])}")
        if task8_result.geography:
            print(f"  geography sample: {dict(list(task8_result.geography.items())[:3])}")
        print()

        # --- Task 9: Forecast vs Actual Prices ---
        print("=" * 60)
        print("TASK 9: Forecast vs Actual Prices")
        print("  Returns: list of dicts (ZIPs where forecast diff > given %)")
        task9_result: list[dict] = repo.forecast_vs_actual_diff_pct(forecast_diff_pct)
        print(f"  Percentage: {forecast_diff_pct}% -> {len(task9_result)} ZIP(s)")
        if task9_result:
            print(f"  First 3: {task9_result[:3]}")
        print()

        # --- Task 10: Repository (all ZIPs, full profile, summary stats) ---
        print("=" * 60)
        print("TASK 10: Repository Class for ZIP Code Analysis")
        print("  (a) Retrieve all ZIP codes")
        task10a_result: list[str] = repo.get_all_zip_codes()
        print(f"  -> {len(task10a_result)} ZIP(s). First 5: {task10a_result[:5]}")
        print("  (b) Full ZIP code profile (prices, rent, employment, race, income)")
        task10b_result: dict = repo.get_full_zip_profile(sample_zip)
        print(f"  ZIP: {sample_zip} -> keys: {list(task10b_result.keys())}")
        print("  (c) Summary statistics for a ZIP code")
        task10c_result: dict = repo.get_zip_summary_statistics(sample_zip)
        print(f"  ZIP: {sample_zip} -> {task10c_result}")
        print()

        print("=" * 60)
        print("All 10 tasks completed. Each result is stored in task1_result .. task10c_result.")
        print("=" * 60)
        # Expose results for callers if needed (e.g. return or use in tests)
        _ = (
            task1_result,
            task2_result,
            task3_result,
            task4_result,
            task5_result,
            task6_result,
            task7_result,
            task8_result,
            task9_result,
            task10a_result,
            task10b_result,
            task10c_result,
        )


if __name__ == "__main__":
    main()
