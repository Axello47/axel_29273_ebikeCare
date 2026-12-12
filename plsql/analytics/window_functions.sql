-- Name: Axel Shema | ID: 29273 | Group: C (Wednesday) | Project: EbikeCare
-- window function analyses

-- 1. rank batteries by health inside each chemistry
select chemistry, serial_no, health_pct,
       rank() over (partition by chemistry order by health_pct) as worst_rank
from battery
where chemistry is not null
order by chemistry, worst_rank
fetch first 15 rows only;

-- 2. running distance per bike, and the gap from the previous trip
select bike_id, start_time, distance_km,
       sum(distance_km) over (partition by bike_id order by start_time) as running_km,
       round(start_time - lag(end_time) over (partition by bike_id order by start_time), 1) as days_since_last
from trip_log
order by bike_id, start_time
fetch first 15 rows only;

-- 3. each cooperative's share of the fleet
select distinct c.coop_name,
       count(*) over (partition by c.coop_id) as bikes,
       round(100 * count(*) over (partition by c.coop_id) / count(*) over (), 1) as pct_of_fleet
from bike b join cooperative c on c.coop_id = b.coop_id
order by bikes desc;
