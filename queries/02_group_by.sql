-- Name: Axel Shema | ID: 29273 | Group: C (Wednesday) | Project: EbikeCare
-- run as axel_admin in wed_29273_axel_ebikecare_db
set linesize 118 pagesize 100 feedback off newpage none
set echo on
prompt ==== EbikeCare | Axel Shema 29273 | queries 02: GROUP BY
show user
select sys_context('userenv','con_name') as pdb, to_char(sysdate,'YYYY-MM-DD HH24:MI') as now from dual;
column coop_name format a22
column type_name format a18

-- bikes and average battery health per cooperative
select c.coop_name, count(b.bike_id) as bikes, round(avg(t.health_pct), 1) as avg_health
from cooperative c
join bike b on b.coop_id = c.coop_id
left join battery t on t.battery_id = b.battery_id
group by c.coop_name
order by c.coop_name;

-- batteries per chemistry, only chemistries with more than 50
select chemistry, count(*) as batteries, round(avg(cycles)) as avg_cycles
from battery
group by chemistry
having count(*) > 50
order by batteries desc;

-- services per type
select s.type_name, count(m.job_id) as jobs
from service_type s
left join maintenance_job m on m.type_id = s.type_id
group by s.type_name
order by jobs desc;
