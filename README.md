# Invisible Drift — working MVP v0.1

A browser-based scientific visualization prototype for the CPS 5745 Project 2 proposal. The interface includes **nine coordinated views**, a shared time slider, play/pause, threshold controls, scenario comparison, CSV import, and a drag-to-rotate projected 3D trajectory.

## Run in VS Code on macOS

1. Open the `Invisible_Drift_MVP` folder in VS Code.
2. Open **Terminal → New Terminal**.
3. Open `index.html` directly in your browser. Alternatively, run `python3 -m http.server 8000` and visit **http://localhost:8000**.

No `npm`, `yarn`, or external JavaScript package is needed. The bundled demo data are also embedded in `demo-data.js`, so direct file opening works.

## Provenance

**The included data are generated for demonstration.** `generate_demo.py` deterministically creates a baseline flight and an illustrative drift flight. Neither is a real attack recording, a real PX4 flight, or a validated detector evaluation. The animation is a canvas-based **projected 3D** plot, rather than a physical simulation. Baseline and drift examples share a reference route solely to support coordinated visual explanation.

The intended primary real-world source is Whelan et al.'s [UAV Attack Dataset](https://doi.org/10.21227/00dg-0d12). Real data have **not** been imported or evaluated in this MVP. The dataset's `.ulg`/`.ulog` files require inspection and topic conversion before use. PX4's [pyulog](https://github.com/PX4/pyulog) can extract topic CSV files; flight topics may have different timestamps and coordinate frames and must be synchronized carefully.

## CSV input schema (MVP)

Required header fields: `time_s,x_m,y_m,alt_m`. Optional: `ref_x_m,ref_y_m,ref_alt_m,speed_mps,satellites,hdop,scenario`.

- `time_s`: relative seconds, monotonically increasing
- `x_m,y_m`: *local metric coordinate frame*, not latitude and longitude
- `alt_m`: altitude in meters (must be in a consistent datum)
- `ref_x_m,ref_y_m`: optional comparison/reference position. **Not assumed to be ground truth**.
- `ref_alt_m`: reference altitude
- `speed_mps`: optional speed
- `satellites`: optional GPS satellite count
- `hdop`: optional horizontal dilution of precision

The dashboard does not convert degrees to meters, merge PX4 topic tables, infer real attack labels, or compute true positioning error without evidence of trusted ground truth. Imported files do not automatically get paired with a benign comparison: view 8 is unavailable until a paired-data workflow is implemented.

## Nine views

1. Rotatable projected XYZ route; reference versus estimated flight.
2. Time-linked altitude.
3. Horizontal reference difference versus time.
4. GPS quality — satellites and HDOP (if provided).
5. Instantaneous XY difference vector.
6. Speed versus time.
7. Simple deviation threshold experiment (not a validated detector).
8. Paired demo A/B deviation comparison; disabled for unpaired uploads.
9. Flight outcome summary and provenance / limitations.

## Next research tasks

- Download one benign and one GPS-spoofing log from the real dataset.
- Run `ulog_info` to inspect message topics and timestamps; export needed topics with `ulog2csv`.
- Establish coordinate frames and a synchronization method; make a feature dictionary and missingness report.
- Find a trustworthy independent reference trajectory if claims of *true error* are needed.
- Incorporate both records in the same standard CSV structure, then evaluate narrative and robustness checks.

## Basic acceptance tests

1. Baseline: all nine sections render; changing time updates metrics and route.
2. Illustrative drift: reference difference grows after the onset; increasing the threshold can delay or suppress the first crossing.
3. CSV upload: import `data/baseline.csv`; confirm source badge switches to imported and view 8 reports unavailable pairing.
4. Validations: malformed CSV triggers an error; missing optional columns display `N/A` rather than invented measurements.
