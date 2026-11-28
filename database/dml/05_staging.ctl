LOAD DATA
INFILE 'C:\Users\macax\Documents\GitHub\axel_29273_ebikeCare\data\raw\ev_battery_health_telemetry.csv'
TRUNCATE INTO TABLE stg_ev
FIELDS TERMINATED BY ',' TRAILING NULLCOLS
(
  vehicle_id,
  battery_chemistry,
  nominal_capacity_kwh,
  state_of_health_pct,
  odometer_reading_km,
  equivalent_full_cycles,
  fast_charging_ratio,
  avg_ambient_temp_c,
  internal_resistance_mohm,
  annual_degradation_rate_pct,
  warranty_status CHAR(30) "trim(:warranty_status)"
)
