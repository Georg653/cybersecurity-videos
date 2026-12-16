from pathlib import Path
from PIL import Image,ImageDraw,ImageFont,ImageChops,ImageFilter
import numpy as np,subprocess as sp,sys
from math import *
from functools import lru_cache
from contextlib import contextmanager
W=(235,239,235);C=(109,246,177);M=(140,155,147);G=(58,72,65);K=(4,6,6);R=(255,124,111)
def sat(x):return max(0,min(1,x))
def e(a,b):
 z=sat((t-a)/(b-a));return z*z*(3-2*z)
def mix(a,b,u):return a+(b-a)*u
def ler(a,b,u):return tuple(round(mix(x,y,u)) for x,y in zip(a,b))
def path(points):
 v=points[0][1]
 for (a,x),(b,y) in zip(points,points[1:]):v+=(y-x)*e(a,b)
 return v
@contextmanager
def g(x=0,y=0,z=1,opacity=1):
 global X,Y,Z,A
 old=X,Y,Z,A
 X+=x*Z;Y+=y*Z;Z*=max(z,.001);A*=sat(opacity)
 yield
 X,Y,Z,A=old
def xy(x,y):return round(X+x*Z),round(Y+y*Z)
def col(c):return c if A>.999 else tuple(round(k*A) for k in c)
def L(p,c=W,w=1.6):
 if A<.01:return
 d.line([xy(x,y) for x,y in p],col(c),max(1,round(w*Z)),joint='curve')
def P(p,c):
 d.polygon([xy(x,y) for x,y in p],col(c))
def B(x,y,w,h,r=0,c=W,l=1.5,fill=K):
 if A<.01:return
 d.rounded_rectangle([xy(x-w/2,y-h/2),xy(x+w/2,y+h/2)],max(0,r*Z),fill=col(fill) if fill else None,outline=col(c),width=max(1,round(l*Z)))
def O(x,y,r,c=W,w=0,fill=K):
 if A<.01:return
 d.ellipse([xy(x-r,y-r),xy(x+r,y+r)],fill=col(c if not w else fill) if fill else None,outline=col(c),width=max(1,round(w*Z)))
@lru_cache(None)
def font(f,n):
 fallback={'consola':'DejaVuSansMono','consolab':'DejaVuSansMono-Bold','georgia':'DejaVuSerif'}.get(f,'DejaVuSans-Bold')
 for name in (f+'.ttf',fallback+'.ttf'):
  for folder in (Path(__file__).parent/'fonts',Path('C:/Windows/Fonts'),Path('/usr/share/fonts/truetype/dejavu'),Path('.')):
   try:return ImageFont.truetype(str(folder/name),n)
   except OSError:pass
 raise OSError('Install DejaVu fonts or add '+fallback+'.ttf to studio/fonts')
def T(x,y,s,n=18,c=W,f='segoeuib'):
 if A<.01 or n*Z<3:return
 d.text(xy(x,y),s,font=font(f,round(n*Z)),fill=col(c),anchor='mm')
def dash(a,b,y,c=G):
 for x in range(int(a),int(b),10):L([(x,y),(x+5,y)],c,1)
def shine(x,y,r,u):
 for k in range(10):
  a=k*pi/5;L([(x+h*cos(a),y+h*sin(a)) for h in [r+u*15,r+u*15+11*sin(pi*u)]],ler(K,C,sin(pi*u)),1.3)
Yg,Xg=np.mgrid[:960,:540].astype('f')
v=np.exp(-((Xg-270)**2+(Yg-456)**2)/60800)
bg=Image.fromarray(np.clip(np.array([5,6,7])+v[:,:,None]*[13,15,14]+np.random.default_rng(16).normal(0,1.36,v.shape)[:,:,None],0,255).astype('uint8')).resize((1080,1920))
rain=Image.new('RGB',(1080,3600));rd=ImageDraw.Draw(rain)
rng=np.random.default_rng(411)
for x in [20,62,107,153,213,284,365,466,589,702,802,873,932,984,1033,1063]:
 side=abs(x-540)/540
 y=-300+int(rng.integers(300))
 while y<3600:
  n=int(rng.integers(7,22))
  for j in range(n):
   lum=int((13+32*side**2)*(.33+.67*j/n))
   if rng.random()>.13:rd.text((x,y),str(rng.integers(2)),(lum,lum,lum),font('consola',21))
   y+=26
  y+=int(rng.integers(142,533))
rainloop=Image.new("RGB",(1080,7200))
rainloop.paste(rain)
rainloop.paste(rain,(0,3600))
def gate(a,b,r=.36):return e(a,a+r)*(1-e(b-r,b))
def disguise(x,y,s):
 with g(x,y,s):
  P([(-37,0),(-24,-43),(-12,-47),(9,-41),(25,-45),(38,0)],K)
  L([(-37,0),(-24,-43),(-12,-47),(9,-41),(25,-45),(38,0)],W,3)
  L([(-32,-12),(33,-12)],C,7);B(0,0,113,8,4,W,2,K)
  for k in [-18,18]:
   O(k,22,14,W,2.7);L([(k-7,22),(k,15)],M,2)
  L([(-5,21),(0,18),(5,21)],W,3)
def actor(x,z,hat):
 def peak(a,b):return sin(pi*sat((t-a)/(b-a)))
 def pose(*ranges):return max(gate(a,b,min(.32,(b-a)*.39)) for a,b in ranges)
 front=pose((0,.93),(2.6,4.76),(7.54,8.52),(11.3,12.44),(19.2,21.52),(24.8,25.9),(32.13,32.98),(36.52,37.66),(41.1,42.59),(45.22,46.56),(51.08,52.07),(53.54,57))
 turn=pose((4.38,5.25),(15.08,16.59),(42.7,43.68))
 face=(1-front)*(1-2*turn)
 shock=pose((18.84,20.28),(54.13,55.55))
 laugh=pose((3.47,4.39))
 shrug=pose((2.61,3.54),(7.66,8.57),(11.39,12.32),(20.78,21.6),(36.54,37.69),(54.46,57))
 think=pose((.04,.8),(14.16,15.1),(20.15,20.94),(25.17,27.7),(34.95,36.64),(46.97,48.16))
 point=pose((1.57,2.44),(6.1,7.53),(8.64,10.96),(12.48,13.59),(17.67,18.86),(22.55,24.78),(28.75,30.19),(31.11,32.01),(33.22,34.49),(38.33,40.46),(44.18,45.21),(48.25,50.28),(52.2,53.35))
 salute=pose((1.07,1.96),(16.6,17.74),(45.42,46.37),(53.62,54.32))
 tap=sum(peak(a,a+.33) for a in [7.03,9.12,10.68,12.98,29.3,33.69,48.47,49.12,49.78])
 walk=pose((4.39,5.51),(13.06,14.54),(15.18,16.96),(27.92,29),(38.03,39.83),(42.68,43.93),(51.43,53.28))
 hop=peak(18.86,19.37)*17+peak(53.78,54.25)*10
 x+=-20*gate(38,41.25,.55)-13*gate(14,16.3,.52)-16*gate(18.9,21.41,.4)+10*peak(6.1,7.77)-9*peak(54,55.5)
 lean=face*(3+4*think+point*3)-8*shock+2*laugh*sin(20*t)
 stride=sin(t*10.7)*walk
 ink=(14,21,24);jade=(46,152,119);slate=(54,71,74)
 def stroke(pts,c,w):
  L(pts,c,w)
  for a,b in pts:O(a,b,w/2,c)
 def hand(side):
  a=side
  fore=a*face
  ex=a*20;ey=-39;hx=a*19+stride*12*a;hy=-25
  def to(p,b,c,h,j):
   nonlocal ex,ey,hx,hy
   ex=mix(ex,b,p);ey=mix(ey,c,p);hx=mix(hx,h,p);hy=mix(hy,j,p)
  to(walk,18*a,-41-4*stride*a,14*a+stride*a*16,-28-7*stride*a)
  to(shock,a*24,-45,a*27,-61)
  to(shrug,a*26,-42,a*41,-53+sin(t*6)*2)
  to(laugh,a*20,-36,a*6,-40)
  if side==1:
   to(think,23,-42,13,-63)
   to(point,29,-54-6*point,42+5*tap,-71-5*tap+3*sin(t*5))
   to(salute,31,-63,24,-89)
  else:
   to(max(point,think),-24,-38,-14,-32)
  pts=[(a*13,-54),(ex,ey),(hx,hy)]
  stroke(pts,ink,13);stroke(pts,C if fore>=0 else jade,9)
  O(hx,hy,6,ink);O(hx,hy,4.6,W)
  if point>.65 and side==1 and salute<.1:stroke([(hx,hy),(hx+4*point,hy-6*point)],W,3)
  if shrug>.65:stroke([(hx-a*4,hy),(hx+a*4,hy)],W,5)
 with g(x,618-hop,z*1.04):
  for a in [-1,1]:
   heel=a*(9+stride*9);lift=max(0,a*cos(10.7*t))*walk*7+hop*.19
   stroke([(a*8,-29),(a*8+4*walk,-16-lift*.6),(heel,-6-lift)],W,10)
   B(heel+2*face,-5-lift,17,9,4,C,1.6,ink)
   L([(heel-7+2*face,-1-lift),(heel+7+2*face,-1-lift)],W,2)
  bob=-3*abs(stride)+1.2*sin(3.55*t)+laugh*3*sin(20*t)+3*peak(18.72,18.93)
  with g(lean*.53,bob):
   B(-19*face,-43,18+10*(1-abs(face)),34,7,W,1.5,ink)
   B(-21*face,-40,12,16,3,M,1,slate)
   B(0,-42,37,43,11,ink,2,C)
   B(0,-28,28,8,3,jade,1,jade)
   L([(-7,-30),(-4,-36),(7,-36),(10,-30)],ink,1.4)
   B(0,-59,41,12,6,ink,1.5,jade)
   for a in [-1,1]:L([(4*face+a*4,-55),(4*face+a*5,-47)],ink,1.4)
   hand(-1)
   with g(lean*.53,-1.7*think+1.9*sin(t*2.7)*front):
    # face and eyes shift from profile to front
    B(0,-81,48,42,18,ink,2,W)
    fx=face*9;fy=-79-3*point+2*think
    blink=max(peak(b,b+.14) for b in [.62,4.52,6,9.65,14.08,17.63,21.48,24.12,28.28,31.87,34.52,37.13,43.95,47.23,51.25,55.66])
    for a in [-1,1]:
     xx=fx+a*(9-2*abs(face))
     if hat>.5:O(xx,fy,8.2,ink);O(xx,fy,6.6,W)
     if laugh>.45:L([(xx-3,fy),(xx,fy-2),(xx+3,fy)],ink,2)
     else:B(xx+face,fy,4.5,max(1.7,8*(1-blink)),2,ink,1,ink)
    if hat>.5:L([(fx-3,fy),(fx+3,fy)],ink,2)
    if shock>.27 or laugh>.4:O(fx,-67,3.3,ink)
    else:L([(fx-4,-68),(fx,-66),(fx+4,-68-1.6*front)],ink,1.6)
    if hat<.65:
     B(0,-99,48,20,10,C,1,C);B(face*9,-91,52,6,3,ink,1.4,C)
     L([(fx-3,-106),(fx,-103),(fx,-95)],jade,2)
    if hat>.02:
     with g(0,-91-64*(1-hat),1,hat):
      P([(-21,0),(-15,-22),(-4,-19),(14,-23),(21,0)],ink)
      L([(-21,0),(-15,-22),(-4,-19),(14,-23),(21,0)],W,2)
      L([(-18,-6),(18,-6)],C,4);B(0,0,62,4,2,W,1,W)
   hand(1)
  if shock>.05:
   with g(0,-124,1,shock):
    for k in [-1,0,1]:L([(k*11,0),(k*16,-10)],C,2.6)

def browser(x,y,w,h,private):
 with g(x,y):
  B(0,0,w,h,min(13,h/2),W,1.9)
  if h>40:
   L([(-w/2,-h/2+34),(w/2,-h/2+34)],M,1)
   for k in range(3):O(17-w/2+k*11,18-h/2,2.8,C if k==0 else M)
   if w>185:
    B(3,17-h/2,w-125,17,7,G,1)
    if private:disguise(0,18-h/2,.16)
    else:B(0,17-h/2,73,2,1,M)
   x=w/2-19;y=17-h/2
   for a in [-1,1]:L([(x-4,y-a*4),(x+4,y+a*4)],W,1.5)
def pointer(x,y,p=1):
 with g(x,y,p):
  a=[(0,0),(2,30),(10,22),(17,35),(22,32),(16,19),(28,19),(0,0)]
  P(a,K);L(a,W,1.7)
def finger(x,y,s,v=1,scan=0):
 with g(x,y,s):
  for j in range(12):
   r=9+7*j
   a=-1.42+.18*sin(j*2.7);b=pi+1.38-.12*cos(j*2.7)
   points=[]
   for k in range(108):
    q=mix(a,b,k/107)
    yy=-1.09*r*sin(q)
    xx=.87*r*cos(q)+13*sin(yy/41+.45)-4
    points.append((xx,yy))
   n=int(108*sat(v*1.52-.046*j))
   gap=[21,66,79,42,30,58][j%6]
   if n>1:
    c=C if j%4 else W
    if j%3!=1:
     L(points[:min(n,gap)],c,3)
     if n>gap+6:L(points[gap+5:n],c,3)
    else:L(points[:n],c,3)
  if scan:
   h=179*scan-90;L([(-100,h),(100,h)],W,1.6)
def symbol(k):
 if k==0:
  B(0,-6,82,52,4,W,2);L([(0,20),(0,31)],W,3);L([(-19,31),(19,31)],W,3)
  L([(-28,9),(28,-21),(15,-21)],C,2);L([(28,-21),(28,-10)],C,2)
 elif k==1:
  for a in [-1,1]:
   for b in [-1,1]:B(16*a,16*b,27,27,4,C if a==b else W,2)
 elif k==2:
  O(0,0,34,W,2)
  for j in range(12):O(28*sin(j*pi/6),28*cos(j*pi/6),1.2,M)
  L([(-12,-9),(0,0),(22*sin(4*t),-22*cos(4*t))],C,2.6)
 elif k==3:T(0,-4,'Aa',56,C,'georgia' if int(t*3)%2 else 'arialbd')
 else:
  B(0,0,81,62,4,W,2);O(15,-13,7,C)
  L([(-39,21),(-16,-9),(4,14),(15,5),(38,28)],W,2)
def token(x,y,z,c=C):
 with g(x,y,z):
  B(0,0,43,33,4,c,1.5);L([(-20,-8),(20,-8)],c,1)
  O(-14,-12,1,c);O(-9,-12,1,c);O(0,4,5,c,1.3)
def main():
 fade=1-e(55.85,56.46)
 with g(opacity=fade):
  dash(-40,590,620,M)
  x=path([(0,134),(3,113),(5.5,83),(12.9,82),(14.6,151),(16.9,85),(21.2,87),(23.2,80),(27.8,94),(29.2,85),(37.9,81),(40,107),(42.7,103),(44,84),(51.4,88),(53.4,125)])
  sz=path([(0,1.69),(4.1,1.52),(5.7,1.04),(13.7,1.04),(15.2,1.33),(17.2,1.07),(26,1.13),(29,1.03),(45,1.02),(51.5,1.03),(54,1.49)])
  arm=.46+.36*sin(t*2.2)+.18*sin(t*4.4)
  hat=e(1.27,1.54)*(1-e(4.26,4.74))+e(16.74,17.42)
  walk=gate(4.64,5.75)+gate(13,16.98,.6)+gate(51.5,53.42)
  if t<5.64:
   p=e(4.68,5.6)
   with g(337,443,1,1-p):
    with g(0,0,1,1-e(1.17,1.42)):
     a=e(.78,1.52);disguise(-202*a,38*a,1.43-.55*a)
    with g(0,0,1,e(1.08,1.68)):
     T(0,-28,'ИНКОГНИТО',24,C)
     T(0,13,'АНОНИМНОСТЬ?',21,W)
     v=e(3.47,3.83)
     if v:L([(-100,22),(mix(-100,100,v),mix(22,4,v))],R,3)
  if 4.65<t<14.14 or 16.09<t<23.33:
   again=t>15
   q=gate(16.09,23.33,.68) if again else gate(4.65,14.14,.65)
   with g(310,451,1,q):
    browser(0,0,327,251*q+1,again)
    if not again:
     with g(0,0,1,gate(5.18,7.99,.47)):
      for j in range(3):B(-54,-44+j*24,137-j*23,6,2,M,1,M)
      with g(83,-23,.86):symbol(4)
      B(0,67,252,31,7,G);T(0,66,'ВОЙТИ',14,C)
     if 7.57<t<13.45:
      for j,(a,name) in enumerate([(7.7,'Регистрация'),(8.99,'Почта'),(10.49,'Необязательные куки')]):
       y=-44+60*j;v=e(a,a+.36)
       with g(-9*(1-v),y,1,v*(1-e(13.01,13.43))):
        T(-19,0,name,17,W);O(122,0,11,M,1.3)
        r=e(a+.34,a+.57)
        if r:
         for k in [-1,1]:L([(116,-6*k),(116+12*r,k*mix(-6,6,r))],R,2)
      if t>11.25:pointer(123+25*e(12.58,13.35),77-185*e(12.58,13.35),.76)
    else:
     with g(0,15,1,gate(16.44,19.1,.39)):
      disguise(0,0,1.16)
     with g(0,10,1,gate(18.68,21.15,.34)):
      T(0,-20,'С ВОЗВРАЩЕНИЕМ!',21,C)
      T(0,21,'Знакомый браузер',16,M)
     with g(0,16,1,gate(20.74,22.69,.34)):
      T(0,-9,'?',79,W)
      shine(0,-1,50,e(21,21.5))
  if 13.45<t<16.83:
   with g(316,456,.8+.2*e(13.45,14.1),gate(13.45,16.83,.56)):
    O(0,0,81,W,2)
    for j in range(12):O(69*sin(j*pi/6),69*cos(j*pi/6),2,M)
    v=2*pi*e(13.96,15.78)
    L([(41*sin(v),-41*cos(v)),(0,0),(58*sin(2*v),-58*cos(2*v))],C,3)
    T(18,113,'НА СЛЕДУЮЩИЙ ДЕНЬ',15,W)
  if 22.38<t<29.45:
   v=e(22.38,23.14);k=e(28.24,29.45)
   with g(309,454,1-k*.7,v*(1-k)):
    finger(0,0,1.3,e(22.56,24.51),e(25.46,27.7) if 25.46<t<27.7 else 0)
    with g(0,0,1,gate(22.7,25.79)):
     T(0,-163,'FINGERPRINTING',22,W,'consolab')
    with g(0,0,1,e(25.46,25.97)):
     T(0,-170,'ЦИФРОВОЙ ОТПЕЧАТОК',20,C)
     T(0,146,'БРАУЗЕРА',19,W)
  if 28.41<t<41.36:
   a=[28.54,30.39,31.89,33.08,34.74,38.69]
   for j,name in enumerate(['ЭКРАН','СИСТЕМА','ЧАСОВОЙ ПОЯС','ШРИФТЫ','ГРАФИКА']):
    if t<a[j]:continue
    q=e(a[j],a[j]+.49);r=e(a[j+1]-.1,a[j+1]+.5);z=e(39.35+.095*j,40.44+.095*j)
    xx=mix(308,150+68*j,r);yy=mix(437,562,r)
    with g(mix(xx,306,z),mix(yy+25*(1-q),452,z),(.64+.36*q)*mix(1.65,.53,r)*(1-.89*z),q*(1-z)):
     symbol(j)
    with g(307,308,1,q*(1-r)):
     T(0,0,name,20,C)
    if j==4 and t>36.2:
     with g(307,437,1,gate(36.2,38.98,.42)):
      for m in range(6):
       for n in range(4):
        h=e(36.28+.09*(m+n),36.76+.09*(m+n))
        if h:B((m-2.5)*16,(n-1.5)*16,14*h,14*h,1,C if n>=2+sin(m*2) else W,1,C if n>=2+sin(m*2) else K)
  if 39.96<t<43.74:
   r=e(42.59,43.74)
   with g(306,451,1-r*.76,1-r):
    finger(0,0,1.26,e(39.96,41.25))
    with g(0,141,1,e(41.07,41.49)):T(0,0,'ID  7F–42',20,C,'consolab')
  if 42.78<t<46.99:
   q=e(42.78,43.46)
   for j in range(7):
    for k in range(7):
     if j==3 and k==3:continue
     m=abs(j-3)+abs(k-3)
     with g(opacity=e(42.84+m*.074,43.32+m*.074)*(1-e(44.57+(6-m)*.18,45.21+(6-m)*.18))):
      token(306+(j-3)*49,449+(k-3)*43,.85,M)
   with g(306,449,1,1-e(46.29,46.94)):
    token(0,0,1+2*e(45.47,46.27),C)
    with g(opacity=e(45.82,46.23)):T(0,95,'7F–42',19,C,'consolab')
  if t>46.15:
   q=e(46.15,46.83);r=e(51.34,52.46)
   with g(308,451,1,q*(1-r)):
    browser(0,0,304,258,True)
    T(0,-64,'ИСТОРИЯ',16,M)
    for j in range(4):
     v=1-e(48.31+j*.36,48.81+j*.36)
     with g(0,-20+32*j,1,v):
      O(-107,0,6,C,1.6);B(-84+v*(155-12*j)/2,0,v*(155-12*j),4,2,M,1,M)
    with g(opacity=e(49.93,50.43)):T(0,24,'ПУСТО',26,C)
   with g(331,451,1,r):
    finger(0,-13,1.13,e(51.4,52.68))
    T(0,102,'ID  7F–42',19,C,'consolab')
    with g(0,-157,1,e(53.36,53.79)):T(0,0,'С ВОЗВРАЩЕНИЕМ!',20,W)
    if t>54.35:shine(0,-11,110,e(54.35,55.25))
  actor(x,sz,hat)
def frame(f):
 global d,t,X,Y,Z,A,canvas
 t=f/30;im=Image.new('RGB',bg.size);canvas=im;d=ImageDraw.Draw(im)
 zoom=path([(0,1.08),(3.62,1.15),(5.4,1),(12.9,1.06),(14.6,1.11),(16.8,1),(20.8,1.08),(23.58,1.03),(28.3,1.11),(29,1.01),(38.55,1.05),(41.1,1.12),(43.48,.99),(46.42,1.04),(52,1.02),(55.85,1.1)])
 Z=zoom*2;X=540-270*Z;Y=960-476*Z;A=1
 main()
 off=(1670-round(f*.96))%3600
 im=ImageChops.add(im,rainloop.crop((0,off,1080,off+1920)))
 glow=im.resize((216,384),Image.Resampling.BILINEAR)
 haze=ImageChops.add(glow.filter(ImageFilter.GaussianBlur(1.45)).point(lambda x:x*.39),glow.filter(ImageFilter.GaussianBlur(6)).point(lambda x:x*.45))
 return ImageChops.add(ImageChops.add(bg,im),haze.resize(bg.size,Image.Resampling.BILINEAR))


# Change the timeline in main(), actor() and frame() for each new story.
DURATION=56.5
DEMO=[.62,2.95,3.8,9.3,15.9,19.1,26.4,32.4,35.9,39.2,43.98,54.7]
