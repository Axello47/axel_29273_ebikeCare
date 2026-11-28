# Innovation: EbikeCare web app

The user interface for this database lives in its own repo:
https://github.com/Axello47/e-bikerwanda

Live (read-only snapshot): https://e-bikerwanda.vercel.app

It runs on top of `wed_29273_axel_ebikecare_db` with Flask and python-oracledb. The app does not hold business rules; it calls the PL/SQL in this repo:

| Screen | PL/SQL it uses |
|---|---|
| Map of Kigali, bikes colored by battery health | `ebike_pkg.next_service_due`, `ebike_pkg.battery_health_score` |
| Bike panel: log a service, swap a battery | `ebike_pkg.log_service`, `ebike_pkg.assign_battery`, triggers `trg_bike_battery_check` and `trg_bike_audit` |
| Fleet table | same functions |
| Analytics | view `vw_coop_summary` |
| Activity: audit log, overdue bikes | `trg_bike_audit`, cursor in `ebike_pkg.list_overdue` |

Oracle errors show up in the app as they are, for example ORA-20001 when a worn battery is swapped in and ORA-20003 when the odometer goes backwards (`screenshots/03_trigger_blocks_battery.png`).

The online copy is a snapshot, so its forms are read-only. The live version with working forms runs locally against Oracle.

Screenshots are in `screenshots/`.
