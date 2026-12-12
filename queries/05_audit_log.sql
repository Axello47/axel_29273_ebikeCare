-- Name: Axel Shema | ID: 29273 | Group: C (Wednesday) | Project: EbikeCare
-- audit log queries
select changed_by, to_char(changed_at,'YYYY-MM-DD HH24:MI:SS') at_time, table_name, action, result, new_value
from audit_log order by log_id desc fetch first 20 rows only;

select changed_by, trunc(changed_at) day, result, count(*) attempts
from audit_log group by changed_by, trunc(changed_at), result order by day, changed_by;
