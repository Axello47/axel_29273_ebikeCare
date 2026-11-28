-- Name: Axel Shema | ID: 29273 | Group: C (Wednesday) | Project: EbikeCare
-- extra indexes, stored in the index tablespace
-- (the foreign key indexes and the composite index on trip_log are in 01_create_tables.sql)

-- bikes are searched by mileage to find old ones
create index idx_bike_mileage_km on bike (mileage_km) tablespace ebikecare_idx;

-- function based, so a search on upper(serial_no) can use an index
create index idx_battery_serial_upper on battery (upper(serial_no)) tablespace ebikecare_idx;

-- unique indexes already exist from the unique constraints (uq_bike_plate_no, uq_battery_serial_no, ...)
