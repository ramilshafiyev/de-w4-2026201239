import sys
from pathlib import Path
import duckdb
from src.logger import get_logger

logger = get_logger("load")
BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "gold" / "warehouse.duckdb"


def load_day(day: str) -> int:
    gold_parquet = BASE_DIR / "gold" / f"day={day}" / "daily_summary.parquet"
    if not gold_parquet.exists():
        raise FileNotFoundError(f"Gold parquet tapılmadı: {gold_parquet}")

    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    con = duckdb.connect(str(DB_PATH))
    try:
        con.execute("""
            CREATE TABLE IF NOT EXISTS gold_daily_summary (
                sensor            VARCHAR NOT NULL,
                day               DATE NOT NULL,
                city              VARCHAR NOT NULL,
                avg_temp_c        DOUBLE NOT NULL,
                max_pm25          DOUBLE NOT NULL,
                pm25_exceed_hours INTEGER NOT NULL,
                PRIMARY KEY (sensor, day)
            )
        """)

        con.execute(
            """
            INSERT INTO gold_daily_summary (
                sensor, day, city, avg_temp_c, max_pm25, pm25_exceed_hours
            )
            SELECT
                sensor,
                CAST(day AS DATE),
                city,
                avg_temp_c,
                max_pm25,
                pm25_exceed_hours
            FROM read_parquet(?)
            ON CONFLICT (sensor, day) DO UPDATE SET
                city = EXCLUDED.city,
                avg_temp_c = EXCLUDED.avg_temp_c,
                max_pm25 = EXCLUDED.max_pm25,
                pm25_exceed_hours = EXCLUDED.pm25_exceed_hours
            """,
            [str(gold_parquet)],
        )

        total_rows = con.execute("SELECT COUNT(*) FROM gold_daily_summary").fetchone()[0]
        day_rows = con.execute(
            "SELECT COUNT(*) FROM gold_daily_summary WHERE day = CAST(? AS DATE)",
            [day],
        ).fetchone()[0]
        logger.info("LOAD_DONE date=%s day_rows=%d total_rows=%d", day, day_rows, total_rows)
        print(f"date={day} | day_rows={day_rows} | COUNT(*)={total_rows}")
        return total_rows
    finally:
        con.close()


if __name__ == "__main__":
    target_day = sys.argv[1] if len(sys.argv) > 1 else "2026-11-03"
    load_day(target_day)
