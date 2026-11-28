-- Name: Axel Shema | ID: 29273 | Group: C (Wednesday) | Project: EbikeCare
-- run as axel_admin in wed_29273_axel_ebikecare_db
set linesize 118 pagesize 100 feedback off newpage none
set echo on
prompt ==== EbikeCare | Axel Shema 29273 | 10_validation: row counts, orphans, constraint status
show user
select sys_context('userenv','con_name') as pdb, to_char(sysdate,'YYYY-MM-DD HH24:MI') as now from dual;
set echo off

prompt --- staging vs tables (first 300 clean records became batteries, +2 worn demo batteries added by hand)
select 'stg_ev' as source, count(*) as total from stg_ev
union all select 'stg_ev_clean', count(*) from stg_ev_clean
union all select 'battery', count(*) from battery
union all select 'bike', count(*) from bike
union all select 'rider', count(*) from rider
union all select 'trip_log', count(*) from trip_log
union all select 'maintenance_job', count(*) from maintenance_job
union all select 'part_used', count(*) from part_used
union all select 'inspection', count(*) from inspection;

prompt --- every child row has its parent (all should be 0)
select 'bike -> cooperative' as fk, count(*) as orphans from bike b
  where not exists (select 1 from cooperative c where c.coop_id = b.coop_id)
union all select 'bike -> battery', count(*) from bike b
  where b.battery_id is not null and not exists (select 1 from battery t where t.battery_id = b.battery_id)
union all select 'rider -> cooperative', count(*) from rider r
  where r.coop_id is not null and not exists (select 1 from cooperative c where c.coop_id = r.coop_id)
union all select 'trip_log -> bike', count(*) from trip_log t
  where not exists (select 1 from bike b where b.bike_id = t.bike_id)
union all select 'trip_log -> rider', count(*) from trip_log t
  where not exists (select 1 from rider r where r.rider_id = t.rider_id)
union all select 'maintenance_job -> bike', count(*) from maintenance_job m
  where not exists (select 1 from bike b where b.bike_id = m.bike_id)
union all select 'part_used -> job', count(*) from part_used p
  where not exists (select 1 from maintenance_job m where m.job_id = p.job_id)
union all select 'inspection -> bike', count(*) from inspection i
  where not exists (select 1 from bike b where b.bike_id = i.bike_id);

prompt --- constraint status (everything ENABLED and VALIDATED)
select constraint_type as type, status, validated, count(*) as total
from user_constraints
where table_name in (select table_name from user_tables where table_name not like 'STG%')
group by constraint_type, status, validated order by 1;
