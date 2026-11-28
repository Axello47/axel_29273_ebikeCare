-- Name: Axel Shema | ID: 29273 | Group: C (Wednesday) | Project: EbikeCare

-- reporting view: bike with its coop and battery on one line
create or replace view vw_bike_report as
select b.bike_id, b.plate_no, c.coop_name, b.mileage_km,
       b.mileage_km - b.last_service_km as km_since_service,
       bt.chemistry, bt.health_pct
from bike b
join cooperative c on c.coop_id = b.coop_id
left join battery bt on bt.battery_id = b.battery_id;

-- summary view: totals per cooperative
create or replace view vw_coop_summary as
select c.coop_name,
       count(b.bike_id) as bikes,
       round(avg(bt.health_pct), 1) as avg_health,
       sum(case when b.mileage_km - b.last_service_km >= 1000 then 1 else 0 end) as overdue_bikes
from cooperative c
left join bike b on b.coop_id = c.coop_id
left join battery bt on bt.battery_id = b.battery_id
group by c.coop_name;

-- read only view, nobody can change battery data through it
create or replace view vw_battery_read as
select battery_id, serial_no, chemistry, cycles, health_pct, status
from battery
with read only;
