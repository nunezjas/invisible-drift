# Invisible Drift — Recorded UAV flight data (v0.3)

**No generated demonstration trajectories.** The site automatically loads three real PX4 experiment recordings from the supplied `UAVAttackData.zip`, with the categories **Benign Flight**, **GPS Spoofing**, and **GPS Jamming**.

## Run / deploy

The `index.html` file and `data/` directory must stay together. Serve with `python3 -m http.server 8000`, then open `http://localhost:8000`, or deploy the folder contents as a **Render Static Site** (publish directory `.`). Browser `file://` often blocks the CSV fetch. No backend is needed.

## Data provenance

`data/provenance.json` names the original source CSVs extracted from the user-uploaded archive; this project carries the derived CSVs, not the 474 MB source archive. `data/benign_flight.csv` has 248 GPS-aligned samples, `data/gps_spoofing.csv` 138, `data/gps_jamming.csv` 224. These are selected *recordings*, not representative performance measurements of the entire dataset. Attack-condition classes come from the original archive folders, not per-sample attack ground truth.

## Field mapping (important)

* `vehicle_gps_position_0.csv`: raw GNSS lat/lon (scaled 1e-7 degrees), satellites, HDOP, jamming indicator, GPS fix.
* `vehicle_global_position_0.csv`: fused estimator lat/lon and altitude.
* `vehicle_local_position_0.csv`: estimated velocity (vx,vy,vz).
* Samples use the GNSS timestamp and nearest global/velocity readings within 0.5 seconds. Missing joins are discarded, not imputed. GPS fix type is retained; values from periods with no fix require extra caution.
* `x_m,y_m` are local meters for the **fused** estimator. `ref_x_m,ref_y_m` are local meters for **raw GNSS**. Both use the same origin in a local tangent-plane approximation; differences reflect onboard measurement disagreement, **not a verified GPS navigation error or geographic origin of an attack**.
* `alt_m` is the estimator's logged global altitude in meters; it is not automatically height above ground.

The threshold is an educational rule, not a trained attack detector. Even when the source archive folder is labeled spoofing or jamming, a higher or lower gap at an instant does **not** confirm attack timing, severity, or detection correctness.

## About UAVIDS-2025.csv

Your other upload is a **network-flow intrusion** dataset with packet counts, IP addresses, ports, transport protocols and classes including Sybil/Blackhole/etc. It does **not** contain flight trajectories or geocoordinates and is intentionally **not merged** with the PX4 flight data.

## Reproduce preparation

`prepare_flights.py` is bundled for reproducible extraction. Place the original `UAVAttackData.zip` alongside it and run `python3 prepare_flights.py` (requires pandas and numpy) to regenerate the three recordings.
