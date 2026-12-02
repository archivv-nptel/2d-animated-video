"""Vector backgrounds, vehicle turnarounds, light plates and story props."""
import math
import random
from vector import *

BG=ROOT/"assets/backgrounds"; PROPS=ROOT/"assets/props"
BG.mkdir(parents=True,exist_ok=True);PROPS.mkdir(parents=True,exist_ok=True)
DARK="#161d2c"; EDGE="#272632"
DEFS="".join([linear("sky","#172339","#515b76"),linear("wall","#675246","#ab8664"),linear("floor","#7e6559","#413b42"),linear("wood","#a6764f","#654436"),linear("road","#515163","#272d40"),linear("night","#162336","#33475c"),linear("dusk","#38475d","#6c7481"),linear("iron","#657178","#293541"),linear("paper","#f4e4be","#c6a67c"),glow("lamp","#ffbe61",.76),glow("moon","#d4dfe4",.32),glow("window","#8da5aa",.37)])
def plate(name,art):
    (BG/(name+".svg")).write_text(svg(art,(0,0,960,540),(2560,1440),DEFS))
def prop(name,art,box):
    (PROPS/(name+".svg")).write_text(svg(art,box,(round(box[2]*2.5),round(box[3]*2.5)),DEFS))
def join(x):return "".join(x)
def bolt(x,y):return ell(x,y,2,2,"#d0b58d","#3f3a39",.8)
def grain(seed,area,n,colors,short=True):
    rng=random.Random(seed);x0,y0,w,h=area
    out=[]
    for i in range(n):
        x=rng.uniform(x0,x0+w);y=rng.uniform(y0,y0+h);k=rng.uniform(1,5 if short else 16)
        out.append(path(f"M{x:.1f} {y:.1f} q{k*.45:.1f} -1 {k:.1f} {rng.uniform(-2,1):.1f}","none",rng.choice(colors),rng.uniform(.45,1.3)))
    return join(out)
def jar(x,y,w,h,c,style=0):
    p=path(f"M{w*.22} 0 L{w*.78} 0 {w*.8} {h*.12} Q{w} {h*.18} {w*.96} {h*.34} L{w*.93} {h*.93} Q{w*.9} {h} {w*.78} {h} L{w*.15} {h} Q{w*.04} {h} {w*.04} {h*.87} L{w*.02} {h*.29} Q0 {h*.18} {w*.2} {h*.12}Z",c,"#302c32",1.45)
    p+=rect(w*.08,h*.46,w*.80,h*.29,"#d9bf88","#5e5141",.7,1)+line(w*.22,h*.55,w*.7,h*.55,"#806c50",1.1)
    p+=rect(w*.18,-h*.045,w*.64,h*.13,("#6f4a3d","#a68d58","#525f63")[style%3],"#342d31",1,1.4)
    p+=path(f"M{w*.18} {h*.23} q-1 {h*.08} -1 {h*.14}","none","#eccf9e",1.5)
    return group(p,f"translate({x} {y})")
def sack(c="#bda079",kind="FLOUR"):
    s=path("M-29 -12 Q-32 -26 -18 -41 L-12 -47 -15 -54 -6 -51 0 -56 6 -52 14 -55 10 -47 Q23 -37 28 -24 Q36 -4 27 0 Q3 4 -24 1 Q-32 0 -29 -12Z",c,"#332d33",1.8)
    s+=path("M-25 -21 Q-21 -6 -7 -4 L23 -4 27 0 Q2 5 -25 0Z","#92765b","none")+path("M-12 -47 Q0 -44 11 -48 M-10 -44 L-17 -36 M8 -44 L18 -34","none","#6e5749",1.5)+path("M-19 -20 Q-2 -24 19 -21 L18 -11 -18 -10Z","#d0b98b","#8d7959",.6)+text(0,-14,kind,5.8,"#5c554b",weight="bold")
    return s
def tin():
    return rect(-15,-38,30,38,"#8b976f","#2b3132",1.7,2)+rect(-15,-33,30,4,"#c9bb75",r=1)+rect(-12,-25,24,17,"#d5c586","#657554",1)+text(0,-14,"GHEE",6.2,"#405d4a",weight="bold")+path("M-4 -38 Q-4 -45 2 -44 L7 -42 7 -38","none","#60675c",2)
def sky():
    r=random.Random(29)
    a=rect(0,0,960,540,"url(#sky)")
    for _ in range(105):
        x=r.randrange(960);y=r.randrange(235);rad=r.choice([.45,.55,.8,1.0])
        a+=ell(x,y,rad,rad,r.choice(["#8091aa","#9aabb7","#657c97"]))
    a+=ell(174,83,98,94,"url(#moon)")+ell(174,83,19,19,"#d5d9cb")+ell(170,78,4,3,"#c3cbc2")+ell(179,88,3,2,"#c3cbc2")
    for i in range(7):
        x=r.randrange(-130,960);y=r.randrange(20,160)
        a+=group(path("M0 12 Q18 5 40 9 Q68 -3 92 6 Q113 4 135 11 Q164 13 181 15 Q136 19 102 17 Q53 21 0 17Z","#62748c","none"),f"translate({x} {y})",.29)
    return a
def hills(y,c,seed,amp):
    r=random.Random(seed)
    pts=[(x,y+r.randrange(-amp,amp)) for x in range(-40,1041,36)]
    d="M-40 540 L"+" ".join(f"{x} {yy}" for x,yy in pts)+" L1040 540Z"
    return path(d,c,"none")
def tree(x,y,height,seed,sil="#263b4c",foliage=True):
    r=random.Random(seed);out=[]
    def branch(px,py,length,ang,thick,level):
        qx=px+length*math.cos(ang);qy=py+length*math.sin(ang)
        bend=r.uniform(-length*.14,length*.14)
        out.append(path(f"M{px:.1f} {py:.1f} Q{(px+qx)*.5+bend:.1f} {(py+qy)*.5:.1f} {qx:.1f} {qy:.1f}","none",sil,max(.65,thick)))
        if level:
            branch(qx,qy,length*r.uniform(.58,.78),ang-r.uniform(.26,.68),thick*.61,level-1)
            branch(qx,qy,length*r.uniform(.56,.78),ang+r.uniform(.24,.64),thick*.57,level-1)
            if level>2:branch((px+qx)*.5,(py+qy)*.5,length*.74,ang+r.choice([-1,1])*.87,thick*.44,level-2)
        elif foliage:
            for i in range(3):
                xx=qx+r.uniform(-7,7);yy=qy+r.uniform(-4,4)
                out.append(path(f"M{xx:.1f} {yy:.1f} q-10 -5 -13 -13 q11 1 13 13Z",sil,"none"))
    branch(x,y,height*.34,-math.pi/2+r.uniform(-.07,.07),height*.051,4)
    return join(out)
def ridge(y,c,seed,n=62):
    r=random.Random(seed);out=""
    for i in range(n):
        x=960*i/(n-1);h=r.randrange(13,43)
        out+=path(f"M{x-24:.1f} {y+3} q3 -14 13 -14 q3 {-h} 17 {-h+6} q13 0 16 17 q15 0 19 18 L{x+44:.1f} {y+10}Z",c,"none")
    return out+rect(0,y,960,540-y,c)
def grass(seed,y,c,n=65):
    r=random.Random(seed);s=""
    for _ in range(n):
        x=r.uniform(-20,980);yy=y+r.uniform(-7,9);h=r.uniform(7,20)
        s+=path(f"M{x:.1f} {yy:.1f} q-4 {-h*.65:.1f} -11 {-h:.1f} q10 3 13 {h*.61:.1f} q1 {-h:.1f} 6 {-h*1.2:.1f} l-3 {h*1.15:.1f}Z",c,"none")
    return s
def bulb(x,y,scale=1):
    return group(line(0,-47,0,-4,"#303442",2)+path("M-6 -5 L6 -5 8 1 -8 1Z","#453f39")+ell(0,6,5,7,"#ffe8a0","#c1a16b",1)+path("M-18 0 Q0 -14 18 0Z","#66736d","#272d31",1.4),f"translate({x} {y}) scale({scale})")
def shutter(x,y,w,h):
    a=rect(x,y,w,h,"url(#iron)","#2b3037",2)
    for i in range(4,int(h)-1,6):
        a+=line(x+1,y+i,x+w-1,y+i,"#384451",1.75)+line(x+2,y+i+1.8,x+w-2,y+i+1.8,"#889096",.8)
    return a+rect(x-4,y+h-3,w+8,8,"#4d5558","#292f37",1.4)
def exterior():
    a=sky()+hills(252,"#39495a",9,10)+ridge(276,"#2c4050",7)
    a+=rect(0,310,960,230,"url(#road)")+path("M0 392 Q285 362 562 367 L960 373 960 482 Q580 400 0 443Z","#68616a","none")
    for x,h in ((79,178),(238,125),(930,205)):
        a+=rect(x,310-h,6,h,"#292d35")+line(x-17,319-h,x+24,319-h,"#30333a",4)
    for y in (144,151,161):a+=path(f"M-20 {y-30} Q24 {y+11} 81 {y} Q163 {y+52} 241 {y+55} Q456 {y+105} 685 {y+19} Q836 {y-6} 960 {y-17}","none","#242e3d",1.2)
    a+=tree(53,347,220,9,"#21323e")+grass(12,343,"#293b43",100)
    a+=path("M273 339 L319 115 770 81 907 140 885 361 482 383Z","#242e3a","#172432",2)
    a+=path("M316 117 L771 91 777 358 311 372Z","#8d7966",EDGE,2.6)+path("M771 91 L884 141 881 348 777 358Z","#4c4e50",EDGE,2)
    a+=path("M300 368 L783 351 898 348 879 370 321 391 294 385Z","#797273",EDGE,2)
    a+=path("M305 379 L785 361 885 356 879 370 319 393 303 393Z","#4f5158","none")
    a+=rect(332,161,411,185,"#493b35","#35353b",3)+rect(353,174,370,154,"#8e7252")
    for row in range(2):
        for i in range(13):
            a+=jar(360+27*i,210+42*row,19,23,("#95705b","#929b81","#a68155","#756b61")[i%4],i)
        a+=rect(350,236+row*42,378,5,"#5b463a","#393239",1)
    a+=rect(331,308,413,39,"#736050",EDGE,2)+shutter(332,157,410,67)
    a+=path("M295 134 L762 104 800 137 318 169 283 162Z","#657071",EDGE,2)
    for i in range(30):
        x=295+i*15.2;a+=line(x,135-(x-295)*.061,x+20,164-(x-295)*.061,"#495662",2)
    a+=group(rect(-172,-21,344,42,"#d5bd8a","#322f31",2.6,2)+rect(-167,-17,334,34,"none","#86664c",1)+text(0,9,"GUPTA GROCERY STORE",22,"#40372f",weight="bold",font="DejaVu Serif"),"translate(542 99) rotate(-3.4)")
    for x in (320,747):a+=rect(x,160,13,190,"#635c56",EDGE,2)+line(x+3,165,x+3,340,"#afa080",1.3)
    a+=ell(542,263,167,135,"url(#lamp)")+bulb(543,217,.92)
    # Flaked plaster, wall staples, grain and a few exposed courses of masonry.
    for xx,yy in [(791,198),(828,248),(782,306),(850,176),(783,340)]:
        for j in range(2):
            a+=group(path('M0 0 l10 -1 0 4 -10 1Z','#625f5c','none')+path('M12 -1 l11 1 -1 4 -10 -1Z','#5c5b59','none'),f'translate({xx+j*5} {yy+j*5})')
    a+=grain(460,(780,175,81,151),100,['#515157','#5c5a58','#66605c'])
    a+=group(path('M0 0 l28 2 -1 39 -25 -3Z','#ae9d7e','#57554e',1)+path('M3 6 l22 2 -1 7 -20 -2Z','#85574a','none')+path('M5 20 l16 1 M5 24 l13 1 M5 28 l16 1','none','#716b5d',1),'translate(808 198) skewY(8)')
    a+=group(sack(),'translate(762 360) scale(.56)')+group(tin(),'translate(741 358) scale(.56)')
    a+=path('M876 147 l-5 14 2 8 -7 11 2 6 M870 162 l-7 4','none','#343e45',1)
    a+=grass(5,378,"#29373c",75)+grain(5,(0,397,960,139),240,["#494955","#656069","#353842"])
    return a
def interior():
    a=rect(0,0,960,540,"url(#wall)")+path("M0 0 L97 60 97 332 0 405Z","#6d5a51","none")+path("M960 0 L849 53 849 329 960 402Z","#51484a","none")
    a+=path("M0 388 L110 321 838 321 960 391 960 540 0 540Z","url(#floor)",EDGE,2)
    for x in range(-400,1401,150):a+=line(460+(x-460)*.23,321,x,540,"#5e514e",1.4)
    for y in (348,385,443,516):a+=line(0,y,960,y,"#635450",1)
    a+=rect(88,47,566,256,"#493e39","#302d32",3)+rect(99,58,543,232,"#785f46","#a58963",1)
    for i in range(20):
        a+=rect(100+i*27,60,23,220,("#796249","#80664b","#725c43")[i%3])
    rng=random.Random(49)
    for row in range(3):
        base=122+74*row
        for i in range(19):
            x=108+i*27.6;h=rng.randint(26,47);w=rng.randint(17,23)
            if i%6==3:
                a+=rect(x,base-h,w,h,("#b47a56","#869475","#b39461")[row],EDGE,1.3)+rect(x+2,base-h+8,w-4,h*.3,"#d3bc8d")+line(x+4,base-h+11,x+w-4,base-h+11,"#79573d",1)
            else:a+=jar(x,base-h,w,h,rng.choice(["#83734e","#ad845b","#8c624a","#8e9274","#ae975e","#606d6e"]),i)
        a+=rect(92,base,558,7,"#a37c55","#422f31",1.8)+rect(98,base+7,544,4,"#584938")
    for x in (92,274,463,642):a+=rect(x,48,8,249,"#77583e","#443a34",1.3)+line(x+2,52,x+2,295,"#ba966a",1)
    a+=rect(697,83,93,120,"#d7c7a5","#57473d",2)+rect(697,83,93,28,"#77423c")+text(743,101,"DECEMBER",10,"#f1dfbf",weight="bold")
    for row in range(5):
        for col in range(7):
            n=row*7+col+1
            if n<=31:a+=text(706+12*col,130+14*row,n,7.6,"#845047" if col==6 else "#524a45")
    a+=rect(681,225,118,50,"#413d38","#ac9169",2)+text(740,245,"GUPTA",15,"#d9c38b",weight="bold",font="DejaVu Serif")+text(740,261,"PROVISIONS",9,"#d9c38b")
    a+=rect(841,37,96,300,"#362f37","#2e2830",4)+rect(850,49,77,270,"#263647")+rect(857,60,61,250,"#314354")
    a+=line(888,54,888,312,"#5b5350",7)+line(852,158,926,158,"#5b5350",6)
    a+=ell(666,42,24,24,"#d4c5a6","#403a38",3)+ell(666,42,19,19,"none","#887866",1)+line(666,42,653,42,"#3c3633",2)+line(666,42,675,38,"#3c3633",1.8)+ell(666,42,2.3,2.3,"#403633")
    a+=ell(400,127,292,196,"url(#lamp)")+bulb(405,35,1.1)
    a+=grain(48,(0,7,89,342),110,["#746156","#796457"])
    for i,(x,y) in enumerate([(93,348),(120,356),(142,346),(109,320),(796,342),(817,344)]):
        a+=group(sack(),f"translate({x} {y}) scale(.74)")
    return a
def counter():
    a=path("M-20 394 L623 385 844 413 795 431 -20 445Z","#a68461","#48392e",2.5)+path("M-20 442 L795 427 795 557 -20 557Z","url(#wood)",EDGE,2.5)+path("M795 427 L844 411 844 540 795 547Z","#664f42",EDGE,2)
    for x in (33,241,448,651):a+=rect(x,465,160,61,"none","#624735",2,4)+rect(x+5,469,150,53,"none","#b38a60",1,3)
    a+=path("M-20 446 L796 430","none","#d1a371",2)+grain(19,(4,406,716,17),65,["#907153","#b49166"])
    return a
def bedroom():
    a=rect(0,0,960,540,"url(#dusk)")+path("M0 0 L116 60 116 353 0 427Z","#4a4d59","none")+path("M819 50 L960 0 960 419 819 355Z","#3d4855","none")
    a+=path("M0 415 L118 345 820 345 960 420 960 540 0 540Z","#53505a","#323a46",2)
    a+=rect(580,64,202,183,"#7c7168","#303843",5)+rect(589,72,183,166,"url(#sky)","#313c4a",2)+ell(728,106,13,13,"#c4d2cf")+ridge_window()
    for x in (604,633,664,697,730,757):a+=line(x,77,x,231,"#303944",3)
    a+=line(588,154,773,154,"#433f40",6)+rect(568,240,229,8,"#918578","#383c45",2)
    a+=path("M575 59 Q603 67 626 57 L615 133 603 162 600 221 581 216Z","#696279","#383845",2)+path("M749 60 Q763 65 784 55 L785 217 763 219 758 165 751 142Z","#625d77","#393946",2)
    a+=path("M136 74 L335 74 335 174 136 174Z","#686369","#464751",2)+line(145,166,326,166,"#99917d",4)+jar(157,130,23,33,"#8f7763")+rect(211,143,35,19,"#b9ad89","#6c645a",1)+rect(263,105,40,56,"#726452","#363a41",2)+path("M544 34 l-14 17 9 10 -12 11 8 17","none","#394856",1.3)
    a+=ell(678,175,198,165,"url(#window)")
    a+=rect(126,347,500,15,"#8b705d","#302f35",2)+path("M118 347 Q138 333 172 330 L586 326 625 345 620 356 122 361Z","#a59a88","#47464a",2)+rect(128,360,15,86,"#735845",EDGE,2)+rect(600,353,15,78,"#735845",EDGE,2)
    a+=path("M115 333 L107 254 Q110 246 117 251 L127 336Z","#785f4f",EDGE,2)+path("M138 328 Q145 310 175 308 L239 316 Q247 328 225 335Z","#beb09b","#55515a",1.5)
    a+=rect(659,326,113,12,"#876c54",EDGE,2)+rect(668,338,10,72,"#604f45",EDGE,1.6)+rect(752,338,10,72,"#604f45",EDGE,1.6)+jar(749,296,13,27,"#aa805d")
    a+=grain(8,(9,431,932,105),90,["#4b4854","#67616a"])
    return a
def ridge_window():return path("M590 205 l25 -15 14 6 17 -23 22 20 18 -12 15 10 15 -16 22 14 34 -12 0 59 -182 0Z","#304353","none")
def roadparts():
    plate("road-sky",sky()+hills(270,"#435468",6,12))
    plate("road-distant",ridge(253,"#34485a",9)+hills(286,"#354758",10,10))
    mid=""
    for i,x in enumerate(range(-25,1000,48)):mid+=tree(x,313,100+(i*31)%108,80+i,"#2a3d4c")
    mid+=ridge(323,"#2b3b47",39,68)+path("M0 339 Q180 322 368 343 T741 342 T1100 339 L1100 540 0 540Z","url(#road)","none")
    mid+=path("M0 383 Q156 367 351 379 T736 370 T1060 369 L1060 452 Q797 416 617 429 T256 431 T-20 438Z","#726a67","none")+grain(130,(0,386,960,45),240,["#827b72","#554f53","#978977"])
    plate("road-track",mid)
    near=path("M0 496 Q125 467 210 490 Q287 462 360 485 Q483 448 578 485 Q679 464 757 488 Q841 460 960 485 L960 540 0 540Z","#1c2b35","none")+grass(21,499,"#1b2c35",110)
    for x,y in [(2,513),(228,523),(657,510),(927,521)]:near+=tree(x,y,49,30+x,"#1a2934",True)
    plate("road-bushes",near)
def stonepost(x,y,h):
    return group(path(f"M-15 0 L-16 {-h+11} -21 {-h+10} -20 {-h+3} -13 {-h} 13 {-h} 21 {-h+5} 19 {-h+12} 15 {-h+13} 15 0Z","#687077","#323d49",2.2)+path(f"M6 0 L7 {-h+13} 16 {-h+13} 14 0Z","#4b5862","none")+line(-13,-h+15,13,-h+16,"#9b9c92",1.5),f"translate({x} {y})")
def gatebars(x,y,w,h):
    a=path(f"M0 0 L0 {-h} Q{w*.5} {-h-32} {w} {-h+3} L{w} 0Z","none","#343b44",4)
    for xx in range(7,int(w),10):
        ht=h+int(15*math.sin(math.pi*xx/w))
        a+=line(xx,0,xx,-ht,"#343b41",2)+path(f"M{xx-2.5} {-ht+1} l2.5 -7 2.5 7Z","#444549","none")
    a+=line(0,-21,w,-21,"#755f57",2.5)+line(0,-h*.65,w,-h*.65,"#635955",2.8)
    return group(a,f"translate({x} {y})")
def entrance():
    a=sky()+hills(229,"#465568",12,15)+ridge(265,"#344859",25)
    a+=path("M0 316 Q309 280 468 293 Q535 296 589 284 Q817 270 960 306 L960 540 0 540Z","#3e4c54","none")
    a+=path("M516 283 Q586 298 500 337 Q436 371 773 540 L164 540 Q273 395 405 337 Q499 303 482 284Z","#706b69","none")+grain(68,(185,412,550,126),120,["#77736c","#544f55"])
    for i,(x,y,h) in enumerate([(47,370,270),(163,341,223),(813,323,230),(947,360,282),(718,285,148)]):a+=tree(x,y,h,38+i,"#273b46")
    a+=stonepost(345,359,145)+stonepost(674,334,125)+gatebars(222,349,107,63)
    a+=group(rect(-6,-10,11,114,"#766956",EDGE,2)+rect(-80,-43,162,49,"#5d6861","#30383a",2.5,2)+rect(-75,-38,152,39,"none","#b0a689",1)+text(0,-21,"KALA KANKAR",13,"#d8cfac",weight="bold")+text(0,-7,"OLD VILLAGE ENTRANCE",7.8,"#d8cfac"),"translate(205 300) rotate(-7)")
    a+=grass(18,366,"#2e4349",100)+grain(10,(0,455,960,85),100,["#4e5457","#565b58"])
    return a
def arch(x,y,w,h):
    return group(path(f"M0 {h} L0 {h*.39} Q0 {h*.17} {w*.26} {h*.16} Q{w*.30} {h*.07} {w*.5} 0 Q{w*.65} {h*.07} {w*.73} {h*.16} Q{w} {h*.18} {w} {h*.39} L{w} {h}Z","#253342","#919188",3)+path(f"M4 {h-2} L4 {h*.39} Q5 {h*.21} {w*.28} {h*.2} Q{w*.34} {h*.10} {w*.5} 5","none","#52616b",2),f"translate({x} {y})")
def haveli():
    a=sky()+ridge(290,"#334557",33)
    a+=path("M0 347 Q348 315 960 344 L960 540 0 540Z","#455058","none")+path("M0 424 Q293 369 507 358 L819 363 960 447 960 540 0 540Z","#645f63","none")
    a+=path("M169 332 L173 158 247 139 247 98 349 98 358 70 421 62 442 42 459 32 481 44 497 62 582 71 587 98 695 99 695 137 769 154 773 331Z","#67717a",EDGE,3)
    a+=path("M250 147 L250 103 693 105 693 148Z","#73797c",EDGE,1.6)+path("M347 98 L359 69 421 65 458 38 498 64 581 72 588 98Z","#7c8080",EDGE,2)
    a+=path("M354 93 L364 75 424 72 458 49 497 71 571 79 577 93Z","#4d5a65","#92938a",1.4)
    a+=ell(458,72,8,10,"#344353","#94948a",2)+rect(174,157,597,20,"#88887f","#3b4550",2)
    for x in (260,313,379,432,491,548,614,666):
        a+=arch(x,111,25,35)+line(x+12,119,x+12,147,"#59656c",1.5)
    for x in (197,297,397,497,597,697):
        a+=arch(x,179,58,123)+path(f"M{x+4} 297 L{x+8} 235 {x+24} 218 {x+25} 298Z","#2d3b49","none")
    for x in (188,274,372,474,572,672,755):
        a+=rect(x-5,177,14,129,"#85877f","#47525b",1.8)+rect(x-10,174,23,8,"#a0a093","#48525a",1.6)+rect(x-10,302,23,8,"#95978e","#4d545a",1.6)
    a+=path("M162 310 L782 309 808 322 148 325Z","#9b988e",EDGE,2)+path("M148 325 L808 322 805 335 143 339Z","#687078",EDGE,1.8)+path("M143 339 L805 335 828 348 128 353Z","#83847f",EDGE,2)+path("M129 353 L828 348 824 359 123 365Z","#5d6670",EDGE,1.7)
    for x,y in ((287,155),(628,147),(342,212),(557,180),(706,249)):
        a+=group(path("M0 0 l5 9 -4 8 6 5 -3 14 M5 9 l8 2","none","#4e565e",1.1),f"translate({x} {y})")
    for x in (180,682):
        a+=group(path("M0 0 L37 1 M0 0 L26 24 M0 0 L4 38 M11 0 Q9 10 2 12 M23 0 Q20 19 3 23 M36 1 Q32 27 4 34","none","#a6a8a0",.8),f"translate({x} 182)",.68)
    for xx,yy in [(179,176),(319,177),(617,177),(735,177)]:
        a+=group(path('M0 0 l16 0 -2 9 -3 3 -2 24 -4 7 -1 -19 -3 -6Z','#475762','none'),f'translate({xx} {yy})',.68)
    for xx,yy in [(204,246),(531,251),(710,226)]:
        a+=group(path('M0 0 l6 -3 4 14 -3 26 -6 1Z','#414a53','#343e48',.9)+path('M11 -4 l5 -2 3 34 -4 7Z','#4d5357','#343e48',.8),f'translate({xx} {yy})')
    a+=grain(72,(177,151,584,18),115,['#707777','#98988d','#637079'])
    a+=tree(90,384,294,41,"#243644",False)+tree(904,384,276,92,"#263744",False)+stonepost(85,423,171)+stonepost(886,408,170)+gatebars(8,422,61,112)+gatebars(903,410,61,111)
    a+=grass(34,399,"#334449",65)+grain(89,(0,412,960,128),190,["#575961","#716b68","#5c5d63"])
    return a
def vehicles():
    # Side elevation faces right. The transparent cab window exposes the independently animated driver.
    body=path("M6 68 L13 59 141 59 148 27 Q150 14 162 14 L217 14 Q226 15 232 23 L259 53 289 58 Q301 62 304 74 L307 95 299 106 279 107 Q275 82 252 82 Q229 83 225 108 L87 108 Q82 82 59 82 Q36 83 32 107 L9 102Z","#d6d4c6","#242a32",2.8)
    body+=path("M14 58 L143 58 143 84 14 84Z","#c6c8bf","#34383c",2)+rect(13,64,130,4,"#e2decb")+rect(17,76,122,2,"#8f9590")
    body+=path("M158 23 L183 23 183 52 151 52Z","#344651","#2f3943",1.8)+path("M188 23 L215 23 Q220 23 224 29 L242 51 188 51Z","#6c8992","#2f3943",2)
    body+=path("M190 25 L211 25 193 48 190 48Z","#a8bab7","none")+path("M151 56 L244 56 231 84 220 98 149 98Z","none","#717875",1.5)+rect(157,60,11,3,"#444a4b",r=1)
    body+=path("M13 89 L31 91 Q43 75 61 76 Q79 76 90 94 L221 94 Q231 75 253 76 Q272 77 284 95 L305 90 305 99 280 102 Q274 83 253 82 Q232 82 227 105 L86 105 Q81 83 61 82 Q40 82 33 104 L12 101Z","#8c9391","none")
    body+=rect(286,65,15,8,"#ffe1a1","#363b3e",1.3,2)+rect(296,78,9,5,"#b77b50")+rect(4,93,24,7,"#51585d",EDGE,1.5,2)+rect(284,95,24,7,"#525b61",EDGE,1.5,2)+path("M229 42 L238 40 244 44 239 48 231 48Z","#434c52",EDGE,1.3)
    prop("pickup-side",body,(0,0,313,119))
    wheel=ell(0,0,24,24,"#262c32","#191e28",2.6)+ell(0,0,18,18,"#424c53","#202632",1.8)+ell(0,0,12.5,12.5,"#a4a7a0","#2d3640",1.2)+ell(0,0,4,4,"#535f61","#394349",1.3)
    for i in range(6):wheel+=group(ell(0,-8,2.4,1.75,"#505b5d")+line(-4,-19,2,-20,"#586064",1.1),f"rotate({i*60})")
    prop("wheel",wheel,(-27,-27,54,54))
    front=path("M13 51 L37 22 59 8 116 7 142 17 168 51 186 65 188 100 165 112 46 110 17 96Z","#cfcec2",EDGE,2.7)+path("M36 47 L58 17 84 17 76 47Z","#47606f",EDGE,2)+path("M86 18 L135 23 154 52 79 47Z","#77949b",EDGE,2)+path("M94 20 L113 21 93 45 83 46Z","#acbbb5","none")+path("M21 58 L77 52 174 60 166 75 64 72Z","#e0deca",EDGE,1.5)+path("M63 73 L172 77 170 101 68 98Z","#aeb5af",EDGE,1.5)+rect(88,81,52,12,"#505b5d",EDGE,1.4,2)+rect(71,78,16,9,"#ffe1a1",EDGE,1)+rect(144,81,17,9,"#ffe1a1",EDGE,1)+path("M16 44 L36 29 39 59 22 66Z","#899693",EDGE,2)+ell(35,95,9,17,"#2b3036",EDGE,2)+ell(162,105,10,12,"#2b3036",EDGE,2)
    prop("pickup-front",front,(0,0,196,122))
    rear=path("M18 49 L39 15 135 14 159 43 174 57 174 110 14 109Z","#c5c8bc",EDGE,2.8)+rect(46,21,81,27,"#415968",EDGE,2,2)+path("M17 51 L37 40 153 40 172 54 164 71 23 73Z","#5d6464",EDGE,2)+rect(16,61,158,43,"#c3c6b9",EDGE,2,2)+rect(28,68,131,24,"none","#89918b",1.5)+rect(18,75,10,15,"#ad5348",EDGE,1)+rect(161,76,9,15,"#ad5348",EDGE,1)+rect(13,103,164,8,"#535b5d",EDGE,2)+rect(24,108,22,10,"#282e33",r=3)+rect(141,108,22,10,"#282e33",r=3)+rect(75,94,36,8,"#cbb16a",EDGE,1)
    prop("pickup-rear",rear,(0,0,189,125))
    frame=path("M0 0 L46 0 69 53 25 53Z M46 0 L25 53 M0 0 L25 53 M46 0 L63 -10","none","#262e33",4)+path("M-5 -5 L17 -5 M58 -11 L71 -11","none","#7d847d",3)+path("M23 0 L45 0","none","#8e9991",1.4)
    prop("bicycle",frame,(-10,-17,92,80))
    spokes=ell(0,0,29,29,"none","#262c33",3)+ell(0,0,26,26,"none","#8b9693",1.4)
    for i in range(12):spokes+=group(line(0,0,0,-26,"#88928f",.8),f"rotate({i*30})")
    prop("bike-wheel",spokes+ell(0,0,3,3,"#39454b"),(-32,-32,64,64))
def props():
    prop("flour",sack(),(-36,-60,72,68));prop("sugar",sack("#a7afa6","SUGAR"),(-36,-60,72,68));prop("ghee",tin(),(-19,-48,38,52))
    prop("spices",rect(1,4,31,20,"#ac8150",EDGE,1.6,2)+path("M1 6 L17 15 33 4 M17 15 L17 25","none","#674c38",1.3),(0,0,35,28))
    prop("ledger",path("M1 10 L86 4 106 31 15 39Z","#823f42",EDGE,2)+path("M15 31 L100 24 104 30 16 37Z","#d5bf94",EDGE,1.2)+path("M1 8 L86 2 103 25 15 33Z","#aa524b",EDGE,1.5)+path("M17 9 L30 29 M22 8 L35 28","none","#d4ad70",1.5)+text(60,19,"ACCOUNTS",7,"#e3c498",weight="bold"),(0,0,110,42))
    phone=path("M3 21 Q3 16 11 14 L43 11 Q49 12 52 18 L55 27 2 29Z","#333e42",EDGE,1.9)+ell(28,19,9,4,"#98a297","#222b32",1.4)+ell(28,19,4,1.8,"#475455")+path("M3 10 Q3 6 10 4 Q27 0 44 4 L50 7 47 12 38 11 35 8 18 9 13 14 5 14Z","#425053","#20282c",1.7)
    prop("landline",phone,(0,0,60,33))
    prop("smartphone",rect(1,1,21,42,"#1e2a32",EDGE,1.8,3)+rect(3,6,17,29,"#688c96",r=1)+ell(11,38,1.8,1.8,"#b5b7a6"),(0,0,24,45))
    prop("matches",path("M2 7 L33 2 44 14 13 20Z","#c8a26a",EDGE,1.3)+path("M13 20 L44 14 44 21 13 27Z","#765343",EDGE,1.2)+path("M2 7 L13 20 13 27 2 13Z","#79684f",EDGE,1.2)+group(ell(0,0,6,3,"#a34841"),"translate(22 11) rotate(-8)"),(0,0,47,29))
    for kind in ("cash","toy"):
        c="#c3c4a8" if kind=="cash" else "#e7a8ac";inkcol="#617568" if kind=="cash" else "#8c4671"
        a=rect(1,1,110,48,c,inkcol,1.8,2)+rect(4,4,104,42,"none",inkcol,1,2)
        if kind=="cash":
            a+=ell(26,25,13,16,"#a6b09b",inkcol,1.2)+path("M17 31 Q21 26 24 26 Q17 15 25 13 Q34 14 30 23 L33 27 32 31Z","#758476","none")+text(68,27,"₹500",17,inkcol,weight="bold",font="DejaVu Serif")+text(73,37,"FIVE HUNDRED",5.5,inkcol)
        else:
            a+=path("M17 15 l3 6 7 0 -5 5 2 7 -7 -4 -6 4 2 -7 -5 -5 7 0Z","#c46b91",inkcol,1)+text(69,23,"PLAY MONEY",10,inkcol,weight="bold")+text(70,35,"TOY SHOP",7,inkcol,weight="bold")
        prop(kind,a,(0,0,113,51))
    prop("bundle",path("M2 9 L74 3 92 15 19 22Z","#a4a48c",EDGE,1.4)+path("M19 22 L92 15 91 28 19 35Z","#b6b49a",EDGE,1.4)+path("M2 9 L19 22 19 35 2 21Z","#83907d",EDGE,1.4)+path("M36 6 L48 5 66 18 65 31 53 32 54 19Z","#a27d51","#715943",1),(0,0,96,37))
    prop("envelope",path("M1 5 L97 1 101 55 5 60Z","#c4a37c","#685344",1.8)+path("M2 6 L48 35 97 2 M5 59 L34 30 M101 55 L67 30","none","#927452",1.3)+text(51,47,"Mr. Gupta",9,"#8c3842",font="DejaVu Serif",extra='font-style="italic"'),(0,0,104,63))
    blanket=path("M0 39 Q15 23 47 18 Q72 -2 101 9 Q154 3 218 16 Q257 13 293 34 L295 50 Q143 62 4 54Z","#716880","#333745",2.5)+path("M13 48 Q103 36 182 43 T292 39 L294 49 Q141 61 7 54Z","#554f66","none")+path("M40 28 Q70 36 88 46 M130 18 Q160 22 173 33 M207 24 Q229 27 249 35","none","#a295a1",2)
    prop("blanket",blanket,(-2,0,302,64))

# Coastal plates use the exact production vector primitives, paper grain and palette.
COAST_DEFS=linear("sea","#435b6d","#253443")+linear("dawn","#807b86","#d5b69b")+linear("stone","#7f8a83","#49585d")+linear("brass","#cfb57e","#6b594a")+linear("glass","#91b0b4","#334f60")
DEFS+=COAST_DEFS
def tower(x,y,s=1):
    a=path("M-47 0 L-30 -212 29 -212 46 0Z","url(#stone)",EDGE,2.7)
    for j in range(5):
        yy=-32-j*37;w=43-j*3
        a+=path(f"M{-w} {yy} L{w} {yy} {w-2} {yy-16} {-w+2} {yy-16}Z","#8b5851","none")
        a+=line(-w,yy,w,yy,"#a19b89",.8)
    a+=rect(-38,-224,76,14,"#53636a",EDGE,2)+rect(-30,-264,60,39,"url(#glass)",EDGE,2.5)
    for xx in [-15,0,15]:a+=line(xx,-263,xx,-225,"#303d47",2)
    a+=path("M-43 -264 L0 -289 43 -264Z","#46525d",EDGE,2.3)+ell(0,-287,4,5,"#a8a087",EDGE,1)
    a+=arch(-12,-50,24,50)+ell(0,-245,12,15,"url(#lamp)")
    return group(a,f"translate({x} {y}) scale({s})")
def coastal_base(dawn=False):
    a=sky() if not dawn else rect(0,0,960,540,"url(#dawn)")+ell(718,178,26,26,"#efd3a2")
    a+=hills(234,"#455568",41,16)+hills(272,"#344b5a",89,13)+rect(0,285,960,255,"url(#sea)")
    r=random.Random(410)
    for _ in range(390):
        x=r.randrange(960);y=r.randrange(286,540);w=r.randrange(7,70)*(y-230)/310
        a+=path(f"M{x} {y} q{w*.4:.1f} -1 {w:.1f} 0","none",r.choice(["#597080","#536977","#3c5363","#73858b"]),r.uniform(.5,1.4))
    return a
def rockbank(d):
    return path(d,"#37434a",EDGE,2)+grain(402,(0,390,960,150),360,["#4a565c","#5d6060","#34434b"])
def dock():
    a=path("M0 393 L960 400 960 540 0 540Z","url(#wood)",EDGE,2.5)
    for y in range(408,540,18):
        a+=line(0,y,960,y,"#403a3b",2)+line(0,y+3,960,y+3,"#927755",1)
    for x in range(30,960,98):
        a+=rect(x,365,15,80,"#6b6050",EDGE,1.8,2)+ell(x+7,366,9,3,"#ab9065",EDGE,.8)
        a+=path(f"M{x+6} 385 Q{x+55} 400 {x+103} 385","none","#ad916c",2.5)
    a+=grain(43,(0,405,960,135),420,["#8b7057","#53473f","#aa8861"],False)
    return a
def harbor(dawn=False):
    a=coastal_base(dawn)
    a+=path("M653 319 Q730 279 809 300 L888 330 960 327 960 408 629 381Z","#414f56",EDGE,2)+tower(782,329,.90)
    for i in range(5):
        x=15+i*100;y=344-i%3*9
        a+=rect(x,y-76,88,76,"#56605d",EDGE,1.7)+path(f"M{x-8} {y-75} L{x+44} {y-111} {x+95} {y-75}Z","#4b4544",EDGE,2)
        for xx in [x+13,x+58]:a+=rect(xx,y-59,17,24,"#9c9877" if dawn else "#d3b36e",EDGE,1.3)+line(xx+8,y-59,xx+8,y-35,"#56534b",1)
        a+=rect(x+34,y-42,20,42,"#424b4d",EDGE,1.5)
    a+=dock()+bulb(122,352,.9)+ell(122,363,78,76,"url(#lamp)")
    return a
def causeway():
    a=coastal_base()+path("M561 309 Q670 281 745 308 L795 350 530 353Z","#3c4b50",EDGE,2)+tower(671,322,.81)
    a+=path("M-70 540 L480 353 608 320 680 320 960 540Z","url(#stone)",EDGE,2.5)
    for i in range(10):
        y=347+i*i*2.4;d=(y-320)*1.75
        a+=line(635-d,y,635+d,y,"#4b5455",1.8)
        for j in range(5):a+=line(635-d+j*d/2,y,635-d+j*d/2-9,y+11,"#556063",1)
    return a+grain(122,(0,414,960,126),240,["#6c7775","#485559","#91938a"])
def sea():
    return coastal_base()+path("M0 345 L70 303 189 318 220 349 0 386Z","#48545a",EDGE,2)+tower(145,343,.89)+path("M0 473 L134 457 210 482 312 480 432 540 0 540Z","#3d4849",EDGE,2)+path("M960 470 L800 463 710 497 665 540 960 540Z","#3d4849",EDGE,2)
def room():
    a=rect(0,0,960,540,"url(#wall)")+rect(0,0,960,428,"url(#stone)")
    for row,y in enumerate(range(0,420,36)):
        a+=line(0,y,960,y,"#4f5554",1.6)+line(0,y+2,960,y+2,"#9b9b8b",.7)
        for x in range(-50+(row%2)*48,960,98):a+=line(x,y,x,y+36,"#59605d",1.3)
    a+=grain(303,(0,0,960,420),1800,["#66726c","#919386","#555e5d"])
    a+=path("M0 428 L960 428 960 540 0 540Z","url(#floor)",EDGE,2)
    for x in range(-300,1300,130):a+=line(480+(x-480)*.23,428,x,540,"#494043",1.7)
    for y in [448,477,515]:a+=line(0,y,960,y,"#494043",1.6)
    return a
def window(x,y,w,h):
    return path(f"M{x} {y+h} L{x} {y+w*.42} Q{x+w*.5} {y-w*.36} {x+w} {y+w*.42} L{x+w} {y+h}Z","url(#night)",EDGE,4)+line(x+w/2,y+8,x+w/2,y+h,"#788886",4)+line(x,y+h*.54,x+w,y+h*.54,"#788886",4)
def entry():
    a=room()+window(70,69,200,295)+rect(499,65,400,293,"#4b504d",EDGE,3)
    for i in range(16):
        x=519+i%4*92;y=80+i//4*65
        a+=rect(x,y,78,40,"url(#brass)",EDGE,1.2,2)+text(x+39,y+15,["NORTH STAR","ELIAS REED","J. HART","1896"][i%4],8,"#403a34",weight="bold")+line(x+13,y+26,x+65,y+26,"#75644b",1)
    a+=rect(686,248,92,38,"#c5a66c",EDGE,2,2)+text(732,270,"IVO FLINT",10,"#493a32",weight="bold")+bulb(481,89)+ell(481,99,190,173,"url(#lamp)")
    return a
def radio():
    a=room()+window(62,54,216,290)+rect(510,302,386,126,"url(#wood)",EDGE,2)+rect(491,288,427,17,"#a47b55",EDGE,2)
    a+=rect(616,170,217,116,"url(#iron)",EDGE,2.7,7)+rect(632,186,185,35,"#a7b38d",EDGE,1.7,2)+text(724,207,"NORTH STAR    02:17",12,"#344a42",weight="bold")
    for x in [648,682,766,801]:a+=ell(x,247,11,11,"#697d7c",EDGE,1.8)+line(x,239,x+2,246,"#c5c5ab",1.3)
    a+=path("M833 257 Q892 287 869 337","none",EDGE,3)+rect(865,336,13,9,"#302f33",EDGE,1)
    return a+bulb(475,100)+ell(475,111,200,180,"url(#lamp)")
def stairs():
    a=room()+window(87,57,204,272)+rect(359,337,129,90,"url(#wood)",EDGE,2)+rect(368,346,110,72,"none","#a58a64",1.5)+text(423,381,"SPARE LENS",12,"#e1c895",weight="bold")
    for i in range(10):
        x=535+i*34;y=427-i*39
        a+=path(f"M{x} {y} L{x+220} {y} {x+240} {y-22} {x+20} {y-22}Z","#7e8275",EDGE,2)+line(x+16,y-22,x+16,y-118,"#b0ad93",3.2)
    return a+line(551,309,866,-41,"#b9b49b",5)
def lantern():
    a=room()
    for x in [10,250,490,730]:a+=window(x,8,215,309)
    a+=rect(0,311,960,19,"#8c9384",EDGE,2)
    a+=ell(490,412,130,45,"#3a4a50",EDGE,2)+rect(417,238,146,170,"url(#iron)",EDGE,2.5)
    for y in range(258,400,20):a+=ell(490,y,72,14,"none","#a8af99",2)
    a+=rect(563,318,79,12,"#8f9888",EDGE,2)+ell(644,324,12,12,"#b19b72",EDGE,2)
    return a+ell(490,240,150,150,"url(#lamp)")
if __name__=="__main__":
    for name,fn in [("harbor",harbor),("causeway",causeway),("entry",entry),("radio",radio),("stairs",stairs),("lantern",lantern),("sea",sea),("dawn",lambda:harbor(True))]:plate(name,fn())
