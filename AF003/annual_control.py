"""All catalog candidates at the eastern bearing only. Count once per star."""
import astronomy as a
import math as m
import csv
with open('stars.csv',encoding='utf8') as f:
    stars=[s for s in csv.DictReader(f) if float(s['mag'])<=2.5 and s['id']!='0']
lat,h=map(m.radians,[17.80532,-0.57])
prev={}
crossed=set()
near=set()
for year in range(-1049,-698):
    t=a.Time.Make(year,1,1,0,0,0)
    rot=a.Rotation_EQJ_EQD(t)
    for s in stars:
        key=s['id']
        pos=a.Vector(*[float(s[k])+t.tt/365.25*float(s['v'+k]) for k in 'xyz'],t)
        dec=m.radians(a.EquatorFromVector(a.RotateVector(rot,pos)).dec)
        c=(m.sin(dec)-m.sin(lat)*m.sin(h))/(m.cos(lat)*m.cos(h))
        if abs(c)>1:
            prev.pop(key,None)
            continue
        err=m.degrees(m.acos(c))-101.019
        if abs(err)<=0.5:
            near.add(key)
        if key in prev and prev[key]*err<=0:
            crossed.add(key)
            print(key,s['proper'] or s['bf'],2-year,1-year,'BCE')
        prev[key]=err
print('selected',len(stars),'crossed',len(crossed),'within half a degree',len(near))
