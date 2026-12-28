"""Annual geometric rising bearings, January 1 at 00 UT. Years use astronomical numbering."""
import astronomy as a
import math as m
import csv
import sys

with open('stars.csv',encoding='utf8') as f:
    star=next(s for s in csv.DictReader(f) if s['proper']=='Dschubba')
lat=m.radians(17.80532)
out=csv.writer(sys.stdout,lineterminator='\n')
out.writerow(['year_astronomical','altitude_deg','azimuth_deg','residual_deg'])
for year in [*range(-1049,-698),2026]:
    t=a.Time.Make(year,1,1,0,0,0)
    pos=a.Vector(*[float(star[k])+t.tt/365.25*float(star['v'+k]) for k in 'xyz'],t)
    dec=m.radians(a.EquatorFromVector(a.RotateVector(a.Rotation_EQJ_EQD(t),pos)).dec)
    for altitude in [-0.57,0,0.5,1,2]:
        h=m.radians(altitude)
        az=m.degrees(m.acos((m.sin(dec)-m.sin(lat)*m.sin(h))/(m.cos(lat)*m.cos(h))))
        out.writerow([year,altitude,round(az,7),round(az-101.019,7)])
