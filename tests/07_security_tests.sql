-- Name: Axel Shema | ID: 29273 | Group: C (Wednesday) | Project: EbikeCare
-- part 1 run as axel_admin: SQL injection
set serveroutput on
-- UNSAFE way, only to show the attack (input glued into the SQL text)
declare
  v_input varchar2(50) := 'x'' or ''1''=''1';
  v_n number;
begin
  execute immediate 'select count(*) from bike where plate_no = ''' || v_input || '''' into v_n;
  dbms_output.put_line('unsafe query returns ' || v_n || ' bikes');
end;
/
-- SAFE way: the same input finds nothing
exec find_bike('x'' or ''1''=''1')
