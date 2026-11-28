-- Name: Axel Shema | ID: 29273 | Group: C (Wednesday) | Project: EbikeCare
-- run as SYS inside wed_29273_axel_ebikecare_db

create tablespace ebikecare_data
  datafile 'C:\APP\MACAX\PRODUCT\21C\ORADATA\XE\AX_PDB_29273\ebikecare_data01.dbf' size 100M
  autoextend on next 10M maxsize 1G;

create tablespace ebikecare_idx
  datafile 'C:\APP\MACAX\PRODUCT\21C\ORADATA\XE\AX_PDB_29273\ebikecare_idx01.dbf' size 50M
  autoextend on next 10M maxsize 500M;

create temporary tablespace ebikecare_temp
  tempfile 'C:\APP\MACAX\PRODUCT\21C\ORADATA\XE\AX_PDB_29273\ebikecare_temp01.dbf' size 50M
  autoextend on next 10M maxsize 500M;

alter user axel_admin default tablespace ebikecare_data temporary tablespace ebikecare_temp;
alter user axel_admin quota unlimited on ebikecare_data;
alter user axel_admin quota unlimited on ebikecare_idx;
