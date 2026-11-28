# EbikeCare: E-Bike Fleet Maintenance and Battery Health Tracker

**Student:** Axel Shema | **ID:** 29273 | **Group:** C (Wednesday)
**Course:** INSY 8311 Database Development with PL/SQL | **Instructor:** Eric Maniraguha
**Institution:** Adventist University of Central Africa (AUCA)
**Oracle PDB:** `wed_29273_axel_ebikecare_db` | **Admin user:** `axel_admin`

## Problem statement
Kigali's moto-taxi cooperatives are moving to electric bikes. Service history, battery swaps and repairs are usually kept on paper or in chat groups, so an overdue service or a worn battery is noticed only when the bike breaks down and the rider loses the day's income. EbikeCare is an Oracle database that records the fleet and enforces the maintenance rules itself.

## Objectives
**Main objective:** build an Oracle database with PL/SQL that tracks maintenance and battery health for a fleet of electric moto-taxis and enforces maintenance rules automatically.

1. Record bikes, riders, batteries, trips and maintenance jobs in a 3NF schema.
2. Score battery health with a PL/SQL function.
3. List bikes that are overdue for service with a cursor.
4. Block unsafe actions (assigning a critical battery, double booking a bike) with triggers.
5. Audit every change to a bike.

## Phase I – Business Process Modeling
- **Process:** service check and battery swap of an e-moto at the cooperative garage, plus the daily overdue report for the manager.
- **Actors:** rider, mechanic, cooperative manager, the EbikeCare system (Oracle).
- **Modeling tool:** diagrams.net (draw.io), BPMN with swimlanes.
- **Published diagram (public draw.io viewer, no login):** [open the BPMN](https://viewer.diagrams.net/?tags=%7B%7D&lightbox=1&highlight=0000ff&edit=_blank&layers=1&nav=1&title=EbikeCare_BPMN.drawio#Uhttps%3A%2F%2Fraw.githubusercontent.com%2FAxello47%2Faxel_29273_ebikeCare%2Fmain%2Fdocs%2Fbusiness_process%2FEbikeCare_BPMN.drawio)
- **Editable source:** [docs/business_process/EbikeCare_BPMN.drawio](docs/business_process/EbikeCare_BPMN.drawio), picture: [business_process_diagram.png](docs/business_process/business_process_diagram.png)
- **Explanation:** [docs/business_process/business_process_explanation.pdf](docs/business_process/business_process_explanation.pdf)
- **Diagram PDF:** [docs/business_process/business_process_diagram.pdf](docs/business_process/business_process_diagram.pdf)

## Phase II – Data and logical design
- Raw data: `data/raw/ev_battery_health_telemetry.csv` (Hugging Face, CC0, 4,500 records), described with quality counts in [data/dataset_card.md](data/dataset_card.md).
- Normalization UNF → 1NF → 2NF → 3NF with real rows and the field mapping: [docs/design/normalization.md](docs/design/normalization.md)
- Logical ERD: [docs/design/erd_logical.png](docs/design/erd_logical.png) (source: `docs/design/EbikeCare_ERD.drawio`, page 1)
- Data dictionary: [docs/design/data_dictionary.md](docs/design/data_dictionary.md)

## Phase III – PDB creation
| Script | What it does |
|---|---|
| `database/setup/01_create_pdb.sql` | creates and opens `wed_29273_axel_ebikecare_db`, saves its state, EM Express on port 5573 |
| `database/setup/02_create_user.sql` | `axel_admin` with the DBA role |
| `database/setup/03_tablespaces.sql` | `ebikecare_data` 100M/1G, `ebikecare_idx` 50M/500M, `ebikecare_temp` 50M/500M, user defaults and quotas |
| `database/setup/04_archive_log.sql` | checks the mode, explains why it is a CDB setting, turns ARCHIVELOG on (local install) |
| `database/setup/05_verify.sql` | PDB open, user tablespaces, sizes, autoextend, archive log mode |

Evidence: `screenshots/02_verify_pdb_user_tablespaces.png`, `screenshots/12_em_express_home.png`, `screenshots/13_em_express_tablespaces.png`.

> **Note on the datafile folder:** the PDB was renamed from `ax_pdb_29273` to `wed_29273_axel_ebikecare_db` after creation (`ALTER PLUGGABLE DATABASE ... RENAME GLOBAL_NAME`). Oracle renames the PDB but not its datafile directory, so EM Express (screenshot 13) still lists the tablespace files under `.../ORADATA/XE/AX_PDB_29273/`. This is cosmetic: the PDB name, service name, connections and scripts all use `wed_29273_axel_ebikecare_db`.

## Phase IV – Tables, data loading and validation
- Final ERD: [docs/design/erd.png](docs/design/erd.png) (source: `docs/design/EbikeCare_ERD.drawio`, page 2)
- DDL: `database/ddl/01_create_tables.sql`, `02_constraints.sql`, `03_indexes.sql`, `04_views.sql`
- Load: `database/dml/05_staging_load.sql` (+ `05_staging.ctl`, SQL*Loader), `06_clean.sql`, `07_load_tables.sql`
- Tests: `database/tests/08_constraint_tests.sql`, `09_cascade_tests.sql`, `10_validation.sql`
- Queries: `queries/01_joins.sql`, `02_group_by.sql`, `03_subqueries.sql`, `04_views.sql`

| Table | Rows |
|---|---|
| battery | 302 (300 from the dataset + 2 worn demo batteries) |
| bike | 250 |
| rider | 100 |
| trip_log | 300 |
| maintenance_job | 60+ |
| inspection | 83 |

## PL/SQL
- `database/plsql/03_triggers.sql`: `trg_bike_battery_check` (blocks a battery under 20% health, ORA-20001), `trg_trip_no_overlap` (blocks double booking, ORA-20004), `trg_bike_audit` (writes every bike change to `audit_log`).
- `database/plsql/04_ebike_pkg.sql`: package `ebike_pkg` with functions `battery_health_score`, `next_service_due`, procedures `log_service` (savepoint, commit, rollback), `assign_battery`, `record_trip`, and `list_overdue` (explicit cursor). Named exceptions -20002 unknown bike, -20003 invalid mileage, -20005 unknown battery.

## Screenshots
All in `screenshots/`, each one shows the PDB name and the date:
01 tables and constraints, 02 PDB/user/tablespaces, 03 package and triggers, 04a cursor, 04b functions and log_service, 05 exceptions, 06 triggers and audit, 07 data load, 08 views, 09 constraint tests, 10 cascade tests, 11 index plan, 12–13 EM Express, 14 validation, 15–18 queries.

## Innovation
User interface: a Flask web app on this database (map of Kigali with the bikes, fleet, analytics, audit log). Business rules stay in PL/SQL; the app calls `ebike_pkg`.
- Code: https://github.com/Axello47/e-bikerwanda
- Live snapshot: https://e-bikerwanda.vercel.app
- Summary and screenshots: [innovation/](innovation/)

## Presentation
`docs/presentation/EbikeCare_Presentation.pptx`

## Repository structure
```
database/setup/      PDB, user, tablespaces, archive log, verify
database/ddl/        tables, constraints, indexes, views
database/dml/        staging load, cleaning, inserts
database/plsql/      triggers and ebike_pkg
database/tests/      constraint, cascade and validation tests (+ proof/ scripts for the screenshots)
queries/             joins, GROUP BY, subqueries, views
data/                raw dataset and dataset card
docs/business_process/  Phase I diagram and explanation
docs/design/         normalization, ERD, data dictionary
docs/research/       research log
docs/proposal/       2-page proposal
docs/presentation/   slides
innovation/          web app summary and screenshots
screenshots/         proof screenshots
```

## References
See [docs/research/research_log.md](docs/research/research_log.md).
