-- Name: Axel Shema | ID: 29273 | Group: C (Wednesday) | Project: EbikeCare
set linesize 110 pagesize 40 serveroutput on
set echo on
prompt ==== EbikeCare | Axel Shema 29273 | proof 5: exceptions
show user
select sys_context('userenv','con_name') as pdb, to_char(sysdate,'YYYY-MM-DD HH24:MI') as now from dual;
begin ebike_pkg.log_service(999, 1, 100); exception when others then dbms_output.put_line('unknown bike  -> ' || sqlerrm); end;
/
begin ebike_pkg.log_service(5, 1, 10); exception when others then dbms_output.put_line('bad mileage   -> ' || sqlerrm); end;
/
declare v number; begin v := ebike_pkg.battery_health_score(999); exception when others then dbms_output.put_line('unknown battery -> ' || sqlerrm); end;
/
