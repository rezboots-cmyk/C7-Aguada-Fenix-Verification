import astronomy as a, math,csv
from math import *
r=pi/180
phi=17.80532*r
site=a.Observer(17.80532,-91.14111,0)
def T(y):return a.Time.Make(1-y,1,1,0,0,0)
def dec(body,t): return a.Equator(body,t,site,True,True).dec
def az(d,h):return acos((sin(d*r)-sin(phi)*sin(h*r))/(cos(phi)*cos(h*r)))/r
for y in [1000,900,800]:
 ds=[dec(a.Body.Sun,T(y).AddDays(i+.5)) for i in range(440)]
 def gap(A,h):
  adj=[az(d,h)-A for d in ds]
  times=[i+0.5+abs(v/(w-v)) for i,(v,w) in enumerate(zip(adj,adj[1:])) if v*w<0]
  return times[2]-times[1]
 for A in [100.6,101.019]:
  l=-.833;u=6
  for _ in range(24):
   h=(l+u)/2
   if gap(A,h)<130:l=h
   else:u=h
  print(y,A,gap(A,-.833),gap(A,0),gap(A,1),gap(A,2),h)
for A in [101.019,281.019,190.55,10.55]:
 print(A,[degrees(asin(sin(phi)*sin(h*r)+cos(phi)*cos(h*r)*cos(A*r))) for h in [-.57,15.936]])
