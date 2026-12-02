"""Original layered 2-D artwork and animated character blocking, in 960×540 design units."""
import math, random
from functools import lru_cache
from PIL import Image, ImageDraw, ImageFont
import numpy as np
W,H=960,540
TAU=2*math.pi

def mix(a,b,t):return tuple(int(x+(y-x)*t) for x,y in zip(a,b))
@lru_cache(maxsize=40)
def font(size,bold=False):
    return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans'+('-Bold' if bold else '')+'.ttf',size)
def txt(d,xy,text,size=16,fill='#d4d9ce',anchor='mm',bold=False):
    d.text(xy,text,font=font(size,bold),fill=fill,anchor=anchor)
def poly(d,xy,fill,outline=None,width=1):
    d.polygon(xy,fill=fill,outline=outline,width=width)
def glow(im,x,y,r,color,strength=.6):
    r=int(r);x=int(x);y=int(y)
    a=np.arange(-r,r+1,dtype=np.float32);dist=np.sqrt(a[:,None]**2+a[None,:]**2)/r
    alpha=(np.clip(1-dist,0,1)**2*255*strength).astype('uint8')
    layer=Image.new('RGBA',(2*r+1,2*r+1),color);layer.putalpha(Image.fromarray(alpha));im.paste(layer,(x-r,y-r),layer)
def gradient(top,bottom):
    ar=np.empty((H,W,3),dtype='uint8')
    for y in range(H):ar[y]=mix(top,bottom,y/(H-1))
    return Image.fromarray(ar)
def tower(d,x,y,s=1,lit=False):
    def p(a,b):return (x+a*s,y+b*s)
    poly(d,[p(-40,0),p(-23,-219),p(23,-219),p(42,0)],'#b1b1a0','#283844',3)
    for k in range(4):
        yy=-38-k*48;half=39-k*4
        poly(d,[p(-half,yy),p(half,yy),p(half-2,yy-25),p(-half+2,yy-25)],'#8b504b')
    d.rectangle([p(-36,-233),p(36,-214)],fill='#2b3f4d')
    d.rectangle([p(-27,-270),p(27,-233)],fill='#f4cd83' if lit else '#416070',outline='#202f3b',width=3)
    for xx in [-9,9]:d.line([p(xx,-270),p(xx,-233)],fill='#263740',width=2)
    poly(d,[p(-42,-270),p(0,-293),p(42,-270)],'#384755','#172b38',2)
    d.rounded_rectangle([p(-12,-46),p(13,1)],radius=5,fill='#293d47')
    for yy in [-90,-148,-200]:d.rectangle([p(-6,yy),p(6,yy+16)],fill='#304957')
def water(d,y=310,seed=4):
    rng=random.Random(seed)
    for i in range(140):
        yy=rng.randint(y,H);xx=rng.randint(-30,W);length=rng.randint(8,90)*(0.35+(yy-y)/(H-y))
        d.line((xx,yy,xx+length,yy+rng.choice([-1,0,1])),fill=rng.choice(['#385e6b','#2b4b59','#52727b','#42626a']),width=rng.choice([1,1,2]))
def rock(d,x,y,s,shade):
    poly(d,[(x-60*s,y),(x-43*s,y-29*s),(x-15*s,y-40*s),(x+22*s,y-26*s),(x+60*s,y)],shade)
    poly(d,[(x-43*s,y-29*s),(x-15*s,y-40*s),(x+8*s,y-18*s),(x-9*s,y-8*s)],'#43535a')
def exterior(location):
    dawn=location=='dawn';im=gradient((38,55,80) if not dawn else (68,96,132),(102,132,139) if not dawn else (245,179,123));d=ImageDraw.Draw(im)
    if dawn:d.ellipse((590,136,700,246),fill='#ffdc9a')
    else:
        d.ellipse((746,40,806,100),fill='#d4dfd6');d.ellipse((767,34,817,87),fill='#364b63')
        rng=random.Random(11)
        for i in range(70):
            x,y=rng.randrange(W),rng.randrange(5,205);d.point((x,y),fill='#aebec3')
    poly(d,[(0,238),(83,210),(164,240),(228,192),(311,231),(420,206),(516,250),(690,205),(815,239),(960,203),(960,340),(0,340)],'#455968')
    poly(d,[(0,272),(160,240),(290,265),(385,226),(503,262),(662,242),(791,258),(960,234),(960,360),(0,360)],'#354e5b')
    d.rectangle((0,302,W,H),fill='#2d515e');water(d,304)
    if location in ['harbor','dawn']:
        poly(d,[(0,342),(190,320),(357,342),(478,395),(960,408),(960,540),(0,540)],'#263e46')
        for i in range(7):
            x=20+i*65;y=330-i%3*13;d.rectangle((x,y-62,x+52,y),fill=['#45606a','#526269','#645e58'][i%3]);poly(d,[(x-5,y-61),(x+26,y-83),(x+57,y-61)],'#273e4a');d.rectangle((x+19,y-45,x+31,y-27),fill='#d0a76f' if not dawn else '#8b9b9f')
        d.rectangle((0,436,W,H),fill='#3a4848')
        for y in range(440,540,15):d.line((0,y,W,y),fill='#526064',width=1)
        for x in [35,181,350,540,770,920]:d.rectangle((x,414,x+13,465),fill='#4d4841');d.line((x+6,425,x+130,425),fill='#867c69',width=2)
        rock(d,768,327,1.8,'#263e46');tower(d,770,326,.92,True)
    elif location=='causeway':
        poly(d,[(0,540),(960,540),(633,325),(574,319)],'#4a575a','#213743',2)
        for y in [352,382,423,477,520]:d.line((max(0,590-(y-320)*2),y,min(960,600+(y-320)*1.8),y),fill='#303f43',width=3)
        for i in range(14):rock(d,i*78,534-i%3*23,.55,'#2a404b')
        rock(d,620,328,1.3,'#253e49');tower(d,620,326,.83,True)
    else:
        rock(d,115,353,2.2,'#263d45');tower(d,130,350,1.05,True)
        poly(d,[(0,530),(960,530),(960,540),(0,540)],'#192f3b')
    return im

def interior(location):
    im=gradient((32,42,57),(83,88,79));d=ImageDraw.Draw(im)
    for i,y in enumerate(range(4,445,42)):
        d.line((0,y,W,y),fill='#35454a',width=2)
        for x in range(-45+(i%2)*45,W,90):d.line((x,y,x,y+42),fill='#3a4c50',width=1)
    poly(d,[(0,430),(960,430),(960,540),(0,540)],'#394748')
    for i in range(11):d.line((480,430, i*110-60,540),fill='#2d3c3e',width=2)
    for y in [453,480,519]:d.line((0,y,W,y),fill='#293b3e',width=2)
    if location=='entry':
        d.rounded_rectangle((100,60,415,391),radius=80,fill='#20313c',outline='#6e7770',width=9)
        d.rectangle((122,190,391,390),fill='#253946');d.line((258,75,258,389),fill='#56615e',width=7)
        for row in range(4):
            for col in range(4):
                x=510+col*91;y=80+row*74;d.rounded_rectangle((x,y,x+76,y+43),radius=4,fill='#857653',outline='#b7a37b',width=2)
                txt(d,(x+38,y+15),['NORTH','STAR','CREW','1896'][col],10,'#e2d3ad');d.line((x+12,y+28,x+64,y+28),fill='#b3a485',width=1)
        d.rounded_rectangle((692,378,768,418),radius=3,fill='#ad9257',outline='#e2c989',width=2);txt(d,(730,398),'IVO FLINT',11,'#392f29',bold=True)
    elif location=='radio':
        d.rounded_rectangle((80,60,320,286),radius=100,fill='#233844',outline='#697e7d',width=8)
        d.line((200,65,200,285),fill='#526a6d',width=5);d.line((83,185,318,185),fill='#526a6d',width=5)
        d.rectangle((480,292,890,435),fill='#51483e',outline='#252e32',width=3);d.rectangle((462,278,907,300),fill='#89735a')
        d.rounded_rectangle((605,160,823,278),radius=8,fill='#34454a',outline='#a38d62',width=3)
        d.rectangle((625,181,804,215),fill='#b4b982');txt(d,(715,197),'NORTH STAR  •  02:17',12,'#36473d',bold=True)
        for x in [644,680,766,797]:d.ellipse((x-11,237,x+11,259),fill='#657378',outline='#222e37',width=2)
        d.line((823,259,860,280,877,332),fill='#242b2e',width=4)
    elif location=='stairs':
        for i in range(9):
            x=560+i*33;y=423-i*40;poly(d,[(x,y),(x+195,y),(x+210,y-23),(x+17,y-23)],'#697471','#26383d',2)
            d.line((x+16,y-23,x+16,y-108),fill='#a8aaa0',width=4)
        d.line((575,315,840,-5),fill='#a8aaa0',width=5)
        d.rounded_rectangle((112,44,324,310),radius=90,fill='#203b4a',outline='#647879',width=7)
        d.line((218,44,218,310),fill='#526a6d',width=5)
        d.rectangle((372,324,510,431),fill='#6c5947',outline='#2b3434',width=3);d.rectangle((383,334,499,418),outline='#a78c64',width=3);txt(d,(441,372),'SPARE LENS',13,'#e0caa0',bold=True)
    elif location=='lantern':
        for x in [30,258,486,714]:
            d.polygon([(x,0),(x+200,0),(x+213,310),(x-10,310)],fill='#294957',outline='#69828a',width=6)
            d.line((x+100,0,x+100,310),fill='#526b71',width=4)
        d.rectangle((0,310,960,330),fill='#87918a')
        d.ellipse((367,349,605,459),fill='#293a3e',outline='#9b9478',width=5)
        d.rectangle((407,175,565,403),fill='#4d5d5b',outline='#a79b72',width=5)
        for i in range(8):
            y=182+i*22;d.ellipse((409,y,563,y+45),outline='#9eb9ac',width=3)
        d.ellipse((422,195,550,340),fill='#e6b76d',outline='#f8db91',width=5)
        d.rectangle((565,320,646,331),fill='#8b967f');d.ellipse((630,313,653,337),fill='#baad82')
    return im

@lru_cache(maxsize=10)
def background(location):return exterior(location) if location in ['harbor','causeway','sea','dawn'] else interior(location)

def character(im,role,x,y,t,energy=0,speaking=False,gesture=0,face=1,scale=1):
    d=ImageDraw.Draw(im);bob=math.sin(t*2.3+(0 if role=='M' else 1.2))*1.7
    y+=bob;sc=scale
    def p(a,b):return (x+a*sc*face,y+b*sc)
    def box(a,b,c,e):
        p1,p2=p(a,b),p(c,e);return (min(p1[0],p2[0]),min(p1[1],p2[1]),max(p1[0],p2[0]),max(p1[1],p2[1]))
    def line(points,color,w):d.line([p(a,b) for a,b in points],fill=color,width=max(1,round(w*sc)),joint='curve')
    def shape(points,color,outline='#202d36',w=2):poly(d,[p(a,b) for a,b in points],color,outline,max(1,round(w*sc)))
    skin='#d6a47b' if role=='M' else '#b98969';coat='#a96544' if role=='M' else '#426e72';light='#d3935b' if role=='M' else '#6b9290'
    d.ellipse(box(-51,-8,54,9),fill='#23343c')
    for off in [-19,18]:
        line([(off,-85),(off-3,-43),(off+2,-8)],'#263945',21);line([(off,-80),(off-3,-44)],'#42545b',14);d.rounded_rectangle(box(off-13,-16,off+19,0),radius=max(1,int(5*sc)),fill='#273139',outline='#18262e',width=2)
    shape([(-35,-178),(28,-178),(42,-91),(21,-80),(-28,-80),(-44,-94)],coat)
    shape([(-25,-172),(-8,-159),(-12,-83),(-29,-85)],light)
    line([(3,-170),(5,-85)],'#293c44',2)
    for yy in [-141,-121,-101]:d.ellipse(box(9,yy,14,yy+5),fill='#dfc58a')
    a=math.sin(t*4.4)*min(12,energy*90)+(9 if speaking else 0)+gesture
    line([(-32,-167),(-51,-132),(-43,-101)],'#263740',22);line([(-32,-167),(-51,-132),(-43,-101)],coat,17);d.ellipse(box(-51,-110,-33,-91),fill=skin,outline='#61483d',width=1)
    line([(30,-164),(45,-133-a*.4),(54+a,-118-a)],'#24343b',22);line([(30,-164),(45,-133-a*.4),(54+a,-118-a)],light,16);d.ellipse(box(46+a,-126-a,62+a,-109-a),fill=skin,outline='#61483d',width=1)
    if role=='M':
        lx,ly=p(53+a,-96-a);glow(im,lx,ly,round(63*sc),'#f4bb62',.45);d=ImageDraw.Draw(im)
        d.rounded_rectangle(box(40+a,-113-a,65+a,-82-a),radius=3,fill='#69543d',outline='#262f34',width=2);d.rectangle(box(45+a,-109-a,60+a,-87-a),fill='#ffd38a');line([(39+a,-113-a),(52+a,-121-a),(65+a,-113-a)],'#2d383b',2)
    else:
        for i in range(4):d.ellipse(box(-35+i*2,-114-i*2,-12+i*2,-87-i*2),outline='#bb9e70',width=3)
    d.rectangle(box(-12,-193,13,-171),fill=skin)
    d.ellipse(box(-32,-244,33,-181),fill=skin,outline='#283740',width=2)
    if role=='M':
        shape([(-34,-229),(-34,-250),(-15,-259),(12,-256),(32,-245),(34,-229),(17,-239),(-10,-237)],'#304b5b')
        line([(-30,-231),(38,-231)],'#243744',5)
        line([(-12,-255),(-5,-240)],'#537285',3)
    else:
        shape([(-34,-235),(-29,-254),(22,-256),(36,-239),(31,-230),(-31,-230)],'#354348');line([(-40,-234),(41,-234)],'#25343b',6)
        shape([(-30,-211),(-18,-199),(-3,-203),(14,-198),(30,-211),(22,-184),(5,-174),(-13,-183)],'#a5a59b','#52605d')
    blink=(t+(0 if role=='M' else 1.6))%4.8<.12
    for xx in [-13,15]:
        if blink:line([(xx-5,-220),(xx+5,-220)],'#333235',2)
        else:d.ellipse(box(xx-5,-224,xx+5,-216),fill='#f6e7ce');d.ellipse(box(xx-1,-223,xx+3,-217),fill='#2b3942')
        line([(xx-7,-228),(xx+6,-229)],'#5e4942',2)
    line([(3,-219),(8,-210),(2,-208)],'#9a6b54',2)
    mouth=1.5+min(10,energy*85) if speaking else 1.5
    d.ellipse(box(-5,-201-mouth/2,11,-201+mouth/2),fill='#513b37')
    if speaking and mouth>4:line([(-3,-203),(9,-203)],'#e3c9ae',1)

def ship(im,t,progress):
    d=ImageDraw.Draw(im);x=300+progress*345;y=348+math.sin(t*1.7)*2
    alpha=max(.10,min(1,progress*5,(1-progress)*5));shade=mix((61,91,99),(184,222,213),alpha)
    glow(im,x,y-65,150,'#9de3d7',.24*alpha);d=ImageDraw.Draw(im)
    poly(d,[(x-111,y),(x+124,y),(x+86,y+36),(x-69,y+36)],shade,'#91bbb8',2)
    for off,h in [(-52,112),(25,154),(78,86)]:
        d.line((x+off,y,x+off,y-h),fill=shade,width=4);poly(d,[(x+off,y-h),(x+off-54,y-26),(x+off,y-26)],mix(shade,(222,233,208),.3),'#a4c8c3',1)
    for off in [-60,-22,17,53]:d.ellipse((x+off-4,y-8,x+off+4,y+1),fill='#f1d8a5')

def frame(scene,shot,local,fps=24):
    t=local/fps;progress=local/max(1,scene['frames']-1);loc=scene['location'];im=background(loc).copy();d=ImageDraw.Draw(im)
    if loc in ['harbor','causeway','sea','dawn']:
        for i in range(22):
            x=(i*103+int(t*13*(1+i%3)))%1000-30;y=320+i*9
            d.line((x,y,x+24+i%6*5,y),fill='#64838a',width=1)
    if loc in ['harbor','causeway','sea','lantern']:
        cx,cy={'harbor':(770,94),'causeway':(620,119),'sea':(130,85),'lantern':(486,267)}[loc]
        phase=math.sin(t*.48);endx=cx+phase*850
        overlay=Image.new('RGBA',(W,H));od=ImageDraw.Draw(overlay)
        od.polygon([(cx,cy-7),(endx,cy-83),(endx,cy+83),(cx,cy+7)],fill=(241,217,153,42 if loc!='lantern' else 56));im=Image.alpha_composite(im.convert('RGBA'),overlay).convert('RGB');glow(im,cx,cy,80 if loc!='lantern' else 175,'#ffdc91',.65)
    if loc=='radio':glow(im,716,199,65,'#a6cfa3',.35+.15*math.sin(t*8))
    if loc=='sea':ship(im,t,progress)
    if loc=='entry':glow(im,730,398,60,'#e0b773',.25)
    speaker=shot['speaker'];idx=local-shot['start'];energy=shot['energy'][idx] if 0<=idx<len(shot['energy']) else 0
    positions={'harbor':(405,660),'causeway':(333,559),'entry':(310,452),'radio':(285,463),'stairs':(236,468),'lantern':(248,720),'sea':(150,800),'dawn':(389,657)}
    mx,ix=positions[loc];sy=493 if loc!='sea' else 526;scale=.88 if loc=='sea' else 1.0
    if loc=='causeway':mx+=25*math.sin(t*.4);ix+=22*math.sin(t*.4+1)
    character(im,'M',mx,sy,t,energy if speaker=='M' else 0,speaker=='M',face=1,scale=scale)
    character(im,'I',ix,sy,t,energy if speaker=='I' else 0,speaker=='I',face=-1,scale=scale*1.05)
    if speaker=='E':
        d=ImageDraw.Draw(im);x=716 if loc=='radio' else 480;y=180 if loc!='radio' else 150
        for j in range(5):
            r=12+j*11+energy*30;d.arc((x-r,y-r,x+r,y+r),20,160,fill='#9fc9c5',width=2)
    if speaker in ['M','I'] and 0<=idx<len(shot['energy']):
        z=1.10+.06*min(1,idx/max(1,len(shot['energy'])));cw=W/z;ch=H/z;focus=mx if speaker=='M' else ix;cx=min(W-cw/2,max(cw/2,focus));cy=H-ch/2
        im=im.crop((int(cx-cw/2),int(cy-ch/2),int(cx+cw/2),int(cy+ch/2))).resize((W,H),Image.Resampling.BILINEAR)
    d=ImageDraw.Draw(im)
    if local<48:
        d.rounded_rectangle((25,25,420 if scene['id']==1 else 355,96),radius=7,fill='#20333e',outline='#81918c',width=1)
        txt(d,(42,43),'EPISODE 04' if scene['id']==1 else f"CHAPTER {scene['id']:02d}",12,'#e8be83',anchor='lm',bold=True)
        txt(d,(42,70),'The Lighthouse That Remembered' if scene['id']==1 else scene['title'],19,'#e9e0cc',anchor='lm',bold=True)
    if scene['id']==8 and progress>.94:
        d.rounded_rectangle((300,210,660,318),radius=8,fill='#20343c');txt(d,(480,252),'THE END',36,'#f2d9a3',bold=True);txt(d,(480,288),'Keep the light burning.',15,'#d0d9d3')
    return im
