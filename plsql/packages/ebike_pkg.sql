-- Name: Axel Shema | ID: 29273 | Group: C (Wednesday) | Project: EbikeCare

create or replace package ebike_pkg as
  function battery_health_score(p_battery_id number) return number;
  function next_service_due(p_bike_id number) return number;
  procedure log_service(p_bike_id number, p_type_id number, p_mileage number, p_notes varchar2 default null);
  procedure assign_battery(p_bike_id number, p_battery_id number);
  procedure record_trip(p_bike_id number, p_rider_id number, p_start date, p_end date, p_km number);
  procedure list_overdue(p_max number default 10);
end ebike_pkg;
/

create or replace package body ebike_pkg as

  -- one cycle costs 0.05%, minimum 0
  function battery_health_score(p_battery_id number) return number is
    v_cycles battery.cycles%type;
  begin
    select cycles into v_cycles from battery where battery_id = p_battery_id;
    return greatest(0, 100 - round(v_cycles / 20));
  exception
    when no_data_found then
      raise_application_error(-20005, 'Unknown battery ID');
  end;

  -- km left before the next service (negative = overdue)
  function next_service_due(p_bike_id number) return number is
    v_bike bike%rowtype;
    v_interval number;
  begin
    select * into v_bike from bike where bike_id = p_bike_id;
    select min(interval_km) into v_interval from service_type;
    return v_interval - (v_bike.mileage_km - v_bike.last_service_km);
  exception
    when no_data_found then
      raise_application_error(-20002, 'Unknown bike ID');
  end;

  procedure log_service(p_bike_id number, p_type_id number, p_mileage number, p_notes varchar2 default null) is
    v_mileage bike.mileage_km%type;
  begin
    savepoint before_service;
    select mileage_km into v_mileage from bike where bike_id = p_bike_id;
    if p_mileage < v_mileage then
      raise_application_error(-20003, 'Invalid mileage, lower than current mileage');
    end if;
    insert into maintenance_job (bike_id, type_id, mileage_at_service, notes)
    values (p_bike_id, p_type_id, p_mileage, p_notes);
    update bike set mileage_km = p_mileage, last_service_km = p_mileage
    where bike_id = p_bike_id;
    commit;
  exception
    when no_data_found then
      rollback to before_service;
      raise_application_error(-20002, 'Unknown bike ID');
    when others then
      rollback to before_service;
      raise;
  end;

  procedure assign_battery(p_bike_id number, p_battery_id number) is
  begin
    update bike set battery_id = p_battery_id where bike_id = p_bike_id;
    if sql%rowcount = 0 then
      raise_application_error(-20002, 'Unknown bike ID');
    end if;
    update battery set status = 'IN_USE' where battery_id = p_battery_id;
    commit;
  exception
    when others then
      rollback;
      raise;
  end;

  procedure record_trip(p_bike_id number, p_rider_id number, p_start date, p_end date, p_km number) is
  begin
    insert into trip_log (bike_id, rider_id, start_time, end_time, distance_km)
    values (p_bike_id, p_rider_id, p_start, p_end, p_km);
    update bike set mileage_km = mileage_km + p_km where bike_id = p_bike_id;
    commit;
  exception
    when others then
      rollback;
      raise;
  end;

  -- loop over bikes past the service interval
  procedure list_overdue(p_max number default 10) is
    cursor c_bikes is select * from bike where status = 'ACTIVE' order by bike_id;
    v_left number;
    v_count number := 0;
  begin
    for r in c_bikes loop
      v_left := next_service_due(r.bike_id);
      if v_left < 0 then
        v_count := v_count + 1;
        if v_count <= p_max then
          dbms_output.put_line(r.plate_no || ' overdue by ' || abs(v_left) || ' km');
        end if;
      end if;
    end loop;
    dbms_output.put_line('total overdue bikes: ' || v_count);
  end;

end ebike_pkg;
/
