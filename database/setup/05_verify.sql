-- Name: Axel Shema | ID: 29273 | Group: C (Wednesday) | Project: EbikeCare
-- run as axel_admin in wed_29273_axel_ebikecare_db
set linesize 118 pagesize 100 feedback off newpage none
set echo on
prompt ==== EbikeCare | Axel Shema 29273 | 05_verify: PDB, user, tablespaces, archive log
show user
select sys_context('userenv','con_name') as pdb, to_char(sysdate,'YYYY-MM-DD HH24:MI') as now from dual;
set echo off

-- PDB exists and is open
select name, open_mode from v$pdbs;

-- default and temporary tablespace of the admin user
select username, default_tablespace, temporary_tablespace from dba_users where username = 'AXEL_ADMIN';

-- size, autoextend and max size of each tablespace
select tablespace_name, round(bytes/1024/1024) as size_mb, autoextensible as auto,
       round(maxbytes/1024/1024) as max_mb
from dba_data_files where tablespace_name like 'EBIKECARE%'
union all
select tablespace_name, round(bytes/1024/1024), autoextensible, round(maxbytes/1024/1024)
from dba_temp_files where tablespace_name like 'EBIKECARE%';

-- archive log mode (set for the whole CDB)
select log_mode from v$database;

-- EM Express port
select dbms_xdb_config.gethttpsport() as em_https_port from dual;
