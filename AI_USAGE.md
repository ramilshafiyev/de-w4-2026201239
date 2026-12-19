# Süni İntellekt İstifadəsi

Bu tapşırıqda süni intellekt (Gemini) köməkçi alət kimi aşağıdakı hissələrdə istifadə olunub:

1. **Kod strukturu və şablonlar:** `src/http_client.py` (eksponensial backoff + jitter + `Retry-After` məntiqi), `src/extract.py` (generatorla səhifələmə), `src/transform.py`, `src/load.py` (DuckDB upsert) və `dags/week4_2026201239.py` fayllarının strukturunun qurulması.
2. **Xətaların aradan qaldırılması (Debugging):** Windows mühitində `.venv` yolunun düzəldilməsi, GitHub Codespaces-də Python 3.12 ilə Airflow 2.10.5 quraşdırılması və Airflow XCom-da yaranan `PosixPath is not JSON serializable` xətasının `str(...)` ilə həlli.
3. **Sənədləşmə:** `REPORT.md` və `DECISIONS.md` fayllarının formatlanması (bütün rəqəmlər real `logs/pipeline.log` və `gold/warehouse.duckdb` çıxışlarından götürülüb).

Bütün kod sətirbəsətir oxunub, yerli mühitdə və Airflow backfill zamanı icra edilib, parametrləri (retry sayı, gecikmə, API xəta ehtimalı) şifahi müdafiədə dəyişib izah etməyə hazıram.
