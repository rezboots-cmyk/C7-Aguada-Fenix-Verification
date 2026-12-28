import astronomy as a, math,csv
from math import *
r=pi/180
phi=17.80532*r
site=a.Observer(17.80532,-91.14111,0)
def T(y):return a.Time.Make(1-y,1,1,0,0,0)
def dec(body,t): return a.Equator(body,t,site,True,True).dec
def az(d,h):return acos((sin(d*r)-sin(phi)*sin(h*r))/(cos(phi)*cos(h*r)))/r
def dates(y,ds,A,h):
 adj=[az(d,h)-A for d in ds]
 times=[i+0.5+abs(v/(w-v)) for i,(v,w) in enumerate(zip(adj,adj[1:])) if v*w<0]
 return [str(T(y).AddDays(floor(t)))[:13] for t in times],round(times[-1]-times[0],2)
for y in [1050,1000,900,800,700]:
 ds=[dec(a.Body.Sun,T(y).AddDays(i+.5)) for i in range(366)]
 print(y,*(dates(y,ds,A,h) for A,h in [(100.6,-.833),(101.019,-.833),(101.019,0),(101.019,1)]),[round(az(d,-.833),2) for d in [max(ds),min(ds)]])
stars=[s for s in csv.DictReader(open("stars.csv",encoding="utf8")) if float(s['mag'])<=2.5 and s['id']!='0']
for y in [1000,900,800]:
 t=T(y);rot=a.Rotation_EQJ_EQD(t);matches=[]
 for s in stars:
  v=a.Vector(*[float(s[k])+t.tt/365.25*float(s['v'+k]) for k in 'xyz'],t)
  d=a.EquatorFromVector(a.RotateVector(rot,v)).dec
  if abs(d)>71:continue
  A=az(d,-.57)
  if min(abs(A-101.019),abs(A-78.981))<2:matches.append((s['proper'] or s['bf'],round(A,2),round(360-A,2)))
 print(y,len(stars),matches)
print('start',flush=True)
body=a.Body.Uranus;hits=[];low=180;high=0
for i in range(0,round(T(700).ut-T(1050).ut),5):
 t=T(1050).AddDays(i+.5);A=az(dec(body,t),-.57); low=min(A,low);high=max(A,high)
 for aim in [101.019,78.981]:
  if abs(A-aim)<.5:hits.append((aim,str(t)[:13],round(A,3),round(a.Elongation(body,t).elongation,1)))
print(low,high)
for aim in [101.019,78.981]:
 l=[z for z in hits if z[0]==aim and z[3]>150];print(aim,len(l),sorted(set(z[1][:7] for z in l)),l[:2])
