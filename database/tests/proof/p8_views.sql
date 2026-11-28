-- Name: Axel Shema | ID: 29273 | Group: C (Wednesday) | Project: EbikeCare
set linesize 110 pagesize 40 serveroutput on
set echo on
prompt ==== EbikeCare | Axel Shema 29273 | proof 8: views
show user
select sys_context('userenv','con_name') as pdb, to_char(sysdate,'YYYY-MM-DD HH24:MI') as now from dual;
column coop_name format a22
column plate_no format a9
column serial_no format a14
set linesize 100
select * from vw_coop_summary;
select * from vw_bike_report where rownum <= 3;
select battery_id, serial_no, health_pct from vw_battery_read where rownum <= 3;
begin update vw_battery_read set health_pct = 1 where battery_id = 1; exception when others then dbms_output.put_line('read only view -> ' || sqlerrm); end;
/
