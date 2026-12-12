-- Name: Axel Shema | ID: 29273 | Group: C (Wednesday) | Project: EbikeCare
set linesize 110 pagesize 40 serveroutput on
set echo on
prompt ==== EbikeCare | Axel Shema 29273 | proof 2: user and tablespaces
show user
select sys_context('userenv','con_name') as pdb, to_char(sysdate,'YYYY-MM-DD HH24:MI') as now from dual;
column username format a12
column tablespace_name format a16
column default_tablespace format a18
column temporary_tablespace format a18
select username, default_tablespace, temporary_tablespace from dba_users where username = 'AXEL_ADMIN';
select tablespace_name, round(bytes/1024/1024) as mb, autoextensible as auto, round(maxbytes/1024/1024) as max_mb from dba_data_files where tablespace_name like 'EBIKECARE%'
union all
select tablespace_name, round(bytes/1024/1024), autoextensible, round(maxbytes/1024/1024) from dba_temp_files where tablespace_name like 'EBIKECARE%';
select log_mode as archive_log_mode from v$database;
