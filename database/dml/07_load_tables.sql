-- Name: Axel Shema | ID: 29273 | Group: C (Wednesday) | Project: EbikeCare
-- move the clean data into the real tables, parents first

-- remove the old sample data, children first
delete from audit_log;
delete from part_used;
delete from maintenance_job;
delete from inspection;
delete from trip_log;
delete from bike;
delete from battery;
delete from rider;

-- restart the ids so they begin at 1 again
alter table audit_log modify log_id generated always as identity (restart start with 1);
alter table part_used modify part_id generated always as identity (restart start with 1);
alter table maintenance_job modify job_id generated always as identity (restart start with 1);
alter table inspection modify insp_id generated always as identity (restart start with 1);
alter table trip_log modify trip_id generated always as identity (restart start with 1);
alter table bike modify bike_id generated always as identity (restart start with 1);
alter table battery modify battery_id generated always as identity (restart start with 1);
alter table rider modify rider_id generated always as identity (restart start with 1);

-- 300 batteries from the dataset (car packs divided by 20 to get e-moto size)
insert into battery (serial_no, capacity_kwh, cycles, health_pct, chemistry, resistance_mohm)
select vehicle_id, round(capacity_kwh / 20, 2), round(cycles), health_pct, chemistry, resistance_mohm
from (select * from stg_ev_clean order by vehicle_id)
where rownum <= 300;

-- 100 riders (made up, no real people)
begin
  for i in 1..100 loop
    insert into rider (coop_id, full_name, phone)
    values (mod(i, 3) + 1, 'Rider ' || i, '0788' || lpad(i, 6, '0'));
  end loop;
end;
/

-- 250 bikes, each takes one of the batteries, odometer comes from the dataset
insert into bike (plate_no, coop_id, battery_id, mileage_km, last_service_km, lat, lon)
select 'RW' || lpad(b.battery_id, 3, '0') || 'E',
       mod(b.battery_id, 3) + 1,
       b.battery_id,
       c.odometer_km,
       greatest(0, c.odometer_km - mod(b.battery_id * 137, 1500)),
       round(-1.95 + dbms_random.value(-0.03, 0.03), 6),
       round(30.06 + dbms_random.value(-0.04, 0.04), 6)
from battery b join stg_ev_clean c on c.vehicle_id = b.serial_no
where b.battery_id <= 250;

update battery set status = 'IN_USE' where battery_id <= 250;

-- 300 trips (one bike per day so no overlap)
begin
  for i in 1..300 loop
    insert into trip_log (bike_id, rider_id, start_time, end_time, distance_km)
    values (mod(i - 1, 250) + 1, mod(i, 100) + 1,
            trunc(sysdate) - trunc((i - 1) / 250) - 1 + 8/24,
            trunc(sysdate) - trunc((i - 1) / 250) - 1 + 9/24,
            3 + mod(i * 7, 22));
  end loop;
end;
/

-- some past services, parts and inspections
insert into maintenance_job (bike_id, type_id, mileage_at_service, notes)
select bike_id, mod(bike_id, 3) + 1, last_service_km, 'routine service'
from bike where mod(bike_id, 4) = 0;

insert into part_used (job_id, part_name, qty)
select job_id, 'Brake pads', 2 from maintenance_job where mod(job_id, 2) = 0;

insert into inspection (bike_id, brake_ok, tyre_ok, battery_ok)
select bike_id, 'Y', case when mod(bike_id, 7) = 0 then 'N' else 'Y' end, 'Y'
from bike where mod(bike_id, 3) = 0;

commit;
