-- Name: Axel Shema | ID: 29273 | Group: C (Wednesday) | Project: EbikeCare
set linesize 110 pagesize 40 serveroutput on
set echo on
prompt ==== EbikeCare | Axel Shema 29273 | proof 11: execution plan before and after an index
show user
select sys_context('userenv','con_name') as pdb, to_char(sysdate,'YYYY-MM-DD HH24:MI') as now from dual;
set feedback off
begin execute immediate 'drop index idx_bike_mileage_km'; exception when others then null; end;
/
exec dbms_stats.gather_table_stats(user, 'BIKE')
prompt --- BEFORE the index
explain plan for select plate_no, mileage_km from bike where mileage_km > 215000;
select plan_table_output from table(dbms_xplan.display(null, null, 'BASIC'));
create index idx_bike_mileage_km on bike (mileage_km) tablespace ebikecare_idx;
exec dbms_stats.gather_table_stats(user, 'BIKE')
prompt --- AFTER the index
explain plan for select plate_no, mileage_km from bike where mileage_km > 215000;
select plan_table_output from table(dbms_xplan.display(null, null, 'BASIC'));
