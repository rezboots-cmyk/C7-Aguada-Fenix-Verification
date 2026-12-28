import astronomy as a, csv, math
with open('stars.csv',encoding='utf8') as f:
 stars=[s for s in csv.DictReader(f) if float(s['mag'])<=2.5 and s['id']!='0']
angles=[]
p,h=map(math.radians,[17.80532,-.57])
for y in [1000,900,800]:
 t=a.Time.Make(1-y,1,1,0,0,0)
 rot=a.Rotation_EQJ_EQD(t)
 for s in stars:
  v=a.Vector(*[float(s[k])+t.tt/365.25*float(s['v'+k]) for k in 'xyz'],t)
  d=a.EquatorFromVector(a.RotateVector(rot,v)).dec
  if abs(d)>71:continue
  A=math.degrees(math.acos((math.sin(math.radians(d))-math.sin(p)*math.sin(h))/(math.cos(p)*math.cos(h))))
  angles.extend([A,180-A])
  if s['proper']=='Dschubba':print(y,A,A-101.019)
print(len(stars),'catalog targets')
dist=[min(abs(i/100-A) for A in angles) for i in range(6000,12001)]
for tol in [.1,.25,.5,1,2]:
 n=sum(d<=tol for d in dist)
 print(tol,n,len(dist),n/len(dist))
