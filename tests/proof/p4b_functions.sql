-- Name: Axel Shema | ID: 29273 | Group: C (Wednesday) | Project: EbikeCare
set linesize 110 pagesize 40 serveroutput on
set echo on
prompt ==== EbikeCare | Axel Shema 29273 | proof 4b: functions and log_service
show user
select sys_context('userenv','con_name') as pdb, to_char(sysdate,'YYYY-MM-DD HH24:MI') as now from dual;
column notes format a20
column m new_value m
select ebike_pkg.battery_health_score(5) as health, ebike_pkg.next_service_due(7) as km_left_bike7 from dual;
select bike_id, mileage_km, last_service_km from bike where bike_id = 5;
select mileage_km + 50 as m from bike where bike_id = 5;
exec ebike_pkg.log_service(5, 2, &m, 'brake service')
select bike_id, mileage_km, last_service_km from bike where bike_id = 5;
select job_id, bike_id, mileage_at_service, notes from maintenance_job order by job_id desc fetch first 2 rows only;
