-- Name: Axel Shema | ID: 29273 | Group: C (Wednesday) | Project: EbikeCare
set linesize 110 pagesize 40 serveroutput on
set echo on
prompt ==== EbikeCare | Axel Shema 29273 | proof 1: tables and constraints
show user
select sys_context('userenv','con_name') as pdb, to_char(sysdate,'YYYY-MM-DD HH24:MI') as now from dual;
select table_name from user_tables order by 1;
select constraint_type as type, status, validated, count(*) as total from user_constraints where table_name in (select table_name from user_tables) group by constraint_type, status, validated order by 1;
select count(*) as fk_and_other_indexes from user_indexes;
