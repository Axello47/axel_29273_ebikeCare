-- Name: Axel Shema | ID: 29273 | Group: C (Wednesday) | Project: EbikeCare
-- run as SYS in the CDB root:  sqlplus / as sysdba
-- name rule: group_studentid_firstname_project_db  ->  wed_29273_axel_ebikecare_db

create pluggable database wed_29273_axel_ebikecare_db
  admin user pdbadmin identified by "&pdbadmin_password"
  file_name_convert = ('C:\APP\MACAX\PRODUCT\21C\ORADATA\XE\PDBSEED\',
                       'C:\APP\MACAX\PRODUCT\21C\ORADATA\XE\AX_PDB_29273\');

alter pluggable database wed_29273_axel_ebikecare_db open;

-- open it again by itself after a restart
alter pluggable database wed_29273_axel_ebikecare_db save state;

-- the PDB was first made as ax_pdb_29273 (the datafile folder still has that name),
-- then renamed to follow the naming rule with these steps:
--   alter pluggable database ax_pdb_29273 close immediate;
--   alter pluggable database ax_pdb_29273 open restricted;
--   alter session set container = ax_pdb_29273;
--   alter pluggable database rename global_name to wed_29273_axel_ebikecare_db;
--   alter pluggable database close immediate;
--   alter pluggable database open;
--   alter session set container = cdb$root;
--   alter pluggable database wed_29273_axel_ebikecare_db save state;

-- EM Express on 55 + last two digits of the ID
alter session set container = wed_29273_axel_ebikecare_db;
exec dbms_xdb_config.sethttpsport(5573);
-- then open https://localhost:5573/em
