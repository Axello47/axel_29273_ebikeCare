-- Name: Axel Shema | ID: 29273 | Group: C (Wednesday) | Project: EbikeCare
-- run as axel_admin in wed_29273_axel_ebikecare_db
set linesize 118 pagesize 100 feedback off newpage none
set echo on
prompt ==== EbikeCare | Axel Shema 29273 | queries 01: joins
show user
select sys_context('userenv','con_name') as pdb, to_char(sysdate,'YYYY-MM-DD HH24:MI') as now from dual;
column plate_no format a8
column coop_name format a22
column type_name format a18
column full_name format a20

-- bike with its cooperative and battery (inner + left join)
select b.plate_no, c.coop_name, t.serial_no, t.health_pct
from bike b
join cooperative c on c.coop_id = b.coop_id
left join battery t on t.battery_id = b.battery_id
where b.bike_id <= 5
order by b.bike_id;

-- last services with the service type (3 tables)
select b.plate_no, s.type_name, m.mileage_at_service, to_char(m.job_date, 'YYYY-MM-DD') as job_date
from maintenance_job m
join bike b on b.bike_id = m.bike_id
join service_type s on s.type_id = m.type_id
order by m.job_id desc
fetch first 5 rows only;

-- trips with rider and bike
select r.full_name, b.plate_no, t.distance_km
from trip_log t
join rider r on r.rider_id = t.rider_id
join bike b on b.bike_id = t.bike_id
order by t.distance_km desc
fetch first 5 rows only;
