-- Name: Axel Shema | ID: 29273 | Group: C (Wednesday) | Project: EbikeCare
-- day rule triggers. Run after 02_day_rules.sql.

-- simple (statement level) trigger
create or replace trigger trg_trip_day_rule
before insert or update or delete on trip_log
declare
  v_action varchar2(10) := case when inserting then 'INSERT' when updating then 'UPDATE' else 'DELETE' end;
begin
  check_day_rule('TRIP_LOG', v_action);
  log_attempt('TRIP_LOG', v_action, 'ALLOWED', day_type(ebike_clock.today));
end;
/

-- simple (statement level) trigger
create or replace trigger trg_job_day_rule
before insert or update or delete on maintenance_job
declare
  v_action varchar2(10) := case when inserting then 'INSERT' when updating then 'UPDATE' else 'DELETE' end;
begin
  check_day_rule('MAINTENANCE_JOB', v_action);
  log_attempt('MAINTENANCE_JOB', v_action, 'ALLOWED', day_type(ebike_clock.today));
end;
/

-- compound trigger: checks once before the statement, counts the rows,
-- then writes one ALLOWED line with the row count after the statement
create or replace trigger trg_bike_day_rule
for insert or update or delete on bike
compound trigger
  v_rows number := 0;
  v_action varchar2(10);

  before statement is
  begin
    v_action := case when inserting then 'INSERT' when updating then 'UPDATE' else 'DELETE' end;
    check_day_rule('BIKE', v_action);
  end before statement;

  after each row is
  begin
    v_rows := v_rows + 1;
  end after each row;

  after statement is
  begin
    log_attempt('BIKE', v_action, 'ALLOWED', v_rows || ' row(s)');
  end after statement;
end;
/
