from pathlib import Path
import zipfile, io, shutil, json, csv
import pandas as pd
import numpy as np
src=Path('/mnt/data/Invisible_Drift_Dataset_Ready.zip')
out=Path('/mnt/data/Invisible_Drift_Real_Flights')
out.mkdir(exist_ok=True)
with zipfile.ZipFile(src) as z:
 for member in ['index.html','style.css','app.js','dataset-config.js']:
  (out/member).write_bytes(z.read('Invisible_Drift_Dataset_Ready/'+member))
data=out/'data';data.mkdir(exist_ok=True)
z=zipfile.ZipFile('/mnt/data/UAVAttackData.zip')
names=z.namelist()
summary=[]
for group,basename in [('Benign Flight','benign_flight'),('GPS Jamming','gps_jamming'),('GPS Spoofing','gps_spoofing')]:
 paths=[n for n in names if ('/'+group+'/') in n and n.endswith('_vehicle_global_position_0.csv') and not n.startswith('__MACOSX')]
 file=paths[0];base=file[:-len('vehicle_global_position_0.csv')]
 def get(suffix):return pd.read_csv(io.BytesIO(z.read(base+suffix+'.csv'))).sort_values('timestamp')
 est=get('vehicle_global_position_0');gps=get('vehicle_gps_position_0'); local=get('vehicle_local_position_0')
 gps['lat_gps']=pd.to_numeric(gps['lat'],errors='coerce')/1e7;gps['lon_gps']=pd.to_numeric(gps['lon'],errors='coerce')/1e7
 # Use GPS sample times, with nearest-in-time position estimator and local velocity.
 gps_cols=['timestamp','lat_gps','lon_gps','satellites_used','hdop','jamming_indicator','fix_type']
 est=est[['timestamp','lat','lon','alt','eph','epv']].rename(columns={'lat':'lat_est','lon':'lon_est','alt':'alt_est'})
 local=local[['timestamp','vx','vy','vz']]
 merged=pd.merge_asof(gps[gps_cols].sort_values('timestamp'),est.sort_values('timestamp'),on='timestamp',direction='nearest',tolerance=500000)
 merged=pd.merge_asof(merged.sort_values('timestamp'),local.sort_values('timestamp'),on='timestamp',direction='nearest',tolerance=500000)
 merged=merged.dropna(subset=['lat_est','lon_est','lat_gps','lon_gps','alt_est'])
 merged=merged[(merged.lat_est.between(-90,90))&(merged.lat_gps.between(-90,90))&(merged.lon_est.between(-180,180))&(merged.lon_gps.between(-180,180))].copy()
 # Local tangent-plane conversion, identical origin for raw GPS and fused estimator. At these short ranges, sufficient to visualize disagreement.
 lat0=float(merged.lat_est.iloc[0]);lon0=float(merged.lon_est.iloc[0]);R=6371000
 east=R*np.cos(np.deg2rad(lat0))*np.pi/180; north=R*np.pi/180
 merged['x_m']=(merged.lon_est-lon0)*east;merged['y_m']=(merged.lat_est-lat0)*north
 merged['ref_x_m']=(merged.lon_gps-lon0)*east;merged['ref_y_m']=(merged.lat_gps-lat0)*north
 merged['time_s']=(merged.timestamp-merged.timestamp.iloc[0])/1e6
 merged['alt_m']=merged.alt_est
 merged['speed_mps']=np.sqrt(merged.vx**2+merged.vy**2+merged.vz**2)
 merged['satellites']=merged.satellites_used
 merged['scenario']=basename
 merged['gps_fix_type']=merged.fix_type
 cols=['time_s','x_m','y_m','alt_m','ref_x_m','ref_y_m','speed_mps','satellites','hdop','jamming_indicator','gps_fix_type','eph','epv','scenario']
 m=merged[cols].replace([np.inf,-np.inf],np.nan)
 for c in cols[:-1]:m[c]=pd.to_numeric(m[c],errors='coerce')
 m.to_csv(data/(basename+'.csv'),index=False,float_format='%.6f')
 dif=np.hypot(m.x_m-m.ref_x_m,m.y_m-m.ref_y_m)
 summary.append({'scenario':group,'source_files':{'global_estimate':file,'gnss':base+'vehicle_gps_position_0.csv','local_velocity':base+'vehicle_local_position_0.csv'},'samples':len(m),'duration_s':round(float(m.time_s.iloc[-1]),2),'median_gps_estimator_disagreement_m':round(float(dif.median()),3),'max_gps_estimator_disagreement_m':round(float(dif.max()),3),'gps_fix_types':sorted(int(x) for x in m.gps_fix_type.dropna().unique())})
(data/'provenance.json').write_text(json.dumps({'dataset_name':'UAV Attack Dataset (user-supplied archive)', 'source_archive':'UAVAttackData.zip','recordings':summary,'processing':'GPS-timestamp rows; nearest estimator/local velocity +/-0.5 s; GPS coordinates scaled from 1e-7 degrees; relative meters via local tangent-plane approximation; no artificial trajectory generation','interpretation':'ref_x_m and ref_y_m represent raw GNSS positions. x_m and y_m represent fused global position estimator. Difference is not independent ground truth; attack labels are directory-level experimental conditions.'},indent=2))
print(json.dumps(summary,indent=2))
