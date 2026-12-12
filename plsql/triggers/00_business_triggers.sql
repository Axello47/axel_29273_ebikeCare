-- Name: Axel Shema | ID: 29273 | Group: C (Wednesday) | Project: EbikeCare

-- block a critical battery (health under 20%)
create or replace trigger trg_bike_battery_check
before insert or update of battery_id on bike
for each row
declare
  v_health battery.health_pct%type;
begin
  if :new.battery_id is not null then
    select health_pct into v_health from battery where battery_id = :new.battery_id;
    if v_health < 20 then
      raise_application_error(-20001, 'Battery health is critical, cannot assign it');
    end if;
  end if;
end;
/

-- block double booking of a bike
create or replace trigger trg_trip_no_overlap
before insert on trip_log
for each row
declare
  v_count number;
begin
  select count(*) into v_count from trip_log
  where bike_id = :new.bike_id
    and start_time < :new.end_time
    and end_time > :new.start_time;
  if v_count > 0 then
    raise_application_error(-20004, 'Bike is already booked for this time');
  end if;
end;
/

-- audit changes on bike
create or replace trigger trg_bike_audit
after update of mileage_km, battery_id, status on bike
for each row
begin
  insert into audit_log (table_name, action, old_value, new_value)
  values ('BIKE', 'UPDATE',
          'km=' || :old.mileage_km || ' bat=' || :old.battery_id || ' st=' || :old.status,
          'km=' || :new.mileage_km || ' bat=' || :new.battery_id || ' st=' || :new.status);
end;
/
