# Data dictionary (Phase IV, final tables)

Oracle PDB `wed_29273_axel_ebikecare_db`, schema `axel_admin`. All keys are identity columns (Oracle makes the numbers). Every constraint is named and ENABLED/VALIDATED.

## COOPERATIVE
Why: a moto-taxi cooperative owns bikes and has riders. Stored once so the name and district are not repeated on every bike (3NF).
| Column | Type | Null? | Constraint | Why |
|---|---|---|---|---|
| coop_id | NUMBER identity | No | PK pk_cooperative | surrogate key, stable even if the name changes |
| coop_name | VARCHAR2(80) | No | UQ uq_cooperative_coop_name | no two cooperatives with the same name |
| district | VARCHAR2(40) | Yes | none | the district may be unknown |

## RIDER
Why: the person riding the bike. Names are made up here (no real people).
| Column | Type | Null? | Constraint | Why |
|---|---|---|---|---|
| rider_id | NUMBER identity | No | PK pk_rider | surrogate key |
| coop_id | NUMBER | Yes | FK fk_rider_cooperative, SET NULL | a rider can exist after the coop closes |
| full_name | VARCHAR2(80) | No | NOT NULL | a rider needs a name |
| phone | VARCHAR2(20) | No | UQ uq_rider_phone | one phone, one rider |

## BATTERY
Why: batteries are tracked on their own because they age, get swapped and can be retired. Loaded from the dataset.
| Column | Type | Null? | Constraint | Why |
|---|---|---|---|---|
| battery_id | NUMBER identity | No | PK pk_battery | surrogate key (the dataset id is stored as serial_no) |
| serial_no | VARCHAR2(30) | No | UQ uq_battery_serial_no | each physical battery is unique (dataset vehicle_id) |
| capacity_kwh | NUMBER(5,2) | No | CK > 0 | capacity cannot be zero or negative |
| cycles | NUMBER | No | DEFAULT 0, CK >= 0 | new battery starts at 0, cannot go negative |
| health_pct | NUMBER | No | DEFAULT 100, CK 0 to 100 | state of health is a percentage |
| chemistry | VARCHAR2(10) | Yes | CK in (NMC, LFP, NCA) | only the three types in the data |
| resistance_mohm | NUMBER(5,2) | Yes | none | internal resistance, extra health signal |
| status | VARCHAR2(15) | No | DEFAULT AVAILABLE, CK in (AVAILABLE, IN_USE, RETIRED) | keeps track of where the battery is |

## BIKE
Why: the main asset. Mileage and last service decide when the bike is due.
| Column | Type | Null? | Constraint | Why |
|---|---|---|---|---|
| bike_id | NUMBER identity | No | PK pk_bike | surrogate key |
| plate_no | VARCHAR2(15) | No | UQ uq_bike_plate_no | plates are unique |
| coop_id | NUMBER | No | FK fk_bike_cooperative, NO ACTION | every bike belongs to a cooperative |
| battery_id | NUMBER | Yes | FK fk_bike_battery, SET NULL | a bike can run without a battery for a while |
| mileage_km | NUMBER | No | DEFAULT 0, CK >= 0 | distance cannot be negative |
| last_service_km | NUMBER | No | DEFAULT 0 | mileage at the last service, used to compute what is overdue |
| status | VARCHAR2(15) | No | DEFAULT ACTIVE, CK in (ACTIVE, IN_SERVICE, RETIRED) | only valid states |
| lat, lon | NUMBER(9,6) | Yes | none | position for the map in the app |

## SERVICE_TYPE
Why: the type of service and how often it is needed. Stored once (3NF).
| Column | Type | Null? | Constraint | Why |
|---|---|---|---|---|
| type_id | NUMBER identity | No | PK pk_service_type | surrogate key |
| type_name | VARCHAR2(50) | No | UQ uq_service_type_type_name | no duplicate names |
| interval_km | NUMBER | No | CK > 0 | km between two services |

## TRIP_LOG
Why: one row per trip, used for mileage and the double booking check.
| Column | Type | Null? | Constraint | Why |
|---|---|---|---|---|
| trip_id | NUMBER identity | No | PK pk_trip_log | surrogate key |
| bike_id | NUMBER | No | FK fk_trip_log_bike, CASCADE | trips make no sense without the bike |
| rider_id | NUMBER | No | FK fk_trip_log_rider, NO ACTION | trip history must keep its rider |
| start_time, end_time | DATE | No | CK end_time > start_time | a trip ends after it starts |
| distance_km | NUMBER(6,2) | No | CK > 0 | no empty trips |

## MAINTENANCE_JOB
Why: every service done on a bike.
| Column | Type | Null? | Constraint | Why |
|---|---|---|---|---|
| job_id | NUMBER identity | No | PK pk_maintenance_job | surrogate key |
| bike_id | NUMBER | No | FK fk_maintenance_job_bike, CASCADE | jobs belong to the bike |
| type_id | NUMBER | No | FK fk_maintenance_job_service_type, NO ACTION | a job always has a type |
| job_date | DATE | No | DEFAULT SYSDATE | date is today unless told otherwise |
| mileage_at_service | NUMBER | No | NOT NULL | needed to compute the next service |
| notes | VARCHAR2(200) | Yes | none | optional comment |

## PART_USED
Why: parts used in one job (a job has many parts).
| Column | Type | Null? | Constraint | Why |
|---|---|---|---|---|
| part_id | NUMBER identity | No | PK pk_part_used | surrogate key |
| job_id | NUMBER | No | FK fk_part_used_maintenance_job, CASCADE | parts go away with their job |
| part_name | VARCHAR2(60) | No | NOT NULL | what was used |
| qty | NUMBER | No | DEFAULT 1, CK > 0 | at least one part |

## INSPECTION
Why: quick checks (brakes, tyres, battery) on a bike.
| Column | Type | Null? | Constraint | Why |
|---|---|---|---|---|
| insp_id | NUMBER identity | No | PK pk_inspection | surrogate key |
| bike_id | NUMBER | No | FK fk_inspection_bike, CASCADE | checks belong to the bike |
| insp_date | DATE | No | DEFAULT SYSDATE | date of the check |
| brake_ok, tyre_ok, battery_ok | CHAR(1) | No | DEFAULT Y, CK in (Y, N) | simple pass or fail flags |

## AUDIT_LOG
Why: records who changed a bike and when (filled by the trigger trg_bike_audit). No foreign key so the log survives deletes.
| Column | Type | Null? | Constraint | Why |
|---|---|---|---|---|
| log_id | NUMBER identity | No | PK pk_audit_log | surrogate key |
| table_name, action | VARCHAR2 | Yes | none | what changed |
| old_value, new_value | VARCHAR2(200) | Yes | none | before and after text |
| changed_by | VARCHAR2(30) | Yes | DEFAULT USER | who did it |
| changed_at | DATE | Yes | DEFAULT SYSDATE | when |

## Referential actions in Oracle
| Rule | Oracle support | What happens to child rows | When and why to use it |
|---|---|---|---|
| ON DELETE CASCADE | Supported | children are deleted with the parent | when the child has no meaning without the parent (trips of a deleted bike) |
| ON DELETE SET NULL | Supported (column must allow NULL) | child column becomes NULL | when the child can live on without the parent (bike without a battery) |
| NO ACTION | Default, no clause written | delete is refused if children exist | when history must be kept (cooperative with bikes) |
| RESTRICT | Not supported in Oracle | MySQL and PostgreSQL only | NO ACTION does the same job here |
| ON UPDATE CASCADE | Not supported in Oracle | MySQL, PostgreSQL, SQL Server only | see below |

Updating keys: Oracle cannot cascade a key change, and my keys are identity columns that never change, so there is nothing to update. If a natural key like plate_no had to change, it is a normal column (not the primary key), so one UPDATE is enough.

## Foreign key decision table
| Foreign key | Child | Parent | Rule | Why |
|---|---|---|---|---|
| fk_rider_cooperative | RIDER | COOPERATIVE | SET NULL | a rider stays on record if the coop closes |
| fk_bike_cooperative | BIKE | COOPERATIVE | NO ACTION | a coop with bikes cannot be deleted by mistake |
| fk_bike_battery | BIKE | BATTERY | SET NULL | the bike stays when its battery is retired |
| fk_trip_log_bike | TRIP_LOG | BIKE | CASCADE | trips do not exist without the bike |
| fk_trip_log_rider | TRIP_LOG | RIDER | NO ACTION | trip history must keep the rider |
| fk_maintenance_job_bike | MAINTENANCE_JOB | BIKE | CASCADE | jobs belong to the bike |
| fk_maintenance_job_service_type | MAINTENANCE_JOB | SERVICE_TYPE | NO ACTION | a used service type cannot disappear |
| fk_part_used_maintenance_job | PART_USED | MAINTENANCE_JOB | CASCADE | parts belong to the job |
| fk_inspection_bike | INSPECTION | BIKE | CASCADE | checks belong to the bike |

Demonstrated in `screenshots/10_delete_rule_tests.png` (CASCADE, SET NULL, NO ACTION).

## Indexes
| Index | Table (columns) | Why |
|---|---|---|
| idx_rider_coop_id, idx_bike_coop_id, idx_bike_battery_id, idx_trip_log_bike_id, idx_trip_log_rider_id, idx_maintenance_job_bike_id, idx_maintenance_job_type_id, idx_part_used_job_id, idx_inspection_bike_id | every foreign key | Oracle does not index foreign keys itself; without them joins are slower and a delete on the parent scans the whole child table |
| idx_trip_log_bike_times | TRIP_LOG (bike_id, start_time, end_time) | composite index for the double booking check |
| idx_bike_mileage_km | BIKE (mileage_km) | finding high-mileage bikes; plan changes from TABLE ACCESS FULL to INDEX RANGE SCAN (`screenshots/11_index_plan.png`) |
| idx_battery_serial_upper | BATTERY (upper(serial_no)) | function-based, searching a serial number in any case |
| unique indexes from the UNIQUE constraints | plate_no, serial_no, phone, names | created by Oracle with the constraints |

All indexes are stored in `ebikecare_idx`.

## Views
| View | Purpose |
|---|---|
| vw_bike_report | reporting view: bike, cooperative, battery chemistry and health on one line |
| vw_coop_summary | summary view with GROUP BY: bikes, average battery health and overdue bikes per cooperative |
| vw_battery_read | WITH READ ONLY: nobody can change battery data through it (shown rejecting an update in `screenshots/08_views.png`) |
