import random
import time
import requests
from src.logger import get_logger

logger = get_logger("http_client")


def fetch_with_retry(
    url: str,
    params: dict,
    timeout: float = 5.0,
    max_retries: int = 6,
    base_delay: float = 0.5,
) -> dict:
    """Timeout, status kodu qərarı, eksponensial backoff + jitter və Retry-After."""
    for attempt in range(1, max_retries + 1):
        logger.info("REQUEST url=%s params=%s attempt=%d", url, params, attempt)
        try:
            resp = requests.get(url, params=params, timeout=timeout)
        except requests.RequestException as exc:
            wait = round(base_delay * (2 ** (attempt - 1)) + random.uniform(0, 0.5), 3)
            logger.warning(
                "RETRY status=NETWORK_ERR attempt=%d wait_sec=%.3f err=%s",
                attempt, wait, exc,
            )
            if attempt == max_retries:
                raise
            time.sleep(wait)
            continue

        status = resp.status_code

        if status == 200:
            data = resp.json()
            logger.info(
                "RESPONSE status=200 date=%s page=%s items=%d",
                params.get("date"), params.get("page"), len(data.get("items", [])),
            )
            return data

        if status == 429:
            retry_after = float(resp.headers.get("Retry-After", base_delay))
            jitter = random.uniform(0.1, 0.5)
            wait = round(retry_after + jitter, 3)
            logger.warning(
                "RETRY status=429 attempt=%d wait_sec=%.3f retry_after=%.1f",
                attempt, wait, retry_after,
            )
        elif status in (500, 502, 503, 504):
            backoff = base_delay * (2 ** (attempt - 1))
            jitter = random.uniform(0.0, 0.5)
            wait = round(backoff + jitter, 3)
            logger.warning(
                "RETRY status=%d attempt=%d wait_sec=%.3f reason=backoff_jitter",
                status, attempt, wait,
            )
        else:
            logger.error("FATAL status=%d params=%s", status, params)
            resp.raise_for_status()

        if attempt == max_retries:
            raise RuntimeError(f"Max retries ({max_retries}) exceeded for {params}")
        time.sleep(wait)

    raise RuntimeError("Unexpected retry loop exit")
