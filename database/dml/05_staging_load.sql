-- Name: Axel Shema | ID: 29273 | Group: C (Wednesday) | Project: EbikeCare
-- staging table, everything is text so no row gets rejected
-- load it with SQL*Loader:
--   sqlldr userid=axel_admin@localhost:1521/wed_29273_axel_ebikecare_db control=database\dml\05_staging.ctl skip=1

drop table stg_ev purge;

create table stg_ev (
  vehicle_id                  varchar2(40),
  battery_chemistry           varchar2(20),
  nominal_capacity_kwh        varchar2(20),
  state_of_health_pct         varchar2(20),
  odometer_reading_km         varchar2(20),
  equivalent_full_cycles      varchar2(20),
  fast_charging_ratio         varchar2(20),
  avg_ambient_temp_c          varchar2(20),
  internal_resistance_mohm    varchar2(20),
  annual_degradation_rate_pct varchar2(20),
  warranty_status             varchar2(30)
) tablespace ebikecare_data;
