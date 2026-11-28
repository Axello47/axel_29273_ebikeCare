-- Name: Axel Shema | ID: 29273 | Group: C (Wednesday) | Project: EbikeCare
set linesize 110 pagesize 40 serveroutput on
set echo on
prompt ==== EbikeCare | Axel Shema 29273 | proof 7: data load, staging to tables
show user
select sys_context('userenv','con_name') as pdb, to_char(sysdate,'YYYY-MM-DD HH24:MI') as now from dual;
select count(*) as staging_rows from stg_ev;
select count(*) as clean_rows, count(distinct vehicle_id) as distinct_ids from stg_ev_clean;
select chemistry, count(*) as total from battery group by chemistry order by 1;
select count(*) as bikes_without_coop from bike b where not exists (select 1 from cooperative c where c.coop_id = b.coop_id);
select count(*) as trips_without_bike from trip_log t where not exists (select 1 from bike b where b.bike_id = t.bike_id);
select constraint_type as type, status, validated, count(*) as total from user_constraints where table_name in (select table_name from user_tables) group by constraint_type, status, validated order by 1;
