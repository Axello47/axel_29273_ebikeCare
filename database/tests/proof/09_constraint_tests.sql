-- Name: Axel Shema | ID: 29273 | Group: C (Wednesday) | Project: EbikeCare
set linesize 110 pagesize 40 serveroutput on
set echo on
prompt ==== EbikeCare | Axel Shema 29273 | proof 9: constraint tests (each bad insert is rejected)
show user
select sys_context('userenv','con_name') as pdb, to_char(sysdate,'YYYY-MM-DD HH24:MI') as now from dual;
set feedback off
create table t_demo (id number, constraint pk_t_demo primary key (id));
insert into t_demo values (1);
begin insert into t_demo values (1); exception when others then dbms_output.put_line('PRIMARY KEY -> ' || sqlerrm); end;
/
drop table t_demo purge;
begin insert into bike (plate_no, coop_id) values ('RW001E', 1); exception when others then dbms_output.put_line('UNIQUE      -> ' || sqlerrm); end;
/
begin insert into bike (plate_no, coop_id) values (null, 1); exception when others then dbms_output.put_line('NOT NULL    -> ' || sqlerrm); end;
/
begin insert into bike (plate_no, coop_id) values ('ZZ999Z', 99); exception when others then dbms_output.put_line('FOREIGN KEY -> ' || sqlerrm); end;
/
begin update battery set health_pct = 150 where battery_id = 1; exception when others then dbms_output.put_line('CHECK       -> ' || sqlerrm); end;
/
insert into battery (serial_no, capacity_kwh) values ('DEMO-1', 3.5);
select serial_no, cycles, health_pct, status from battery where serial_no = 'DEMO-1';
rollback;
