-- Name: Axel Shema | ID: 29273 | Group: C (Wednesday) | Project: EbikeCare
-- run as axel_admin in wed_29273_axel_ebikecare_db

create table cooperative (
  coop_id    number generated always as identity,
  coop_name  varchar2(80) not null,
  district   varchar2(40),
  constraint pk_cooperative primary key (coop_id),
  constraint uq_cooperative_coop_name unique (coop_name)
);

create table rider (
  rider_id   number generated always as identity,
  coop_id    number,
  full_name  varchar2(80) not null,
  phone      varchar2(20) not null,
  constraint pk_rider primary key (rider_id),
  constraint uq_rider_phone unique (phone),
  constraint fk_rider_cooperative foreign key (coop_id)
    references cooperative (coop_id) on delete set null
);

create table battery (
  battery_id   number generated always as identity,
  serial_no    varchar2(30) not null,
  capacity_kwh number(5,2) not null,
  cycles       number default 0 not null,
  health_pct   number default 100 not null,
  chemistry    varchar2(10),
  resistance_mohm number(5,2),
  status       varchar2(15) default 'AVAILABLE' not null,
  constraint pk_battery primary key (battery_id),
  constraint uq_battery_serial_no unique (serial_no),
  constraint ck_battery_capacity_kwh check (capacity_kwh > 0),
  constraint ck_battery_cycles check (cycles >= 0),
  constraint ck_battery_health_pct check (health_pct between 0 and 100),
  constraint ck_battery_chemistry check (chemistry in ('NMC','LFP','NCA')),
  constraint ck_battery_status check (status in ('AVAILABLE','IN_USE','RETIRED'))
);

create table bike (
  bike_id         number generated always as identity,
  plate_no        varchar2(15) not null,
  coop_id         number not null,
  battery_id      number,
  mileage_km      number default 0 not null,
  last_service_km number default 0 not null,
  status          varchar2(15) default 'ACTIVE' not null,
  lat             number(9,6),
  lon             number(9,6),
  constraint pk_bike primary key (bike_id),
  constraint uq_bike_plate_no unique (plate_no),
  constraint ck_bike_mileage_km check (mileage_km >= 0),
  constraint ck_bike_status check (status in ('ACTIVE','IN_SERVICE','RETIRED')),
  constraint fk_bike_cooperative foreign key (coop_id) references cooperative (coop_id),
  constraint fk_bike_battery foreign key (battery_id)
    references battery (battery_id) on delete set null
);

create table service_type (
  type_id     number generated always as identity,
  type_name   varchar2(50) not null,
  interval_km number not null,
  constraint pk_service_type primary key (type_id),
  constraint uq_service_type_type_name unique (type_name),
  constraint ck_service_type_interval_km check (interval_km > 0)
);

create table trip_log (
  trip_id     number generated always as identity,
  bike_id     number not null,
  rider_id    number not null,
  start_time  date not null,
  end_time    date not null,
  distance_km number(6,2) not null,
  constraint pk_trip_log primary key (trip_id),
  constraint ck_trip_log_distance_km check (distance_km > 0),
  constraint ck_trip_log_times check (end_time > start_time),
  constraint fk_trip_log_bike foreign key (bike_id) references bike (bike_id) on delete cascade,
  constraint fk_trip_log_rider foreign key (rider_id) references rider (rider_id)
);

create table maintenance_job (
  job_id            number generated always as identity,
  bike_id           number not null,
  type_id           number not null,
  job_date          date default sysdate not null,
  mileage_at_service number not null,
  notes             varchar2(200),
  constraint pk_maintenance_job primary key (job_id),
  constraint fk_maintenance_job_bike foreign key (bike_id) references bike (bike_id) on delete cascade,
  constraint fk_maintenance_job_service_type foreign key (type_id) references service_type (type_id)
);

create table part_used (
  part_id   number generated always as identity,
  job_id    number not null,
  part_name varchar2(60) not null,
  qty       number default 1 not null,
  constraint pk_part_used primary key (part_id),
  constraint ck_part_used_qty check (qty > 0),
  constraint fk_part_used_maintenance_job foreign key (job_id)
    references maintenance_job (job_id) on delete cascade
);

create table inspection (
  insp_id    number generated always as identity,
  bike_id    number not null,
  insp_date  date default sysdate not null,
  brake_ok   char(1) default 'Y' not null,
  tyre_ok    char(1) default 'Y' not null,
  battery_ok char(1) default 'Y' not null,
  constraint pk_inspection primary key (insp_id),
  constraint ck_inspection_brake_ok check (brake_ok in ('Y','N')),
  constraint ck_inspection_tyre_ok check (tyre_ok in ('Y','N')),
  constraint ck_inspection_battery_ok check (battery_ok in ('Y','N')),
  constraint fk_inspection_bike foreign key (bike_id) references bike (bike_id) on delete cascade
);

create table audit_log (
  log_id     number generated always as identity,
  table_name varchar2(30),
  action     varchar2(10),
  old_value  varchar2(200),
  new_value  varchar2(200),
  changed_by varchar2(30) default user,
  changed_at date default sysdate,
  constraint pk_audit_log primary key (log_id)
);

-- indexes on foreign keys, stored in the index tablespace
create index idx_rider_coop_id on rider (coop_id) tablespace ebikecare_idx;
create index idx_bike_coop_id on bike (coop_id) tablespace ebikecare_idx;
create index idx_bike_battery_id on bike (battery_id) tablespace ebikecare_idx;
create index idx_trip_log_bike_id on trip_log (bike_id) tablespace ebikecare_idx;
create index idx_trip_log_rider_id on trip_log (rider_id) tablespace ebikecare_idx;
create index idx_maintenance_job_bike_id on maintenance_job (bike_id) tablespace ebikecare_idx;
create index idx_maintenance_job_type_id on maintenance_job (type_id) tablespace ebikecare_idx;
create index idx_part_used_job_id on part_used (job_id) tablespace ebikecare_idx;
create index idx_inspection_bike_id on inspection (bike_id) tablespace ebikecare_idx;
-- composite index for trip overlap check
create index idx_trip_log_bike_times on trip_log (bike_id, start_time, end_time) tablespace ebikecare_idx;
