# Normalization: from the raw data to 3NF

Project: EbikeCare. Raw data: `data/raw/ev_battery_health_telemetry.csv` (4,500 rows, one row per battery pack). Real rows below come from the raw file and from my own database (bike RW024E).

## 0. The raw file (starting point)
Every row mixes the vehicle, its battery, its usage and its warranty in one wide row. First 3 raw rows:

| vehicle_id | battery_chemistry | nominal_capacity_kwh | state_of_health_pct | odometer_reading_km | equivalent_full_cycles | internal_resistance_mohm | warranty_status |
|---|---|---|---|---|---|---|---|
| EV-BAT-10000 | NMC | 75.0 | 96.22 | 44438.0 | 114.8 | 13.24 | In-Warranty |
| EV-BAT-10001 | NMC | 100.0 | 94.99 | 183975.0 | 325.8 | 13.49 | Out-of-Warranty |
| EV-BAT-10002 | NMC | 100.0 | 94.62 | 214357.0 | 386.0 | 14.84 | Out-of-Warranty |

(3 more columns not shown: fast_charging_ratio, avg_ambient_temp_c, annual_degradation_rate_pct.) The key is `vehicle_id`. The file has no trips, services or cooperatives, so the other tables are my own design. The steps below show how everything EbikeCare tracks about one bike ends up in 3NF.

## 1. UNF (unnormalized): everything about one bike in one record
Bike RW024E, real data:

| plate_no | coop_name | district | battery_serial | chemistry | mileage_km | trips | services | parts | inspection |
|---|---|---|---|---|---|---|---|---|---|
| RW024E | Kigali Moto Coop | Gasabo | EV-BAT-10023 | LFP | 60084 | (274, 2026-11-26 08:00, 7 km), (24, 2026-11-27 08:00, 17 km) | (38, Basic check, every 1000 km, at 59796 km) | (Brake pads x2) | (8, brakes ok, tyres ok, battery ok) |

Problem: the trips, services, parts and inspections cells hold lists (repeating groups).

## 2. 1NF: remove the repeating groups
One value per cell. A bike with 2 trips becomes 2 rows. Key becomes (plate_no, trip_id).

| plate_no | coop_name | district | battery_serial | chemistry | mileage_km | trip_id | trip_start | trip_km |
|---|---|---|---|---|---|---|---|---|
| RW024E | Kigali Moto Coop | Gasabo | EV-BAT-10023 | LFP | 60084 | 274 | 2026-11-26 08:00 | 7 |
| RW024E | Kigali Moto Coop | Gasabo | EV-BAT-10023 | LFP | 60084 | 24 | 2026-11-27 08:00 | 17 |

The same is done for services (one row per job), parts (one row per part used) and inspections. The bike data is now repeated on every row.

## 3. 2NF: remove partial dependencies
With the key (plate_no, trip_id), the columns coop_name, district, battery_serial, chemistry and mileage_km depend only on `plate_no`, not on the whole key (partial dependency). They move to a BIKE table. Trip data depends on the whole key and stays in TRIP_LOG.

BIKE (plate_no is the key; I added a surrogate `bike_id`):

| bike_id | plate_no | coop_name | district | battery_serial | chemistry | mileage_km |
|---|---|---|---|---|---|---|
| 24 | RW024E | Kigali Moto Coop | Gasabo | EV-BAT-10023 | LFP | 60084 |

TRIP_LOG:

| trip_id | bike_id | start_time | distance_km |
|---|---|---|---|
| 274 | 24 | 2026-11-26 08:00 | 7 |
| 24 | 24 | 2026-11-27 08:00 | 17 |

Same split for services: MAINTENANCE_JOB (job 38, bike 24, Basic check, 59796 km), PART_USED (job 38, Brake pads, qty 2, depends on the job and the part), INSPECTION (8, bike 24, Y/Y/Y).

## 4. 3NF: remove transitive dependencies
In BIKE, some columns depend on another non-key column, not on the bike directly:
- `district` depends on `coop_name` (bike, then coop, then district). Moves to COOPERATIVE.
- `chemistry` (and capacity, cycles, health) depend on the battery (`battery_serial`), not the bike. A battery can be swapped between bikes. Moves to BATTERY.
- In MAINTENANCE_JOB, the service interval (1000 km) depends on the service type "Basic check", not on the job. Moves to SERVICE_TYPE.

| coop_id | coop_name | district |
|---|---|---|
| 1 | Kigali Moto Coop | Gasabo |

| battery_id | serial_no | chemistry |
|---|---|---|
| 24 | EV-BAT-10023 | LFP |

| type_id | type_name | interval_km |
|---|---|---|
| 1 | Basic check | 1000 |

BIKE now only keeps its own data plus foreign keys (coop_id, battery_id):

| bike_id | plate_no | coop_id | battery_id | mileage_km |
|---|---|---|---|---|
| 24 | RW024E | 1 | 24 | 60084 |

Riders are a separate table (RIDER) because a rider belongs to a cooperative and does many trips (TRIP_LOG has rider_id). AUDIT_LOG is standalone and records changes.

## 5. Result: 10 tables in 3NF
COOPERATIVE, RIDER, BATTERY, BIKE, SERVICE_TYPE, TRIP_LOG, MAINTENANCE_JOB, PART_USED, INSPECTION, AUDIT_LOG. No many-to-many relationship needed a junction table: trips link one bike and one rider, and a battery sits in one bike at a time (the bike table holds battery_id).

## 6. Raw field to table column mapping (cleaning checklist for Phase IV)
| Raw field | Goes to | Conversion |
|---|---|---|
| vehicle_id | battery.serial_no | trim |
| battery_chemistry | battery.chemistry | trim, upper case (NMC, LFP, NCA) |
| nominal_capacity_kwh | battery.capacity_kwh | text to NUMBER(5,2), divided by 20 to turn a car pack into a motorbike pack |
| state_of_health_pct | battery.health_pct | text to NUMBER |
| odometer_reading_km | bike.mileage_km | text to NUMBER |
| equivalent_full_cycles | battery.cycles | text to NUMBER, rounded |
| internal_resistance_mohm | battery.resistance_mohm | text to NUMBER(5,2) |
| fast_charging_ratio | dropped | not needed for the prototype, could feed a later health score |
| avg_ambient_temp_c | dropped | not needed for the prototype |
| annual_degradation_rate_pct | dropped | not needed, health is scored from cycles |
| warranty_status | dropped | warranty is not tracked in this version |

Everything else (cooperatives, riders, trips, services, parts, inspections, bike plates and positions) is generated sample data, not from the dataset.
