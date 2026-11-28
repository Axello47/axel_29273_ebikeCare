# EbikeCare: Progress Update (2026-11-28)

Axel Shema, ID 29273, INSY 8311, Group C (Wednesday). This file records what is **done**, with proof screenshots. Next session (Opus) should read this first.

## What is done

### Oracle (project PDB `wed_29273_axel_ebikecare_db`, user `axel_admin`)
| Item | Status | Script |
|---|---|---|
| User axel_admin with DBA role | done | `database/setup/02_create_user.sql` |
| Tablespaces ebikecare_data (100M), ebikecare_idx (50M), ebikecare_temp (50M), autoextend, set as user defaults | done | `database/setup/03_tablespaces.sql` |
| 10 tables with named constraints (pk_, fk_, uq_, ck_), all ENABLED and VALIDATED; CASCADE, SET NULL and NO ACTION rules | done | `database/ddl/01_create_tables.sql` |
| 10 indexes in the index tablespace (every FK + 1 composite on trip_log) | done | same |
| 3 views: vw_bike_report (join), vw_coop_summary (GROUP BY), vw_battery_read (WITH READ ONLY) | done | `database/ddl/04_views.sql` |
| Real data: dataset CSV into staging table `stg_ev` with SQL*Loader (4,500 rows) | done | `database/dml/05_staging_load.sql`, `05_staging.ctl` |
| Cleaning: trim, upper case, text to number, duplicate and blank check (all counts were 0), result in `stg_ev_clean` (4,500 rows) | done | `database/dml/06_clean.sql` |
| Load into tables, parents first: 300 batteries, 250 bikes, 100 riders, 300 trips, 62 services, 31 parts, 83 inspections | done | `database/dml/07_load_tables.sql` |
| 3 triggers: block critical battery (-20001), block double booking (-20004), audit bike changes | done | `database/plsql/03_triggers.sql` |
| Package `ebike_pkg`: battery_health_score, next_service_due, log_service (savepoint, commit), assign_battery, record_trip, list_overdue(p_max) with cursor | done | `database/plsql/04_ebike_pkg.sql` |
| Exceptions: unknown bike (-20002), invalid mileage (-20003), unknown battery (-20005) | done | in the package |
| Proof scripts used for the screenshots | done | `database/tests/proof/p*.sql`, plus `database/tests/05_tests.sql` |

### Data
- Raw file untouched: `data/raw/ev_battery_health_telemetry.csv` (Hugging Face, CC0, 4,500 rows). Card with quality counts: `data/dataset_card.md`.
- Mapping used: vehicle_id to battery.serial_no; nominal capacity divided by 20 (car pack to e-moto size); SoH to health_pct; cycles to cycles; chemistry and resistance kept; odometer to bike.mileage_km. Riders, coops, trips, services are made up (no personal data). Only the first 300 of 4,500 records went into BATTERY.
- Sample data from the first prototype was deleted and ids restarted at 1 when the real data was loaded.

### Proof screenshots (cmd window only, in `screenshots/`)
| File | Shows |
|---|---|
| `01_tables_constraints.png` | 10 tables, constraints ENABLED/VALIDATED, indexes, PDB name and date |
| `02_verify_pdb_user_tablespaces.png` | 05_verify.sql: PDB open, axel_admin defaults, tablespace sizes/autoextend/max, ARCHIVELOG, EM port 5573 |
| `03_package_triggers_rowcounts.png` | package, body, triggers and views VALID, row counts per table |
| `04a_cursor_overdue.png` | cursor loop listing overdue bikes and the total |
| `04b_functions_log_service.png` | functions, log_service before and after |
| `05_exceptions.png` | the exception messages |
| `06_triggers_audit.png` | critical battery blocked, double booking blocked, audit_log row |
| `07_data_load.png` | staging 4,500 rows, clean rows, battery chemistry counts, orphan checks (0), constraints validated |
| `08_views.png` | the 3 views and the read-only view rejecting an update (ORA-42399) |
| `09_constraint_tests.png` | PK, UNIQUE, NOT NULL, FK and CHECK violations rejected with Oracle errors, DEFAULT values shown, rolled back |
| `10_delete_rule_tests.png` | CASCADE (bike 12 children deleted), SET NULL (battery 20 deleted, bike 20 empty battery), NO ACTION (coop delete refused), all rolled back |
| `11_index_plan.png` | execution plan before (TABLE ACCESS FULL) and after (INDEX RANGE SCAN) creating idx_bike_mileage_km |
| `12_em_express_home.png` | EM Express home, logged in as axel_admin, container XE / WED_29273_AXEL_EBIKECARE_DB (21.3) |
| `13_em_express_tablespaces.png` | EM Express Tablespace page: EBIKECARE_DATA 100 MB, EBIKECARE_IDX 50 MB, EBIKECARE_TEMP 50 MB, autoextend on |

### Research (in `docs/research/`)
- `research_log.md`: 8 sources found and read with Firecrawl via Composio (2 papers, 3 Rwanda articles, Geotab as existing system, the dataset, Oracle trigger docs), each with key finding and gap. All 8 sources checked on their pages; source 2 is the Wang et al. (2025) review (the first candidate could only be partly read and was replaced).

### Proposal (in `docs/proposal/`)
- `EbikeCare_Phase0_Proposal.docx` (+ PDF copy): 2 pages, Times New Roman 12 pt, headings 13-16 bold, 1.15 spacing, justified, APA references from the research log. Plain casual wording on purpose (no AI-sounding phrases). The claim "since January 2025 only electric motorbikes are registered for public transport" from the first handoff was left out because no source read so far confirms it.

### Innovation app (own repo `GitHub\e-bikerwanda`, github.com/Axello47/e-bikerwanda; this repo keeps `innovation/README.md` + screenshots)
- Flask + python-oracledb web app on the live database: Map (real OpenStreetMap Kigali roads, bikes colored by battery health, moving along roads), Fleet table, Analytics (SVG charts), Activity (audit log, recent services, live output of the `list_overdue` cursor). Bike panel logs services and swaps batteries through `ebike_pkg`; Oracle errors (ORA-20001 trigger, ORA-20003 mileage) are shown to the user.
- Start with `run.bat` (asks for the axel_admin password), open http://127.0.0.1:5050.
- Data changes for the app: bike lat/lon moved onto real roads (`tools/snap_bikes.py`); two demo batteries `DEPOT-WORN-01/02` (14.5% and 17.8%) added so the critical-battery trigger can be shown live.
- Design context in `PRODUCT.md` (impeccable). The design-taste-frontend skill is manual-only; Axel has to run it himself if wanted.
- Motion (`static/js/motion.js`): GSAP page transitions by rail direction, sliding nav pill, charts drawing in, count-up figures, drawer content cascade; Lenis smooth scroll on Fleet, Analytics, Activity and the drawer (not the map). Reduced motion falls back to a fade.
- Online copy: read-only snapshot (`tools/export_static.py` builds `dist/`), Vercel project `e-bikerwanda` connected to the GitHub repo, https://e-bikerwanda.vercel.app. Every push redeploys. Forms say "live demo only".

### Docs (in `docs/design/`)
- `normalization.md`: UNF to 1NF, 2NF, 3NF with real rows, plus raw field to column mapping and type conversions.
- `data_dictionary.md`: every column with type, null, constraint and why; referential actions table; foreign key decision table; index and view justification.
- `database/ddl/03_indexes.sql`: extra indexes (mileage, function-based on serial_no).

### ERD and presentation
- `docs/design/EbikeCare_ERD.drawio`: page 1 Logical ERD (Phase II), page 2 Physical ERD (Phase IV) with types, constraints and delete rules. Built by `docs/design/build_erd.py` from the DDL; `erd_link.txt` opens it straight in draw.io.
- `docs/presentation/EbikeCare_Presentation.pptx`: 20 slides, Morph transitions, real code per class topic, speaker notes. Built by `docs/presentation/build_deck.py`.

## Not done yet
- Phase I process diagram (Axel, draw.io). Export ERD pages to PNG from draw.io if the report needs images.
- Emails to the instructor (Axel).

## Things to know
- Battery table got two extra columns (chemistry, resistance_mohm) after the first version; `01_create_tables.sql` already includes them, the live table was altered.
- Oracle XE listener bug: `local_listener=LISTENER_XE` has no tnsnames.ora entry, so the XE service stops registering after a restart. Temporary fix: as SYS, `alter system register;`. Permanent fix: add a tnsnames.ora entry for LISTENER_XE.
- Other PDBs on the server (do not touch): XEPDB1, AX_TO_DELETE_PDB_29273. Other users in wed_29273_axel_ebikecare_db: AXEL_PLSQLAUCA_29273, AX_ASSIGN4_29273, PLSQL_USER.
- SQL files must be saved ASCII or UTF-8 without BOM when piped through PowerShell, or the first line is ignored.
- Connect: `sqlplus axel_admin/<password>@localhost:1521/wed_29273_axel_ebikecare_db`. The SYS password is private and not stored anywhere.
- Proof screenshots were taken with a PowerShell script that opens a cmd window per proof SQL file and captures that window only; the password is not shown on screen. Running the proofs changes data a little (log_service adds a job to bike 5 and an audit row).

## Working rules (from Axel)
- Talks over Discord; terminal text does not reach him. Reply with the Discord tool, keep replies short.
- Code like a student wrote it: short, working, beginner level, only what the lectures cover, few plain comments, no explaining-to-the-lecturer comments.
- Brave, Axello profile (`--profile-directory="Default"`), never Chrome; new tab, not new window.
- He does emails, GitHub push, draw.io Phase I diagram, screenshots he is asked for, and the defence.
- Screenshots: capture only the needed window; do not view them unless asked (tokens).
- Mouse control is a PowerShell helper (no native computer use). Check which window has focus before typing.
- Lecture PDFs: `C:\Users\macax\Downloads\PLSQL_Lectures\`. Lectures used: 05, 06, 07, 08, 09, 10, 12. Skip 13.
- Design direction: dark, cinematic, liquid-glass look, Kigali at night, neon green/amber accent, callouts showing where PL/SQL runs; map from OpenStreetMap roads with animated e-bike dots. Quality or lean track still to be chosen.

