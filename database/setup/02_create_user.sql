-- Name: Axel Shema | ID: 29273 | Group: C (Wednesday) | Project: EbikeCare
-- run as SYS inside wed_29273_axel_ebikecare_db

create user axel_admin identified by "&axel_admin_password";
grant dba to axel_admin;
grant connect, resource to axel_admin;
