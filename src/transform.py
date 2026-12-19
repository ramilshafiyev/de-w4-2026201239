import json
import sys
from pathlib import Path
import pandas as pd
from src.logger import get_logger

logger = get_logger("transform")
BASE_DIR = Path(__file__).resolve().parent.parent


def transform_day(day: str) -> tuple[Path, Path]:
    bronze_dir = BASE_DIR / "bronze" / day
    page_files = sorted(bronze_dir.glob("page_*.json"))
    if not page_files:
        raise FileNotFoundError(f"Bronze faylları tapılmadı: {bronze_dir}")

    records = []
    for pf in page_files:
        payload = json.loads(pf.read_text(encoding="utf-8"))
        records.extend(payload.get("items", []))

    df = pd.DataFrame(records)
    if df.empty:
        raise ValueError(f"Boş data: {day}")

    # Silver: düzgün tiplər və dublikatların təmizlənməsi
    df["sensor"] = df["sensor"].astype("string")
    df["city"] = df["city"].astype("string")
    df["ts"] = pd.to_datetime(df["ts"], errors="raise")
    df["day"] = df["ts"].dt.strftime("%Y-%m-%d").astype("string")
    df["temp_c"] = pd.to_numeric(df["temp_c"], errors="raise").astype("float64")
    df["pm25"] = pd.to_numeric(df["pm25"], errors="raise").astype("float64")
    df = df.drop_duplicates(subset=["sensor", "ts"]).sort_values(["sensor", "ts"])

    silver_dir = BASE_DIR / "silver" / f"day={day}"
    silver_dir.mkdir(parents=True, exist_ok=True)
    silver_path = silver_dir / "readings.parquet"
    df.to_parquet(silver_path, index=False)
    logger.info("SILVER_SAVED date=%s rows=%d path=%s", day, len(df), silver_path)

    # Gold: sensor və gün üzrə aqreqasiya
    gold = (
        df.groupby(["sensor", "day", "city"], as_index=False)
        .agg(
            avg_temp_c=("temp_c", "mean"),
            max_pm25=("pm25", "max"),
            pm25_exceed_hours=("pm25", lambda s: int((s > 35).sum())),
        )
    )
    gold["avg_temp_c"] = gold["avg_temp_c"].round(2)
    gold["max_pm25"] = gold["max_pm25"].round(2)

    gold_dir = BASE_DIR / "gold" / f"day={day}"
    gold_dir.mkdir(parents=True, exist_ok=True)
    gold_path = gold_dir / "daily_summary.parquet"
    gold.to_parquet(gold_path, index=False)
    logger.info("GOLD_PREPARED date=%s rows=%d path=%s", day, len(gold), gold_path)

    print("\nSilver sütun tipləri:")
    print(df.dtypes)
    print("\nGold cədvəli (önizləmə):")
    print(gold.to_string(index=False))

    return str(silver_path), str(gold_path)


if __name__ == "__main__":
    target_day = sys.argv[1] if len(sys.argv) > 1 else "2026-11-03"
    transform_day(target_day)
