-- Name: Axel Shema | ID: 29273 | Group: C (Wednesday) | Project: EbikeCare
-- rule: no changes on weekdays or public holidays. Run as axel_admin.

-- "today", with a test override so weekday and holiday cases can be tried on any day
create or replace package ebike_clock as
  g_test_date date;
  function today return date;
end;
/
create or replace package body ebike_clock as
  function today return date is
  begin
    return nvl(g_test_date, sysdate);
  end;
end;
/

create or replace function day_type(p_date date) return varchar2 is
  v_count number;
begin
  select count(*) into v_count from holidays where holiday_date = trunc(p_date);
  if v_count > 0 then
    return 'HOLIDAY';
  end if;
  -- fixed language, so the result does not depend on the session settings
  if to_char(p_date, 'DY', 'NLS_DATE_LANGUAGE=ENGLISH') in ('SAT', 'SUN') then
    return 'WEEKEND';
  end if;
  return 'WEEKDAY';
end;
/

-- autonomous: the log row is committed even when the change is cancelled
create or replace procedure log_attempt(p_table varchar2, p_action varchar2, p_result varchar2, p_note varchar2) is
  pragma autonomous_transaction;
begin
  insert into audit_log (table_name, action, new_value, result)
  values (p_table, p_action, p_note, p_result);
  commit;
end;
/

create or replace procedure check_day_rule(p_table varchar2, p_action varchar2) is
  v_day varchar2(10) := day_type(ebike_clock.today);
begin
  if v_day in ('WEEKDAY', 'HOLIDAY') then
    log_attempt(p_table, p_action, 'DENIED', v_day);
    raise_application_error(-20010, p_action || ' on ' || p_table || ' is not allowed on a ' ||
      lower(v_day) || '. Changes are allowed on weekends only.');
  end if;
end;
/
