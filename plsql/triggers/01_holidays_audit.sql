-- Name: Axel Shema | ID: 29273 | Group: C (Wednesday) | Project: EbikeCare
-- Phase VI: holiday table and extra audit columns. Run as axel_admin.
create table holidays (
  holiday_date date primary key,
  holiday_name varchar2(60) not null
);
insert into holidays values (date '2026-12-25', 'Christmas Day');
insert into holidays values (date '2026-12-26', 'Boxing Day');
insert into holidays values (date '2027-01-01', 'New Year Day');
commit;

-- user and date/time are already there (changed_by, changed_at)
alter table audit_log add (result varchar2(10) default 'ALLOWED' not null);
alter table audit_log add constraint ck_audit_result check (result in ('ALLOWED','DENIED'));
