-- Name: Axel Shema | ID: 29273 | Group: C (Wednesday) | Project: EbikeCare
-- traces two transactions into two files. Run as axel_admin.
set serveroutput on
exec ebike_clock.g_test_date := date '2026-12-13'
alter session set tracefile_identifier = 'tx_service';
exec dbms_monitor.session_trace_enable(waits => true, binds => false)
declare
  v_bike number; v_km number;
begin
  select bike_id, mileage_km into v_bike, v_km from bike order by bike_id fetch first 1 row only;
  ebike_pkg.log_service(v_bike, 1, v_km + 10, 'trace test');
end;
/
exec dbms_monitor.session_trace_disable
select value from v$diag_info where name = 'Default Trace File';
alter session set tracefile_identifier = 'tx_report';
exec dbms_monitor.session_trace_enable(waits => true, binds => false)
begin
  ebike_pkg.list_overdue(10);
  commit;
end;
/
exec dbms_monitor.session_trace_disable
select value from v$diag_info where name = 'Default Trace File';
