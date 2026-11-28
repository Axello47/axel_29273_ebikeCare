-- Name: Axel Shema | ID: 29273 | Group: C (Wednesday) | Project: EbikeCare
-- small sample data, just enough to test the prototype

insert into cooperative (coop_name, district) values ('Kigali Moto Coop', 'Gasabo');
insert into cooperative (coop_name, district) values ('Nyarugenge Riders', 'Nyarugenge');
insert into cooperative (coop_name, district) values ('Kicukiro Green Moto', 'Kicukiro');

insert into service_type (type_name, interval_km) values ('Basic check', 1000);
insert into service_type (type_name, interval_km) values ('Brake service', 2500);
insert into service_type (type_name, interval_km) values ('Motor service', 5000);

-- 20 riders, 20 batteries, 20 bikes
begin
  for i in 1..20 loop
    insert into rider (coop_id, full_name, phone)
    values (mod(i, 3) + 1, 'Rider ' || i, '07880000' || lpad(i, 2, '0'));

    insert into battery (serial_no, capacity_kwh, cycles, health_pct)
    values ('BAT-' || lpad(i, 4, '0'), 3.5, i * 40, 100 - i * 4);

    insert into bike (plate_no, coop_id, mileage_km, last_service_km, lat, lon)
    values ('RE' || lpad(i, 3, '0') || 'A', mod(i, 3) + 1, i * 300, i * 150,
            -1.95 + dbms_random.value(-0.03, 0.03),
            30.06 + dbms_random.value(-0.04, 0.04));
  end loop;
end;
/

-- give the first 10 bikes a battery (battery 1..10, healthy ones)
update bike set battery_id = bike_id where bike_id <= 10;
update battery set status = 'IN_USE' where battery_id <= 10;

-- a few trips
begin
  for i in 1..10 loop
    insert into trip_log (bike_id, rider_id, start_time, end_time, distance_km)
    values (i, i, sysdate - 2, sysdate - 2 + 1/24, 8 + i);
  end loop;
end;
/

commit;
