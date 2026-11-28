-- Name: Axel Shema | ID: 29273 | Group: C (Wednesday) | Project: EbikeCare
set serveroutput on

-- 1 function
select ebike_pkg.battery_health_score(5) as health, ebike_pkg.next_service_due(5) as km_left from dual;

-- 2 cursor: overdue bikes
exec ebike_pkg.list_overdue;

-- 3 log a service (good)
exec ebike_pkg.log_service(5, 1, 1600, 'oil and brakes');
select bike_id, mileage_km, last_service_km from bike where bike_id = 5;

-- 4 exceptions
exec ebike_pkg.log_service(999, 1, 100);
exec ebike_pkg.log_service(5, 1, 10);

-- 5 trigger: critical battery (battery 20 has 20% health, battery 25 would be lower)
update battery set health_pct = 10 where battery_id = 15;
exec ebike_pkg.assign_battery(15, 15);

-- 6 trigger: double booking
exec ebike_pkg.record_trip(1, 1, sysdate - 2, sysdate - 2 + 1/24, 5);

-- 7 audit log
select action, old_value, new_value from audit_log order by log_id;
