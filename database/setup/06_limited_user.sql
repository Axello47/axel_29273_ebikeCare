-- Name: Axel Shema | ID: 29273 | Group: C (Wednesday) | Project: EbikeCare
-- run as SYSDBA. Read only user for the access control demo.
alter session set container = wed_29273_axel_ebikecare_db;
accept viewer_pw char prompt 'Password for ebike_viewer: ' hide
create user ebike_viewer identified by "&viewer_pw";
grant create session to ebike_viewer;
grant select on axel_admin.bike to ebike_viewer;
