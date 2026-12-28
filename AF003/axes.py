from PIL import Image
import numpy as np
a=np.array(Image.open('map.jpg')).min(axis=2)
y,x=np.where(a>239)
x=x*2048/3435;y=y*2048/3435
for i,(u,v,m,b,start,end) in enumerate([(y,x,-.1876,1505,30,1415),(x,y,.194,743,300,1600)]):
 for tol in [9,5,2.5,1.6]:
  k=(u>start)&(u<end)&(abs(v-m*u-b)<tol)
  m,b=np.polyfit(u[k],v[k],1)
  print(i,sum(k),m,b,np.degrees(np.arctan(abs(m))))
