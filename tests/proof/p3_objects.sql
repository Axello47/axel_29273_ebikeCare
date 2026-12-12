-- Name: Axel Shema | ID: 29273 | Group: C (Wednesday) | Project: EbikeCare
set linesize 110 pagesize 40 serveroutput on
set echo on
prompt ==== EbikeCare | Axel Shema 29273 | proof 3: package, triggers and row counts
show user
select sys_context('userenv','con_name') as pdb, to_char(sysdate,'YYYY-MM-DD HH24:MI') as now from dual;
column object_name format a26
select object_name, object_type, status from user_objects where object_type in ('PACKAGE','PACKAGE BODY','TRIGGER','VIEW') order by 2, 1;
select 'COOPERATIVE' as tbl, count(*) as total from cooperative union all select 'RIDER', count(*) from rider union all select 'BATTERY', count(*) from battery union all select 'BIKE', count(*) from bike union all select 'TRIP_LOG', count(*) from trip_log union all select 'MAINTENANCE_JOB', count(*) from maintenance_job union all select 'INSPECTION', count(*) from inspection;
