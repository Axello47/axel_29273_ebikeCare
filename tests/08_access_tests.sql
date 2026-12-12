-- Name: Axel Shema | ID: 29273 | Group: C (Wednesday) | Project: EbikeCare
-- run as ebike_viewer
select count(*) from axel_admin.bike;
update axel_admin.bike set status = 'RETIRED';
delete from axel_admin.trip_log;
