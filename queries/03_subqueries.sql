-- Name: Axel Shema | ID: 29273 | Group: C (Wednesday) | Project: EbikeCare
-- run as axel_admin in wed_29273_axel_ebikecare_db
set linesize 118 pagesize 100 feedback off newpage none
set echo on
prompt ==== EbikeCare | Axel Shema 29273 | queries 03: subqueries
show user
select sys_context('userenv','con_name') as pdb, to_char(sysdate,'YYYY-MM-DD HH24:MI') as now from dual;
column plate_no format a8
column full_name format a20

-- bikes whose battery is below the fleet average (subquery in WHERE)
select b.plate_no, t.health_pct
from bike b join battery t on t.battery_id = b.battery_id
where t.health_pct < (select avg(health_pct) from battery where status = 'IN_USE')
order by t.health_pct
fetch first 5 rows only;

-- bikes that were never inspected (NOT EXISTS)
select count(*) as never_inspected
from bike b
where not exists (select 1 from inspection i where i.bike_id = b.bike_id);

-- riders with more trips than the average rider (subquery in FROM and HAVING)
select r.full_name, count(*) as trips
from trip_log t join rider r on r.rider_id = t.rider_id
group by r.full_name
having count(*) > (select avg(n) from (select count(*) as n from trip_log group by rider_id))
order by trips desc
fetch first 5 rows only;
