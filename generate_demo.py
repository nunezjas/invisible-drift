"""Create clearly synthetic demonstration logs. Never label these as recorded attacks."""
import csv, math, pathlib
out=pathlib.Path(__file__).parent/'data'
out.mkdir(exist_ok=True)
for scenario in ('baseline','illustrative_spoof'):
    with (out/f'{scenario}.csv').open('w',newline='') as f:
        w=csv.writer(f)
        w.writerow(['time_s','x_m','y_m','alt_m','ref_x_m','ref_y_m','ref_alt_m','speed_mps','satellites','hdop','scenario'])
        for t in range(181):
            refx=1.55*t
            refy=34*math.sin(t/32)+.12*t
            alt=18+7*math.sin(t/45)+min(15,t*.11)
            noise=0.55*math.sin(t*.4)
            drift=0 if scenario=='baseline' else max(0,t-58)*.24
            x=refx+noise+drift
            y=refy+0.35*math.cos(t*.29)+drift*.48
            z=alt+.2*math.sin(t*.3)
            speed=math.hypot(1.55+.7*math.cos(t/32),34/32*math.cos(t/32)+.12)
            sats=14-(3 if scenario!='baseline' and t>85 else 0)+round(.8*math.sin(t/19))
            hdop=0.75+(0.8 if scenario!='baseline' and t>70 else 0)+.13*math.sin(t/16)
            w.writerow([t,round(x,4),round(y,4),round(z,4),round(refx,4),round(refy,4),round(alt,4),round(speed,4),sats,round(hdop,3),scenario])
print('Created demonstration data')
