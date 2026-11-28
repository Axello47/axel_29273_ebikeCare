-- Name: Axel Shema | ID: 29273 | Group: C (Wednesday) | Project: EbikeCare
-- clean the staging data and count what each step changed
set serveroutput on

declare
  v_total   number;
  v_spaces  number;
  v_dups    number;
  v_blank   number;
begin
  select count(*) into v_total from stg_ev;
  select count(*) into v_spaces from stg_ev
    where vehicle_id <> trim(vehicle_id) or battery_chemistry <> trim(battery_chemistry)
       or warranty_status <> trim(warranty_status);
  select count(*) - count(distinct vehicle_id) into v_dups from stg_ev;
  select count(*) into v_blank from stg_ev where vehicle_id is null or state_of_health_pct is null;
  dbms_output.put_line('staging rows       : ' || v_total);
  dbms_output.put_line('rows with spaces   : ' || v_spaces);
  dbms_output.put_line('duplicate ids      : ' || v_dups);
  dbms_output.put_line('rows missing values: ' || v_blank);
end;
/

drop table stg_ev_clean purge;

-- trim, upper case, text to number, drop duplicates and blanks
create table stg_ev_clean tablespace ebikecare_data as
select trim(vehicle_id) as vehicle_id,
       upper(trim(battery_chemistry)) as chemistry,
       to_number(nominal_capacity_kwh) as capacity_kwh,
       to_number(state_of_health_pct) as health_pct,
       to_number(odometer_reading_km) as odometer_km,
       to_number(equivalent_full_cycles) as cycles,
       to_number(internal_resistance_mohm) as resistance_mohm,
       trim(warranty_status) as warranty_status
from (select s.*, row_number() over (partition by trim(vehicle_id) order by rowid) as rn
      from stg_ev s
      where vehicle_id is not null and state_of_health_pct is not null)
where rn = 1;

select count(*) as clean_rows from stg_ev_clean;
