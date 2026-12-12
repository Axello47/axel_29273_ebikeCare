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
- Tests: `tests/08_constraint_tests.sql`, `09_cascade_tests.sql`, `10_validation.sql`
- Queries: `queries/01_joins.sql`, `02_group_by.sql`, `03_subqueries.sql`, `04_views.sql`

| Table | Rows |
|---|---|
| battery | 302 (300 from the dataset + 2 worn demo batteries) |
| bike | 250 |
| rider | 100 |
| trip_log | 300 |
| maintenance_job | 60+ |
| inspection | 83 |

## How to run
Run from the repository root. SQL*Plus asks for the passwords; none are stored here.

1. As SYSDBA: `database/setup/01_create_pdb.sql`, `02_create_user.sql`, `03_tablespaces.sql`, `04_archive_log.sql`, `05_verify.sql`
2. As `axel_admin` (`sqlplus axel_admin/<your_password>@localhost:1521/wed_29273_axel_ebikecare_db`): `database/ddl/01` to `04`
3. Load: `database/dml/05_staging_load.sql`, `06_clean.sql`, `07_load_tables.sql`
4. Logic: `plsql/triggers/00_business_triggers.sql`, `plsql/packages/ebike_pkg.sql`, `plsql/procedures/find_bike.sql`
5. Tests of the data: `tests/05_tests.sql`, `08`, `09`, `10` (run these **before** step 6, or on a weekend)
6. Day rule: `plsql/triggers/01_holidays_audit.sql`, `plsql/functions/02_day_rules.sql`, `plsql/triggers/03_day_triggers.sql`
7. As SYSDBA: `database/setup/06_limited_user.sql`
8. `tests/06_day_rule_tests.sql`, `07_security_tests.sql`, then as `ebike_viewer`: `08_access_tests.sql`

## PL/SQL, triggers and security
- Package `ebike_pkg`: functions `battery_health_score`, `next_service_due`; procedures `log_service`, `assign_battery`, `record_trip`, `list_overdue` (cursor).
- Window functions: `plsql/analytics/window_functions.sql` (RANK, running SUM, LAG, share of fleet).
- Triggers: critical battery (ORA-20001), double booking (ORA-20004), bike audit.
- Day rule: changes to `bike`, `trip_log` and `maintenance_job` are denied on weekdays and holidays (ORA-20010); two simple triggers and one compound trigger.
- Audit log: user, date and time, table, operation, result (ALLOWED or DENIED). Queries in `queries/05_audit_log.sql`.
- Access control (`ebike_viewer`, read only on bikes) and bind variables against SQL injection (`find_bike`).
- Trace: `trace/` holds the TKPROF output of two transactions. Report: [docs/phase6_report.pdf](docs/phase6_report.pdf)

## Screenshots
In `screenshots/`, showing the PDB name: 01-18 tables, storage, code, data load, constraint and query tests, EM Express; 19 day rule tests, 20 SQL injection, 21 access control.

## Innovation
User interface: a Flask web app on this database (map, fleet, analytics, audit log). The app calls `ebike_pkg`, so the triggers apply to it too.
- Code: https://github.com/Axello47/e-bikerwanda
- Live snapshot: https://e-bikerwanda.vercel.app
- Details: [innovation/](innovation/)

## Data pipeline
![Data pipeline](docs/pipeline/data_pipeline.png)

## Challenges
- The dataset is generic EV data with different column names than its page lists; values were checked, scaled and cleaned in staging tables.
- The PDB had to be renamed to follow the naming rule; the datafile folder kept the old name.
- The double booking trigger reads its own table, so multi-row inserts raise ORA-04091.
- A denied change is cancelled, so the audit row is written in an autonomous transaction.

## Future work
- Make the overlap trigger compound, so bulk loads work.
- Replace the per-bike loop in `list_overdue` with one query (see the TKPROF comparison).
- Give the web app its own low-privilege user.
- Run the overdue report every morning with DBMS_SCHEDULER.

## References
- Parimala, C. H., Varma, P. S., Singh, C. P. B., & Karthick, A. (2026). Integrated predictive-maintenance framework for EV batteries using short-horizon SoH forecasting, degradation warning, and acceleration risk detection. *World Electric Vehicle Journal, 17*(6), 286. https://doi.org/10.3390/wevj17060286
- Wang, Y., Guo, S., Cui, Y., Deng, L., Zhao, L., Li, J., & Wang, Z. (2025). A comprehensive review of machine learning-based state of health estimation for lithium-ion batteries: Data, features, algorithms, and future challenges. *Renewable and Sustainable Energy Reviews, 224*, 116125. https://doi.org/10.1016/j.rser.2025.116125
- Kalisa, E., Sudmant, A., Vasquez Ellis, L., Ujeneza, Y., & Ruberambuga, R. (2023, October 1). Electric mobility in Kigali: Building a city-wide clean transport network. International Growth Centre. https://www.theigc.org/blogs/electric-mobility-kigali
- Nkurunziza, M. (2026, April 27). What drivers should know before choosing electric. The New Times. https://www.newtimes.co.rw/article/35187/news/rwanda/what-drivers-should-know-before-choosing-electric/amp
- Nyandwi, C. (2025, December 31). Rwanda: What will it take to convert 120,000 motorcycles into electric models? allAfrica. https://allafrica.com/stories/202512310440.html
- Geotab. (n.d.). EV fleet management solutions. https://www.geotab.com/fleet-management-solutions/electric-vehicles/
- Gupta, J. (2026). EV battery state-of-health (SoH) telemetry [Data set]. Hugging Face. https://huggingface.co/datasets/Jayan12321/ev-battery-health-telemetry
- Oracle. (2024). PL/SQL triggers. In *Database PL/SQL language reference* (Release 21, F31827-07). Oracle Help Center. https://docs.oracle.com/en/database/oracle/oracle-database/21/lnpls/plsql-triggers.html

Full notes: [docs/research/research_log.md](docs/research/research_log.md).
