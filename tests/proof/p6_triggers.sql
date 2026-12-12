-- Name: Axel Shema | ID: 29273 | Group: C (Wednesday) | Project: EbikeCare
set linesize 110 pagesize 40 serveroutput on
set echo on
prompt ==== EbikeCare | Axel Shema 29273 | proof 6: triggers and audit log
show user
select sys_context('userenv','con_name') as pdb, to_char(sysdate,'YYYY-MM-DD HH24:MI') as now from dual;
update battery set health_pct = 10 where battery_id = 16;
begin ebike_pkg.assign_battery(16, 16); exception when others then dbms_output.put_line('critical battery -> ' || sqlerrm); end;
/
declare s date; e date;
begin
  select start_time, end_time into s, e from trip_log where bike_id = 1 and rownum = 1;
  ebike_pkg.record_trip(1, 1, s, e, 5);
exception when others then dbms_output.put_line('double booking   -> ' || sqlerrm);
end;
/
column action format a8
column old_value format a34
column new_value format a34
select log_id, action, old_value, new_value from audit_log order by log_id desc fetch first 5 rows only;
