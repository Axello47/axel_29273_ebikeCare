-- Name: Axel Shema | ID: 29273 | Group: C (Wednesday) | Project: EbikeCare
-- injection safe search: the input is passed as a bind variable
create or replace procedure find_bike(p_plate varchar2) is
  type t_cur is ref cursor;
  c t_cur;
  v_plate bike.plate_no%type;
  v_status bike.status%type;
  v_found number := 0;
begin
  open c for 'select plate_no, status from bike where plate_no = :p' using p_plate;
  loop
    fetch c into v_plate, v_status;
    exit when c%notfound;
    v_found := v_found + 1;
    dbms_output.put_line(v_plate || ' ' || v_status);
  end loop;
  close c;
  dbms_output.put_line(v_found || ' bike(s) found');
end;
/
