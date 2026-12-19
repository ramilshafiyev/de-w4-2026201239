# Qərar Jurnalı (ADR) — Həftə 4

## Qərar 1: Retry sayı, eksponensial backoff + jitter və `Retry-After` strategiyası
* **Seçilən yanaşma:** `max_retries=6`, `base_delay=0.5s`, `timeout=5.0s`. `503` xətalarında eksponensial backoff ($0.5 \times 2^{\text{attempt}-1}$) + təsadüfi jitter (`0.0–0.5s`), `429` cavablarında isə serverin göndərdiyi `Retry-After` başlığına hörmət + kiçik jitter (`0.1–0.5s`) tətbiq olundu.
* **Rədd edilən alternativ:** Sabit intervallı retry (məs. hər dəfə `time.sleep(2)`) və ya `Retry-After` başlığını nəzərə almamaq.
* **Səbəb:** Sabit gecikmə çoxlu klient eyni anda sorğu göndərdikdə "thundering herd" effekti yaradaraq serveri yenidən çökdürür; `24%` xəta ehtimalında `max_retries=6` ilə ardıcıl uğursuzluq ehtimalı $0.24^6 \approx 0.019\%$-ə enir.

## Qərar 2: İdempotentlik üsulu
* **Seçilən yanaşma:** DuckDB cədvəlində `(sensor, day)` kompozit `PRIMARY KEY` təyin edilib və yükləmə `INSERT INTO ... ON CONFLICT (sensor, day) DO UPDATE SET ...` (upsert) ilə icra olunur.
* **Rədd edilən alternativ:** Cədvəli tamamilə silib yenidən yaratmaq (`TRUNCATE` / `DROP TABLE`) və ya sadə `INSERT` edib dublikatları sonradan `DISTINCT` ilə təmizləmək.
* **Səbəb:** `TRUNCATE` 7 günlük backfill və ya tək günün təkrar icrası zamanı digər günlərin datasını itirmə riski yaradır; sadə `INSERT` isə təkrar icrada sətir sayını artırır. Upsert yalnız həmin `(sensor, day)` açarlarını yeniləyir və istənilən günün təhlükəsiz təkrar icrasına (replay/backfill) zəmanət verir.

## Qərar 3: Məlumat qatları və partisiyalama strukturu
* **Seçilən yanaşma:** Medallion arxitekturası — `bronze/<YYYY-MM-DD>/page_<n>.json`, `silver/day=<YYYY-MM-DD>/readings.parquet` (Hive üslublu tarix partisiyası) və `gold/day=<YYYY-MM-DD>/daily_summary.parquet` + `gold/warehouse.duckdb`.
* **Rədd edilən alternativ:** Bütün günləri tək bir böyük CSV/Parquet faylında saxlamaq və ya xam JSON-ları saxlamadan birbaşa bazaya yazmaq.
* **Səbəb:** Gün üzrə partisiyalama Airflow-un `{{ ds }}` məntiqi tarixi ilə birbaşa uzlaşır — tək bir günü yenidən emal edəndə digər günlərin fayllarına toxunulmur. Bronze qatının saxlanması isə transformasiya məntiqi dəyişdikdə API-yə yenidən sorğu atmadan replay etməyə imkan verir.
