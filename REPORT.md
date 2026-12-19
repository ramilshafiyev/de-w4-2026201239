# Həftə 4 Hesabatı — Etibarsız API-dən İdempotent ETL Pipeline

* **Tələbə ID:** `2026201239`
* **Şəhər:** Qəbələ
* **Sensor sayı:** 6 (`S55-1` – `S55-6`)
* **Backfill dövrü:** `2026-11-01` – `2026-11-07` (7 gün)
* **Airflow DAG:** `week4_2026201239`

## 1. API Kəşfiyyatı
* Günlük ölçüm sayı: $6 \text{ sensor} \times 24 \text{ saat} = 144$ sətir.
* `per_page=20` parametri ilə bir günün datası **8 səhifədə** gəlir (ilk 7 səhifə 20 sətir, 8-ci səhifə 4 sətir).
* Fərdi xəta ehtimalı (`FAIL = 0.15 + (2026201239 % 10) / 100 = 0.24`): `200 OK`, `429 Too Many Requests` (`Retry-After: 2` başlığı ilə) və `503 Service Unavailable` status kodları müşahidə olundu.

## 2. Backfill Log Statistikası (`logs/pipeline.log` əsasında)

| Göstərici | Dəyər |
| :--- | :---: |
| Cəmi HTTP sorğu sayı (`REQUEST`) | **69** |
| Uğurlu cavab sayı (`200 OK`) | **56** (7 gün × 8 səhifə) |
| `429 Too Many Requests` sayı | **7** |
| `503 Service Unavailable` sayı | **6** |
| Cəmi təkrar cəhd (retry) sayı | **13** |
| Ən uzun gözləmə müddəti (`wait_sec`) | **2.459 saniyə** (`429` + `Retry-After: 2.0` + jitter) |

## 3. Gold Cədvəli Nəticələri (`gold_daily_summary`)
7 günlük backfill nəticəsində `gold/warehouse.duckdb` bazasındakı `gold_daily_summary` cədvəlində cəmi **42 sətir** ($7 \text{ gün} \times 6 \text{ sensor}$) formalaşdı. Eyni gün təkrar icra olunduqda `ON CONFLICT (sensor, day) DO UPDATE` hesabına sətir sayı dəyişmədi.

**PM2.5 > 35 həddini ən çox aşan sensor və gün:**
* **Sensor:** `S55-4`
* **Gün:** `2026-11-06`
* **Həddi aşma müddəti:** **9 saat** (orta temperatur: `9.62 °C`, maksimum PM2.5: `62.8`)

Ən yüksək 5 nəticə:

| Sensor | Gün | Orta Temp (°C) | Max PM2.5 | PM2.5 > 35 (saat) |
| :--- | :--- | :---: | :---: | :---: |
| **S55-4** | **2026-11-06** | 9.62 | 62.8 | **9** |
| S55-6 | 2026-11-05 | 12.78 | 56.3 | 7 |
| S55-5 | 2026-11-01 | 13.02 | 51.8 | 7 |
| S55-5 | 2026-11-06 | 11.30 | 63.8 | 6 |
| S55-5 | 2026-11-07 | 13.57 | 54.2 | 6 |

## 4. Sınanan Əlavə Alətlərdən Öyrəndiklərim
* **`curl -i`:** HTTP cavab başlıqlarını birbaşa terminalda görmək `429` cavabındakı `Retry-After: 2` başlığını və `503` cavabının quruluşunu kod yazmadan dəqiqləşdirməyə kömək etdi.
* **`airflow dags test`:** DAG-ı UI və scheduler qaldırmadan terminalda sürətli yoxlamaq `PosixPath` obyektinin Airflow XCom-da JSON serializasiya xətasını dərhal tapıb düzəltməyə imkan verdi.
* **`mock_api_w4.py` kod analizi:** Python standart kitabxanası (`http.server`) ilə deterministik seed-ə əsaslanan etibarsız test serverinin necə qurulduğunu və jitter olmadan eyni anda təkrar sorğu göndərən klientlərin serverdə "thundering herd" yükü yaradacağını gördüm.
