from PIL import Image, ImageFilter, ImageOps
import numpy as np,resvg_py,io,random,math
from scipy import ndimage as ndi
from math import sin,cos,pi
from pathlib import Path
S=1.6
W,H=int(1600*S),int(900*S)
def rgba(c):
 return tuple(bytes.fromhex(c))
def C(a,b):return b if night else a
def mix(a,b,t):return bytes(int(x*(1-t)+y*t) for x,y in zip(rgba(a),rgba(b))).hex()
def color(c):return 'none' if not c else 'url(#'+c[1:]+')' if c.startswith('@') else '#'+c
def grad(id,colors,mode='v'):
 global defs
 typ='radialGradient' if mode=='r' else 'linearGradient'
 dr={'v':'x2="0%" y2="100%"','h':'x2="100%" y2="0%"','d':'x2="80%" y2="100%"','r':''}[mode]
 s='<'+typ+' id="'+id+'" '+dr+'>'
 for i,c in enumerate(colors):
  c,_,op=c.partition(':')
  s+=f'<stop offset="{i/(len(colors)-1)}" stop-color="#{c}" stop-opacity="{op or 1}"/>'
 defs+=s+'</'+typ+'>'
def add(s):q.append(s)
def el(shape,fill='',stroke='',sw=1,o=1):
 add(f'<{shape} fill="{color(fill)}" stroke="{color(stroke)}" stroke-width="{sw}" opacity="{o}"/>')
def r(x,y,w,h,f,s='',sw=1,a=0,o=1):el(f'rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{a}"',f,s,sw,o)
def e(x,y,w,h,f,s='',sw=1,o=1):el(f'ellipse cx="{x}" cy="{y}" rx="{w}" ry="{h}"',f,s,sw,o)
def p(d,f='',s='',sw=1,o=1):el(f'path d="M{d}"',f,s,sw,o)
def start(x=0,y=0,angle=0,scale=1,o=1):add(f'<g transform="translate({x} {y}) rotate({angle}) scale({scale})" opacity="{o}">')
def end():add('</g>')
def flush(blur=0):
 global canvas
 svg=f'<svg width="{W}" height="{H}" viewBox="0 0 1600 900" xmlns="http://www.w3.org/2000/svg" stroke-linecap="round" stroke-linejoin="round"><defs>{defs}</defs>'+''.join(q)+'</svg>'
 layer=Image.open(io.BytesIO(resvg_py.svg_to_bytes(svg_string=svg,skip_system_fonts=True))).convert('RGBA')
 if blur:layer=layer.filter(ImageFilter.GaussianBlur(S*blur))
 canvas.alpha_composite(layer);q.clear()
def noise(x,y):
 return np.array(Image.fromarray(rng.normal(size=(y,x)).astype('f')).resize((W,H),Image.Resampling.BICUBIC))
def star(x,y,w,c,o=1):
 start(x,y,0,w,o);p('0 -1 Q.1 -.15 .76 0 Q.1 .14 0 1 Q-.1 .14 -.76 0 Q-.1 -.15 0 -1',c);end()
def glow(x,y,radius,c='@shine',o=1):e(x,y,radius,radius,c,o=o)
def sky():
 global canvas
 grad('sky',C(['647ea4','95adc5','b7c7d3','dcd3cf','c7c1c2','889aa5'],['0b102b','171d45','272856','484074','87668a','474876']))
 grad('shine',['ffefba:.95','ffbf72:.4','ff9148:.11','fd8950:0'],'r')
 grad('ice',['ffffff:.96','ccdfff:.45','99dfff:.12','96c8ff:0'],'r')
 r(0,0,1600,900,'@sky');flush()
 a=np.array(canvas).astype('f')
 xx,yy=np.meshgrid(np.arange(W,dtype='f')/S,np.arange(H,dtype='f')/S)
 mist=sum(noise(9*i,19*i)*i**-.64 for i in [1,2,4,8,16,32,64])
 if night:
  neb=np.exp(-((yy-435+xx*.32+mist*25)/90)**2)
  b=np.maximum(0,1.1+mist*.56)*neb
  a[:,:,:3]+=b[:,:,None]*[23,13,32]
 else:
  for h in [240,385,497]:
   b=np.clip((yy-h+mist*21+48*np.sin(xx/200+h))/42,0,1)*np.clip((h+135-yy)/130,0,1)
   a[:,:,:3]+=b[:,:,None]*[26,21,14]
 canvas=Image.fromarray(np.uint8(a.clip(0,255)))
 if night:
  for i in range(1600):
   x,y=U(160,1340),U(0,520);sz=U(.18,1.18)
   if 535<x<1040 and y>295:sz*=.44
   e(x,y,sz,sz,choice(['f9d8b3','bceafa','e7d2ff']),o=U(.27,1))
   if i%29==0:glow(x,y,12,'@ice',.57);star(x,y,U(2,5),'fffffa')
  for i in range(1600):
   x=U(180,1200);y=435-x*.32+R.gauss(0,50);sz=U(.1,.65)
   e(x,y,sz,sz,'ede3ff',o=U(.2,.9))
  grad('planet',['ffe4bc','e8b4bc','977eb0','5d5590','363764','262654'],'d')
  start(473,265,-22,1,.92);glow(0,0,233,'@ice',.28)
  for j in range(28):
   t=U(140,221);p(f'{-t} 0 A{t} {t*.17} 0 0 1 {t} 0','','ecd7ce',U(.3,2),U(.12,.53))
  e(0,0,101,101,'@planet','edcecc',.9);p('-101 0 A101 101 0 0 1 50 -87','','ffebbe',2)
  for j in range(72):
   t=U(140,221);p(f'{-t} 0 A{t} {t*.17} 0 0 0 {t} 0','',choice(['eddcdc','fee7bb','ded2fc']),U(.2,1.55),U(.18,.75))
  end()
  for x,y in [(946,169),(843,115)]:
   p(f'{x} {y} l130 -56','', 'c1d6ff',.7,.55);star(x,y,3,'ffffff');glow(x,y,8,'@ice')
 else:
  e(442,259,89,89,'e7e1d8',o=.23);p('354 268 A89 89 0 0 1 485 181','','f8efd9',1.3,.54)
  for x,y,s in [(507,323,1),(534,310,.67),(555,316,.4),(976,245,.68),(993,235,.47)]:
   start(x,y,0,s);p('-10 -3 Q-3 -3 0 2 Q4 -5 12 -5 Q4 -3 0 5 Z','5f7392');end()
 flush()
 for j in range(5):
  pts=[];ys=[]
  cl=C(['a3b2c1','879eb4','728ca4','526d81','324d67'],['484473','343961','292c52','1b2344','131932'])[j]
  z=np.zeros(1601)
  for k in [10,20,65,160,400]:
   z+=np.interp(np.arange(1601),np.linspace(0,1600,k),rng.normal(0,33*(10/k)**.78,k))
  for x in range(0,1601,2):
   y=562+j*48-abs(x-773)*(.31+.018*j)+z[x]+12*sin(x/41+j)
   pts.append(f'{x} {y:.1f}');ys.append(y)
  p(' '.join(pts)+' V900 H0Z',cl)
  for i in range(80):
   idx=R.randrange(790);x=idx*2;y=ys[idx]
   p(f'{x} {y} l{U(-65,45)} {U(20,130)} L{x+14} {ys[idx+7]}Z',C('dce6eb','9088be'),o=.07)
  if j in (1,2):
   for i in range(165):
    idx=R.randrange(120,595);x=idx*2;y=ys[idx]+U(-13,36)
    if 586<x<968:continue
    w=U(3,11);h=U(7,28)
    r(x,y-h,w,h,cl);p(f'{x-1} {y-h} l{w*.5+1} -5 l{w*.5+1} 5Z',cl)
    for m in range(3):r(x+1,y-h+3+m*5,1.6,2,C('ede2d0','ffcf8b'),o=U(.4,1))
    if night and i%5==0:glow(x,y-h+3,11,'@shine',.6)
  if j>1:
   for i in range(650):
    idx=R.randrange(795);x=idx*2;y=ys[idx];h=U(5,16)*(j-1)
    p(f'{x-5} {y+6}l5 -{h}l5 {h}Z',cl)
  flush(1.2 if j<3 else .55)
  grad('fog'+str(j),[C('e9e2d9','8073aa')+':0',C('e9e2d9','776599')+':.54',C('ecdfd5','756998')+':0'])
  r(0,412+j*45,1600,258,'@fog'+str(j));flush()

def plant(x,y,sz):
 start(x,y,0,sz)
 for n in range(9):
  lean=U(-89,89);length=U(90,355)
  p(f'0 0 q{lean} 12 {lean} {length}','','394b47' if not night else '1a1c31',2)
  for j in range(13):
   t=j/13;xx=lean*(2*t-t*t);yy=18*t*(1-t)+length*t*t
   start(xx,yy,U(-28,35)+(45 if j%2 else -45),U(.36,1.17)*(1-t*.45))
   p('0 0 C-10 -9 -28 5 -3 37 Q9 22 14 11 Q18 -5 0 0',choice(green),edge,.7)
   p('0 0 Q-3 16 -3 37 Q8 21 14 10 Q3 16 0 0',C('d4dc99','7a8baa'),o=.26)
   end()
 end()
def room():
 global green,edge,gold,lit
 green=C(['59756a','49675e','718862','849a6e','a5ad7d'],['294156','324062','25485c','384d61','253550'])
 edge=C('4b3d46','141329');gold=C('c89755','b88055');lit=C('fbdfa8','ffd185')
 grad('wood',C(['5c4140','896352','b38463','926e56'],['201b32','382339','5b3744','412739']),'h')
 grad('board',C(['c89b70','a97757','704d46'],['8d5b49','593543','2c2131']))
 grad('brass',[edge,gold,lit,gold,'775152','e1a466','744b43'])
 grad('books',C(['443643','674c48','92715a'],['131126','201831','342037']))
 r(0,0,220,880,'@books');r(1310,0,300,880,'@books')
 for j in range(4):
  bottom=147+193*j;x=-10
  while x<205:
   h=U(92,166);w=U(14,34)
   start(x,bottom,-11 if (x>120 and j%2==0) else 0)
   co=choice(C(['764d4f','49616a','876545','996059','555071','ada082','52706b'],['44273f','2c3249','6e4340','4b2b40','3c3b58','574049','2b3a48']))
   r(0,-h,w,h,co,edge,1.4,2);r(2,-h+1,3,h-2,'ffedd5',o=.13)
   for yp in [-h+9,-h+13,-14,-18]:r(1,yp,w-2,1.5,gold,o=.78)
   r(4,-h+25,w-8,h*.31,'',gold,.7,1,.7);star(w/2,-h*.84+14,5,lit,.69)
   end();x+=w+1
  r(0,bottom-2,245,23,'@board',edge,2);r(0,bottom+14,230,5,edge)
 r(177,0,57,762,'@wood',edge,3)
 # clean curved corner frames
 for i in range(2):
  add('<g transform="translate(1600 0) scale(-1 1)">' if i else '<g>')
  p('195 0H460 Q229 73 235 334V740 H195Z','@wood',edge,2)
  for j,(x,w,c) in enumerate([(204,18,'@board'),(214,3,gold),(235,21,'@board'),(249,6,edge),(254,3,lit),(261,7,'@wood')]):
   p(f'{x} 746 V330 Q{x} 80 {x+230} -18','',c,w)
  end()
 for x in [327,1128]:
  r(x,-12,21,749,'@wood',edge,2);r(x+17,0,2,711,lit,o=.7)
 for x in [258,345,1149]:
  p(f'{x} 672 V36 l9 -3 V618Z','f9f3c9',o=.11)
 r(206,683,1150,65,'@wood',edge,2);r(194,678,1218,14,'@board',edge,2)
 r(185,696,1230,7,edge)
 # hanging mobile
 for x,y,k in [(296,163,1),(374,107,.65),(675,66,.65),(737,119,.78),(791,58,.63),(1066,177,.8),(1104,105,.54)]:
  start(x,y,0,k);p('0 -490V-16','',gold,1.6)
  e(0,-24,4,5,lit,gold);e(0,0,17,17,'',gold,1.6)
  star(0,0,21,lit);star(0,0,10,gold)
  if night:glow(0,0,26,'@shine',.8)
  end()
 # drapes
 grad('curtain',C(['507071','829b95','bcc7b4','738e87','536972'],['181b3a','37466a','465682','242e53','112139']),'h')
 for j in range(6):
  x=1152+j*72
  p(f'{x} -5 q{U(18,70)} 215 {U(45,138)} 349 q55 94 -36 389 h140 Q{x+210} 456 {x+153} 290 Q{x+98} 135 {x+115} -5Z','@curtain',edge,1)
 plant(126,0,1);plant(1614,0,1.2);plant(3,333,.77)
 flush(.65)
def telescope():
 for ang in [22,-21,-4]:
  start(315,454,ang)
  r(-8,0,16,372,'@wood',edge,2);r(-7,0,3,343,gold)
  for y in [50,76,212,250]:r(-10,y,20,12,'@board',edge,1)
  end()
 e(315,449,36,36,'@brass',edge,2);e(315,449,25,25,edge,gold,4)
 e(315,449,7,7,lit)
 grad('tube',C(['766767','e7dabc','fff3d6','d5c5b6','918788','65545b'],['35283c','9d8b95','ebc7ad','907375','574253','33263a']))
 start(311,414,26,.85)
 r(130,-13,116,26,'@brass',edge,2);r(201,-17,53,34,'@tube',edge,2,6)
 r(242,-21,16,42,'@brass',edge,2)
 r(-185,-40,346,80,'@tube',edge,2,6)
 r(-222,-51,96,102,'@tube',edge,2,4)
 for x,y in [(-228,54),(-211,52),(-137,52),(-117,41),(-57,43),(24,42),(138,43),(157,39),(189,14)]:
  r(x,-y,12,2*y,'@brass',edge,1.6,2)
  r(x+2,-y,2,2*y,lit,o=.6)
 r(65,-74,11,37,'@brass',edge,2);r(-7,-84,135,21,'@tube',edge,2,4)
 for x in [-13,2,104,120]:r(x,-87,11,27,'@brass',edge,1.8)
 for x in [40,-45]:e(x,4,4,4,lit,edge,2)
 star(92,0,14,gold);end()
 # lamp
 start(113,726,0,1)
 p('0 0 Q-10 -158 8 -198 Q19 -228 62 -221 V-204','',edge,13)
 p('0 0 Q-10 -158 8 -198 Q19 -228 62 -221 V-204','',gold,7)
 e(0,0,68,13,'@brass',edge,2);e(0,-9,43,9,'@brass',edge,2)
 start(62,-203,-12)
 e(0,64,30,33,C('e7cba5','fff5c2'),gold,2)
 grad('shade',C(['34474b','51756d','96a48a','566965','3f4c4d'],['30253a','5a4852','88645b','544052','352739']),'h')
 p('-89 72 Q-60 51 -52 26 Q-42 -6 0 -6 Q42 -6 52 26 Q60 51 89 72Z','@shade',edge,2)
 r(-90,68,180,7,'@brass',edge,1,4);r(-13,-12,26,10,'@brass',edge,2)
 end();end()
 if night:glow(192,622,232,'@shine',.92)
 flush(.45)

def girl():
 global canvas
 src=Image.open('work/ref02.png')
 x=6650 if night else 95
 w=1145
 a=np.asarray(src.crop((x,224,x+w,1593))).copy()
 white=a.min(2)>244
 blobs,n=ndi.label(white)
 mask=~(white & (np.bincount(blobs.ravel())[blobs]>120))
 alpha=ndi.gaussian_filter(mask.astype('f'),.65)
 yy,xx=np.mgrid[0:a.shape[0],0:a.shape[1]]
 halo=ndi.gaussian_filter((~mask).astype('f'),8)
 hair=a.copy().astype('f')
 light=np.clip(1-xx/w,0,1)
 if night:
  hair=hair*[.76,.73,.88]+[1,3,9]
  hair+=((yy/1370)**1.1*light)[:,:,None]*[82,29,5]
  hair+=halo[:,:,None]*[66,97,133]
 else:
  hair=hair*[.935,.93,.92]+[2,4,6]
  hair+=halo[:,:,None]*[85,90,96]
 fig=Image.fromarray(np.uint8(np.clip(hair,0,255)))
 fig.putalpha(Image.fromarray(np.uint8(255*alpha)))
 # Curve the ends behind the open pages.
 k=1.03
 size=round(554*S*k),round(554*S*k*1369/w)
 fig=fig.resize(size,Image.Resampling.LANCZOS)
 x=1036;y=109
 z=np.array(fig); h0,w0=z.shape[:2];left=round(157*S)
 yi,xi=np.mgrid[:h0,:left].astype('f')
 decay=np.maximum(0,1-xi/left)**2
 sy=yi-141*decay*np.clip((yi/S-276)/216,0,1)
 for ch in range(4): z[:,:left,ch]=ndi.map_coordinates(z[:,:left,ch],[sy,xi],order=1,mode='nearest')
 fig=Image.fromarray(z)
 canvas.alpha_composite(fig,(int(x*S),int(y*S)))
def desk():
 # atlas in front of left edge of portrait
 grad('cover',C(['293957','455673','172642'],['1e1b3c','37355b','131631']),'d')
 start(1036,678,-13,.93)
 p('-153 -114L-6 -64L161 -99L162 111H-163Z','@cover',edge,4)
 p('-146 -122 Q-67 -116 0 -72 Q90 -119 154 -110 L156 -90 L0 -51L-145 -105Z',C('e8d7bb','bb8a72'),edge,2)
 p('-158 -109L0 -57L162 -95V105L0 142L-162 94Z','@cover',edge,3)
 for x in [-5,5]:p(f'{x} -55 v172','',gold,2)
 p('14 -47L151 -82V84L14 111Z','',gold,2)
 p('-144 -93L-15 -47 V109 L-150 74Z','',gold,1.5)
 start(83,17,-12)
 for a in [28,41,46]:e(0,0,a,a,'',gold,1.3)
 star(0,0,37,lit);star(0,0,19,gold)
 for j in range(20):
  t=pi*j/10
  e(53*cos(t),53*sin(t),1.5,1.5,lit)
 end()
 for j in range(19):star(U(-130,-33),U(-35,47),U(1,5),lit)
 end()
 grad('desk',C(['986b53','be926e','ae795c','835543'],['392635','543342','422937','2a1d2c']))
 p('0 711 Q710 746 1600 762 V900H0Z','@desk',edge,3)
 for i in range(230):
  x=U(-50,1600); y=U(724+.039*x,915)
  p(f'{x} {y} q{U(32,95)} {U(-3,4)} {U(112,385)} {U(1,6)}','',choice([lit,edge]),U(.25,1.6),U(.07,.24))
 if night:e(195,783,472,165,'@shine',o=.67)
 # books
 for j in range(4):
  start([-46,-100,-65,-86][j],843-38*j,choice([1,-2,0]),1.12)
  col=choice([edge,'4c5f5e','72404a','3d4057'])
  p('0 0 L63 -35 H260 L219 0Z',col,edge,2)
  r(0,0,221,37,col,edge,2,4)
  for x in [89,97,183,192]:r(x,1,3,34,gold)
  star(142,19,12,lit)
  p('221 4 l36 -33 v26 l-36 36Z',C('efcca2','b27a56'),edge,2)
  end()
 # cup and saucer
 start(359,793,0,.9)
 e(8,2,117,17,edge,o=.42);e(0,-4,99,18,'@tube',edge,1.7)
 p('-49 -71 C-116 -98 -113 -7 -34 -22','',edge,18)
 p('-49 -71 C-116 -98 -113 -7 -34 -22','','@board',13)
 grad('mug',C(['876a62','feedcf','e8cbaa','b29285','8c726c'],['926046','ffce87','976155','594055','5d4050']),'h')
 p('-68 -84Q-65 -6 -36 -5Q0 3 36 -5Q65 -6 68 -84Z','@mug',edge,2)
 e(0,-85,68,12,lit,edge,2);e(0,-83,62,8,'4a2c2e',gold,1.5)
 star(6,-40,20,gold)
 for x in [-21,4,16]:
  p(f'{x} -99 c-18 -50 48 -67 2 -125 q47 36 14 75 q-21 25 -16 50','fff6da',o=.22)
 end()
 # loose constellation chart with brass planisphere
 start(1343,873,-7)
 p('-202 -80 H198 L226 110H-266Z',C('d7bf9e','745060'),edge,2)
 for j in range(7):e(0,-3,18+j*22,8+j*9,'',edge,1.2,.68)
 for j in range(58):
  t=2*pi*j/58
  p(f'{149*cos(t)} {64*sin(t)-3}l{9*cos(t)} {4*sin(t)}','',edge,1.1)
 for j in range(9):
  x=U(-125,125);y=U(-49,45)
  for i in range(4):
   dx=U(-31,31);dy=U(-17,17)
   p(f'{x} {y}l{dx} {dy}','',edge,.8);star(x,y,3,edge);x+=dx;y+=dy
 end()
 start(1504,824,-26)
 for w,c in [(9,edge),(6,gold),(4,'@wood')]:p('-139 0 H117','',c,w)
 p('-153 0 l18 -6v12Z',lit,edge)
 end();flush(.28)
 if night:
  glow(214,644,346,'@shine',.22);glow(1130,340,272,'@ice',.115)
  e(950,810,348,33,'@ice',o=.08)
 else:
  glow(442,234,462,'@ice',.16)
  glow(1100,286,328,'@shine',.095)
 for j in range(153):
  x=U(40,1530);y=U(20,788)
  if 395<x<1060 or x>1170 and 80<y<685:continue
  radius=U(.45,1.95)
  e(x,y,radius,radius,'ffecbf',o=U(.18,.78))
  glow(x,y,radius*6,'@shine',.28)
 flush(.32)
def finish():
 global canvas
 a=np.array(canvas.convert('RGB')).astype('f')
 y,x=np.ogrid[-1:1:H*1j,-1:1:W*1j]
 a*=np.clip(1.04-.12*x*x-.076*y*y,0,1)[:,:,None]
 a+=noise(W,H)[:,:,None]*1.8
 a+=(np.array(canvas.convert('RGB').filter(ImageFilter.GaussianBlur(17))).astype('f')-a)*.044
 img=Image.fromarray(np.uint8(np.clip(a,0,255)))
 title='Midnight-Orbit' if night else 'Morning-Mist'
 img.save('outputs/'+title+'.jpg',quality=96,subsampling=0)
 img.resize((1120,630),Image.Resampling.LANCZOS).save('work/'+title+'.jpg',quality=93)
 print(title,img.size,np.percentile(np.asarray(img.convert('L')),[1,50,95,99]),flush=True)
for night in (False,True):
 R=random.Random(102);U=R.uniform;choice=R.choice;rng=np.random.default_rng(5)
 q=[];defs='';canvas=Image.new('RGBA',(W,H))
 sky();R.seed(333);room();telescope();girl();desk();finish()

