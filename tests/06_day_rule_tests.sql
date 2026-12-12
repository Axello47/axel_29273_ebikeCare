-- Name: Axel Shema | ID: 29273 | Group: C (Wednesday) | Project: EbikeCare
-- every change is rolled back, the audit rows stay
set serveroutput on
declare
  procedure try(p_label varchar2, p_date date, p_sql varchar2) is
  begin
    ebike_clock.g_test_date := p_date;
    execute immediate p_sql;
    dbms_output.put_line(p_label || ': ALLOWED');
    rollback;
  exception
    when others then
      dbms_output.put_line(p_label || ': ' || sqlerrm);
  end;
begin
  try('weekday insert', date '2026-12-14', 'insert into trip_log (bike_id, rider_id, start_time, end_time, distance_km) values ((select min(bike_id) from bike), (select min(rider_id) from rider), date ''2030-01-01'', date ''2030-01-01'' + 1/24, 5)');
  try('weekday update', date '2026-12-14', 'update bike set status = status where bike_id = (select min(bike_id) from bike)');
  try('weekday delete', date '2026-12-14', 'delete from maintenance_job where job_id = (select min(job_id) from maintenance_job)');
  try('weekend insert', date '2026-12-13', 'insert into trip_log (bike_id, rider_id, start_time, end_time, distance_km) values ((select min(bike_id) from bike), (select min(rider_id) from rider), date ''2030-01-01'', date ''2030-01-01'' + 1/24, 5)');
  try('holiday insert', date '2026-12-25', 'insert into trip_log (bike_id, rider_id, start_time, end_time, distance_km) values ((select min(bike_id) from bike), (select min(rider_id) from rider), date ''2030-01-01'', date ''2030-01-01'' + 1/24, 5)');
  ebike_clock.g_test_date := null;
end;
/
select changed_by, to_char(changed_at,'HH24:MI:SS') at_time, table_name, action, result, new_value
from audit_log order by log_id desc fetch first 10 rows only;
