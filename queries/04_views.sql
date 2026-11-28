-- Name: Axel Shema | ID: 29273 | Group: C (Wednesday) | Project: EbikeCare
-- run as axel_admin in wed_29273_axel_ebikecare_db
set linesize 118 pagesize 100 feedback off newpage none
set echo on
prompt ==== EbikeCare | Axel Shema 29273 | queries 04: views
show user
select sys_context('userenv','con_name') as pdb, to_char(sysdate,'YYYY-MM-DD HH24:MI') as now from dual;
column plate_no format a8
column coop_name format a22
column serial_no format a14

-- reporting view (joins)
select plate_no, coop_name, mileage_km, km_since_service, chemistry, health_pct
from vw_bike_report where bike_id <= 5 order by bike_id;

-- summary view (group by)
select * from vw_coop_summary order by coop_name;

-- read only view, and an update through it is refused
select battery_id, serial_no, chemistry, health_pct from vw_battery_read where battery_id <= 3;
update vw_battery_read set health_pct = 50 where battery_id = 1;
