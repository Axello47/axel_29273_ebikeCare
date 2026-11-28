-- Name: Axel Shema | ID: 29273 | Group: C (Wednesday) | Project: EbikeCare
-- run as SYS in the CDB root:  sqlplus / as sysdba

-- Why not just for my PDB:
-- all PDBs in a CDB share one set of redo logs and one control file.
-- Archiving copies those shared redo logs, so it is switched on or off for the
-- whole CDB at once. A single PDB has no redo logs of its own to archive, and
-- changing the mode needs the CDB mounted (not open), which stops every PDB.

-- check the current mode
select log_mode from v$database;
archive log list

-- local install only (never on the shared lab server):
alter system set db_recovery_file_dest_size = 10G scope=both;
alter system set db_recovery_file_dest = 'C:\app\macax\product\21c\fast_recovery_area' scope=both;
shutdown immediate
startup mount
alter database archivelog;
alter database open;

-- check again, and that my PDB came back open (saved state)
select log_mode from v$database;
select name, open_mode from v$pdbs;
