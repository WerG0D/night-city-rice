from PIL import Image,ImageDraw,ImageFont,ImageFilter
import random,math,numpy as np
from pathlib import Path
out=Path(__file__).resolve().parent/'Midnight/contents/ui'
random.seed(873)
R=random.randint
pick=random.choice
W,H=320,90
Y,X=np.mgrid[:H,:W]
p=np.random.default_rng(77).random((H,W))
def rgb(h):return np.array(list(bytes.fromhex(h)),float)
cyan='#33f7ff';pink='#ff398b';violet='#9d6dff';gold='#ffe86d'
r=np.hypot(X-161,2*(Y-22))
haze=np.exp(-((X-154)/95)**2-((Y-50)/22)**2)
sky=rgb('080a23')+haze[:,:,None]*rgb('ce318f')+np.exp(-r[:,:,None]/28)*rgb('10719f')
sky[p>.985]=[133,197,240]
moon=(r<29)
sky[moon]=np.array([125,240,255])*(.80+.20*p[moon,None])
sky[(np.hypot(X-151,2*(Y-18))<26)&moon]=[17,41,81]
im=Image.fromarray(sky.clip(0,255).astype('uint8'))
d=ImageDraw.Draw(im)
# Track actual windows through the drawing order, including occlusion.
windows=Image.new('L',im.size)
wd=ImageDraw.Draw(windows)
def box(x,y,w,h,col,window=False):
 bounds=(x,y,x+w-1,y+h-1)
 d.rectangle(bounds,fill=col)
 wd.rectangle(bounds,fill=255 if window else 0)
def line(x,y,u,v,col):
 d.line((x,y,u,v),fill=col)
 wd.line((x,y,u,v),fill=0)
def tower(x,y,w,layer):
 base=['#723077','#3e215f','#181638','#0a0b20'][layer]
 shade=['#542862','#281947','#10102c','#060819'][layer]
 accent=pick([cyan,'#418aff',pink,'#cd4cfa','#438cff','#ff497c'])
 side=max(2,w//4)
 box(x,y,w,72-y,base)
 box(x,y,side,72-y,shade)
 if w>8:
  box(x+2,y-2,w//2,2,shade)
  a=R(4,10)
  line(x+3,y-a,x+3,y,shade);d.point((x+3,y-a),pink);wd.point((x+3,y-a),0)
  line(x+side,y,x+w-1,y,accent)
  line(x+w-1,y,x+w-1,y+R(4,16),accent)
 if layer>=2:
  for k in range(y+1,71,4):box(x+1,k,side-1,1,'#274378')
  line(x+side,y,x+side,70,'#333679')
 for k in range(y+2,71,2):
  if R(0,12)==1:continue
  tint=pick([accent,'#4668ad','#336499','#4a428a','#77c5ff'])
  for b in range(x+side+1,x+w-1,3):
   if R(0,10)<9:box(b,k,2,1,tint,True)
for layer in range(3):
 x=-3
 while x<320:
  w=R(5,10)+layer*3
  y=R(38,54)+layer*5-int(abs(x-160)*.195)
  tower(x,y,w,layer);x+=w
for x,y,w in [(2,4,28),(26,13,24),(51,24,26),(72,10,16),(84,22,14),(103,34,14),(114,42,10),(130,51,12),(149,45,9),(160,39,14),(177,49,10),(193,34,13),(206,19,17),(220,24,11),(236,9,27),(256,30,14),(268,14,29),(294,3,29)]:
 tower(x,y,w,3)
# rooftop crown and comms spire
for a in (0,5,10):
 line(207+a,19,207+a,11+a%3,cyan)
line(211,7,211,18,'#4771bd'); d.point((211,6),pink)
# Stepped towers, with lit mullions continuing between the office floors.
red='#ff1025';amber='#ff952d';white='#fff6d8'
def facade(center,roof,half,accent,quiet):
 rng=random.Random(center)
 for y in range(roof,70):
  reach=half-(4 if y<roof+3 else 0)+(3 if y>=roof+22 else 0)
  x=center-reach
  box(x-6,y,6,1,'#09091b')
  box(x,y,2*reach+1,1,'#101026')
  for offset in range(-half+2,half,4):
   box(center+offset,y,1,1,'#1a1a35')
  if y%3==0:
   box(x-5,y,4,1,accent if y%12==0 else '#38345f')
  if y%2==0:
   for offset in range(-reach+2,reach-1,3):
    if not quiet(offset,y) and rng.random()<.86:
     box(center+offset,y,2,1,rng.choice(['#335083','#384670',accent,'#39417b']),True)
  if y in (roof,roof+3,roof+22):
   box(x,y,2*reach+1,1,accent if y==roof else '#473b65')
  if y%12<8:box(center+reach,y,1,1,accent)
 for offset in (-half+5,half-5):
  line(center+offset,roof-5,center+offset,roof-1,'#413454')
  box(center+offset,roof-5,1,1,accent)
# The three branches sit just under the split crown of the west tower.
facade(47,10,19,'#c2264a',lambda x,y:(x/16)**2+((y-23)/10)**2<1)
for x in (29,64):
 box(x,6,3,28,'#24142d')
 line(x+1,6,x+1,26,'#af193d')
for x,y in [(37,22),(47,17),(57,22)]:
 for j in range(-2,3):
  dx=[1,3,4,3,1][j+2]
  box(x-dx,y+j,2*dx+1,1,red)
 for offset in (0,1):line(x+offset,y,47+offset,28,red)
box(46,19,3,12,red)
alphabet={
 'B':[30,17,17,30,17,17,30],
 'A':[14,17,17,31,17,17,17], 'R':[30,17,17,30,20,18,17],
 'S':[15,16,16,14,1,1,30], 'K':[17,18,20,24,20,18,17],
 'N':[17,25,25,21,19,19,17], 'G':[15,16,16,23,17,17,14],
 'T':[31,4,4,4,4,4,4], 'O':[14,17,17,17,17,17,14],
 'M':[17,27,21,21,17,17,17], 'I':[7,2,2,2,2,2,7],
 'L':[16,16,16,16,16,16,31], 'E':[31,16,16,30,16,16,31],
 'C':[15,16,16,16,16,16,15], 'H':[17,17,17,31,17,17,17]
}
def word(s,x,y,color,stretch=1,slant=False):
 for letter in s:
  width=3 if letter=='I' else 5
  for row,bits in enumerate(alphabet[letter]):
   for col in range(width):
    if bits & (1<<(width-1-col)):
     box(x+col*stretch+((6-row)//3 if slant else 0),y+row,stretch,1,color)
  x+=width*stretch+2

# Biotechnica: a sprout in two open arcs, set into the upper floors.
leaf='#65ff91';mint='#b0ffbe'
facade(227,13,37,'#249d8d',lambda x,y:(abs(x)<14 and y<30) or 30<=y<=40)
for side in (-1,1):
 for k in range(6):
  dx=[5,8,10,11,11,11][k]
  for yy in (18+k,28-k):
   box(227+side*dx-1,yy,2,1,leaf)
 for row in range(3):
  for level in [0,4]:
   w=[6,4,2][row]
   start=226-w if side<0 else 229
   box(start,19+row+level,w,1,leaf)
box(227,21,1,7,mint)
word('BIOTECHNICA',192,32,mint)
# Kang Tao: orange lightbox with the name stacked in two groups.
box(266,7,35,40,'#100b19')
line(266,7,266,46,amber);line(300,7,300,46,amber)
for k in range(3):
 line(269,8+k*2,273,8+k*2,amber)
 line(293,8+k*2,297,8+k*2,amber)
mask=Image.new('L',(190,96))
ImageDraw.Draw(mask).text((0,0),'康陶',font=ImageFont.truetype('/usr/share/fonts/wenquanyi/wqy-zenhei/wqy-zenhei.ttc',85),fill=255)
mask=mask.crop(mask.getbbox()).resize((31,11)).point(lambda z:255 if z>80 else 0)
im.paste(amber,(268,14,299,25),mask)
line(268,26,298,26,amber)
word('KANG',271,28,amber)
word('TAO',274,37,white)
# Cable runs cross the upper stories in front of the distant office lights.
for x,Y0,X1,Y1 in [(0,5,85,14),(0,10,86,15),(220,16,319,7),(240,19,319,12)]:
 for k in range(x,X1):
  u=(k-x)/(X1-x);y=int(Y0+(Y1-Y0)*u+25*u*(1-u))
  if not (266<=k<=300 and 7<=y<=46) and im.getpixel((k,y)) not in [(255,16,37),(255,149,45),(255,246,216),(255,189,50)]:
   box(k,y,1,1,'#070921')
# suspended expressways
for sign in (1,-1):
 def xx(x):return x if sign==1 else W-1-x
 for h in range(6):line(xx(0),46+h,xx(141),63+h,'#06081a')
 for h,col in [(0,pink if sign==1 else cyan),(4,'#45327b')]:line(xx(0),46+h,xx(141),63+h,col)
 for u in (9,35,64,88,108,126):
  box(xx(u),51+int(u*.12),4,22,'#08091b')
  line(xx(u),51+int(u*.12),xx(u),70,'#413771')
box(0,70,320,20,'#060717')
for x in range(0,320,4):box(x,69,3,1,pick([pink,cyan,violet,'#6484f8']))
im.save(out/'city.png')
pixels=np.asarray(im)
def matches(col):return np.all(pixels==rgb(col[1:]),axis=2)
ara=matches(red)
bio=matches(leaf)|matches(mint)
kang=matches(amber)|matches(white)
visible_moon=moon & (np.hypot(X-151,2*(Y-18))>=26) & np.all(pixels==sky.clip(0,255).astype('uint8'),axis=2)
tags=np.stack([np.asarray(windows),visible_moon*255,ara*64+bio*128+kang*255],axis=2)
Image.fromarray(tags.astype('uint8')).save(out/'lights.png')
# Diffuse only the illuminated architectural details.
emission=Image.fromarray((np.stack([ara,bio,kang],axis=2)*255).astype('uint8')).resize((1280,720))
Image.blend(emission.filter(ImageFilter.GaussianBlur(6)),emission.filter(ImageFilter.GaussianBlur(16)),.42).save(out/'neon.png')
# Low frequency neon illumination, separate from crisp ASCII
arr=np.array(im).astype(float)
light=Image.fromarray((arr*np.clip(arr.max(axis=2,keepdims=True)/160,0,1)).astype('uint8')).resize((1280,720))
Image.blend(light.filter(ImageFilter.GaussianBlur(10)),light.filter(ImageFilter.GaussianBlur(45)),.54).save(out/'glow.png')
atlas=Image.new('L',(128*8,16))
font=ImageFont.truetype('/usr/share/fonts/TTF/JetBrainsMonoNerdFont-Bold.ttf',14)
for k in range(32,127):ImageDraw.Draw(atlas).text((8*k,-2),chr(k),font=font,fill=255)
atlas.convert('RGB').save(out/'glyph.png')
