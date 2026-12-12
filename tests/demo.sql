-- Name: Axel Shema | ID: 29273 | Group: C (Wednesday) | Project: EbikeCare
-- live defence, run as axel_admin
set serveroutput on
set lines 120
col action for a8
col table_name for a16
show con_name

-- 1. one procedure and one function (pretend it is Sunday)
exec ebike_clock.g_test_date := date '2026-12-13'
select ebike_pkg.battery_health_score(1) as health_score from dual;
-- log_service commits, so this adds a real service record (5 km after the current reading)
column km new_value km
select mileage_km + 5 as km from bike where bike_id = 1;
exec ebike_pkg.log_service(1, 1, &km, 'live demo')
select job_id, bike_id, mileage_at_service, notes from maintenance_job order by job_id desc fetch first 1 row only;

-- 2. denied action (pretend it is Monday), then the audit log
exec ebike_clock.g_test_date := date '2026-12-14'
update bike set status = 'RETIRED' where bike_id = 1;
select changed_by, to_char(changed_at,'HH24:MI:SS') at_time, table_name, action, result
from audit_log order by log_id desc fetch first 3 rows only;
exec ebike_clock.g_test_date := null
