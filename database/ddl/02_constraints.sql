-- Name: Axel Shema | ID: 29273 | Group: C (Wednesday) | Project: EbikeCare
-- run as axel_admin in wed_29273_axel_ebikecare_db, after 01_create_tables.sql
-- PK, FK, UNIQUE and CHECK constraints are named inside 01_create_tables.sql.
-- The inline NOT NULL rules got system names (SYS_C...), so here they are renamed
-- to nn_<table>_<column>, then every constraint is checked to be ENABLED and VALIDATED.
set linesize 118 pagesize 80 serveroutput on

begin
  for c in (select uc.table_name, uc.constraint_name, ucc.column_name
            from user_constraints uc
            join user_cons_columns ucc on ucc.constraint_name = uc.constraint_name
            where uc.constraint_type = 'C' and uc.constraint_name like 'SYS%'
              and uc.table_name in (select table_name from user_tables where table_name not like 'STG%')) loop
    execute immediate 'alter table ' || c.table_name || ' rename constraint ' || c.constraint_name ||
                      ' to nn_' || lower(c.table_name) || '_' || lower(c.column_name);
  end loop;
end;
/

-- turn on and validate anything that is not (nothing should show up)
begin
  for c in (select table_name, constraint_name from user_constraints
            where (status <> 'ENABLED' or validated <> 'VALIDATED')
              and table_name in (select table_name from user_tables where table_name not like 'STG%')) loop
    execute immediate 'alter table ' || c.table_name || ' enable validate constraint ' || c.constraint_name;
    dbms_output.put_line('validated ' || c.constraint_name);
  end loop;
end;
/

column table_name format a16
column constraint_name format a36
column type format a4
select table_name, constraint_name, constraint_type as type, status, validated
from user_constraints
where table_name in (select table_name from user_tables where table_name not like 'STG%')
order by table_name, constraint_type, constraint_name;
