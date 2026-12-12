-- Name: Axel Shema | ID: 29273 | Group: C (Wednesday) | Project: EbikeCare
set linesize 110 pagesize 40 serveroutput on
set echo on
prompt ==== EbikeCare | Axel Shema 29273 | 09_cascade_tests: delete rules (CASCADE, SET NULL, NO ACTION)
show user
select sys_context('userenv','con_name') as pdb, to_char(sysdate,'YYYY-MM-DD HH24:MI') as now from dual;
set feedback off
prompt --- CASCADE: delete bike 12, its trips, services and inspections go too
select (select count(*) from trip_log where bike_id = 12) as trips, (select count(*) from maintenance_job where bike_id = 12) as jobs, (select count(*) from inspection where bike_id = 12) as insp from dual;
delete from bike where bike_id = 12;
select (select count(*) from trip_log where bike_id = 12) as trips, (select count(*) from maintenance_job where bike_id = 12) as jobs, (select count(*) from inspection where bike_id = 12) as insp from dual;
rollback;
prompt --- SET NULL: delete battery 20, bike 20 stays with an empty battery
select bike_id, battery_id from bike where bike_id = 20;
delete from battery where battery_id = 20;
select bike_id, battery_id from bike where bike_id = 20;
rollback;
prompt --- NO ACTION: delete a cooperative that still has bikes
begin delete from cooperative where coop_id = 1; exception when others then dbms_output.put_line(sqlerrm); end;
/
rollback;
