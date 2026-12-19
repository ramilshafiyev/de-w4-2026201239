import json
import os
import sys
from pathlib import Path
from typing import Iterator
from src.http_client import fetch_with_retry
from src.logger import get_logger

logger = get_logger("extract")
BASE_DIR = Path(__file__).resolve().parent.parent
API_URL = os.getenv("API_URL", "http://localhost:8000/v1/readings")


def iter_pages(day: str, per_page: int = 20) -> Iterator[tuple[int, dict]]:
    """Bütün səhifələri generatorla oxuyur; boş items gələndə dayanır."""
    page = 1
    while True:
        payload = fetch_with_retry(
            API_URL,
            params={"date": day, "page": page, "per_page": per_page},
        )
        items = payload.get("items", [])
        if not items:
            logger.info("EXTRACT_DONE date=%s last_empty_page=%d", day, page)
            break
        yield page, payload
        if len(items) < per_page:
            logger.info("EXTRACT_DONE date=%s final_page=%d items=%d", day, page, len(items))
            break
        page += 1


def extract_day(day: str, per_page: int = 20) -> Path:
    out_dir = BASE_DIR / "bronze" / day
    out_dir.mkdir(parents=True, exist_ok=True)
    total_items = 0
    page_count = 0

    for page, payload in iter_pages(day, per_page=per_page):
        out_file = out_dir / f"page_{page}.json"
        out_file.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
        total_items += len(payload.get("items", []))
        page_count += 1

    logger.info("BRONZE_SAVED date=%s pages=%d total_items=%d dir=%s", day, page_count, total_items, out_dir)
    return str(out_dir)


if __name__ == "__main__":
    target_day = sys.argv[1] if len(sys.argv) > 1 else "2026-11-03"
    extract_day(target_day)
