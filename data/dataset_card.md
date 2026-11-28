# Dataset card: EV Battery State-of-Health (SoH) Telemetry

| Item | Value |
|---|---|
| Source | Hugging Face, `Jayan12321/ev-battery-health-telemetry` |
| Link | https://huggingface.co/datasets/Jayan12321/ev-battery-health-telemetry |
| Author | Jayan Gupta |
| Licence | CC0 1.0 (public domain), shown in the dataset metadata. Allows educational use |
| File | `data/raw/ev_battery_health_telemetry.csv` (kept exactly as downloaded, never edited) |
| Format | CSV, comma separated, header row, CRLF line ends, no BOM |
| Size | 4,500 records, 11 columns, 351,564 bytes |
| Date collected | 2026-11-28 (source last modified 2026-10-18) |
| One record | One electric vehicle battery pack: its chemistry, capacity, age, usage and health at one point in time. `vehicle_id` is unique per record |
| Personal data | None. `vehicle_id` is a code (EV-BAT-10000...), no names, phones or IDs, so no anonymising is needed |

## Columns
| Column | Meaning |
|---|---|
| vehicle_id | unique code of the vehicle/battery |
| battery_chemistry | NMC, LFP or NCA |
| nominal_capacity_kwh | rated capacity |
| state_of_health_pct | remaining capacity vs new (%) |
| odometer_reading_km | distance travelled |
| equivalent_full_cycles | full charge cycles |
| fast_charging_ratio | share of fast charging (0 to 1) |
| avg_ambient_temp_c | average ambient temperature |
| internal_resistance_mohm | internal resistance |
| annual_degradation_rate_pct | health lost per year |
| warranty_status | In-Warranty or Out-of-Warranty |

## Quality check (counts only, nothing fixed yet)
| Check | Result |
|---|---|
| Blank / missing values (all 11 columns) | 0 |
| Duplicate full rows | 0 |
| Duplicate vehicle_id | 0 |
| Cells with leading or trailing spaces | 0 |
| Non-numeric values in numeric columns | 0 |
| state_of_health_pct outside 0-100 | 0 (range 84.86 to 98.50) |
| fast_charging_ratio outside 0-1 | 0 (range 0.00 to 0.90) |
| Odometer zero or negative | 0 (range 5,043 to 219,884 km) |
| battery_chemistry values | NMC 2,463, LFP 1,581, NCA 456 (3 spellings, no variants) |
| warranty_status values | In-Warranty 3,266, Out-of-Warranty 1,234 |
| All fields stored as text in the CSV | 11 of 11, so numbers need converting in Phase IV |

The data is already very clean, so the Phase IV cleaning step will mostly be type conversion and trimming.

## Limitations
- Generic EV battery telemetry, not Rwandan e-motorbike data. It will be mapped onto bikes and batteries in Phase II.
- Nominal capacity is 55 to 100 kWh (car-size packs). E-motorbike packs are about 3 to 5 kWh, so capacity must be scaled or mapped when loading.
- The dataset page lists different column names (cycle_count, cell_temperature, ...) than the CSV actually contains. The CSV was used as the truth.
- The page says 1K to 10K rows in one place and under 1K in another; the file itself has 4,500.
