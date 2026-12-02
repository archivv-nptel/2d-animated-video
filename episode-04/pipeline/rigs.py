"""Build the four editable OpenBone dolls and their painted, pivoted replacement parts."""
import json
from vector import *

PALETTES={
 "R":("#b96e4c","#e2a16c","#975337","#226b65","#174646","#c3a16b","#332e36","#252029"),
 "J":("#a96d4c","#e1aa7c","#935b42","#a66a46","#643e32","#d6b77b","#353c50","#342b29"),
 "W":("#a4775a","#d2a17c","#815747","#47746e","#2c4b50","#b8ad83","#353a3c","#c5c0ae"),
 "G":("#829c9b","#b9cfbf","#5a797d","#465e6d","#2b4051","#a3b6aa","#26333d","#4a5658")}
FACEBOX=(-58,-108,120,129)
def ink(d,c=INK,w=1.8):return path(d,"none",c,w)
def build(role):
    mid,skin,shade,shirt,dark,trim,pants,hair=PALETTES[role]
    folder=ROOT/"assets/rigs"/role
    parts=folder/"parts";parts.mkdir(parents=True,exist_ok=True)
    name={"R":"Unused","J":"Milo Vale","W":"Ivo Flint","G":"The Echo"}[role]
    bones=[];slots=[];attachments={};images=[]
    def bone(key,parent,x,y,length=0):
        bones.append(dict(id=key,name=key,parent=parent,length=length,x=x,y=-y,rotation=0,scaleX=1,scaleY=1,shearX=0,shearY=0,inherit="normal"))
    def slot(key,pivot,default,variants):
        slots.append(dict(id=key,name=key,bone=pivot,color="#ffffff",attachment=default,blend="normal"))
        alts={}
        for label,(art,box) in variants.items():
            asset=key+"-"+label
            x,y,w,h=box
            out=parts/(asset+".svg")
            out.write_text(svg(art,box,(w*3,h*3)))
            images.append(dict(id=asset,name=asset,src="parts/"+asset+".png",width=w*3,height=h*3))
            alts[label]=dict(type="region",name=label,image=asset,x=x+w/2,y=-(y+h/2),rotation=0,scaleX=1,scaleY=1,width=w,height=h,color="#ffffff")
        attachments[key]=alts
    bone("root",None,0,0)
    bone("hips","root",0,-178)
    bone("torso","hips",0,0)
    bone("head","torso",0,-112)
    for side,x in (("far",20),("near",-24)):
        bone(side+"Thigh","hips",x,0,78);bone(side+"Shin",side+"Thigh",0,78,82);bone(side+"Foot",side+"Shin",0,82)
        bone(side+"Arm","torso",31 if side=="far" else -36,-96,57)
        bone(side+"Fore",side+"Arm",0,57,52);bone(side+"Hand",side+"Fore",0,52)
    def leg(side):
        shadow="#292c39" if side=="far" else pants
        thigh=path("M-15 -6 Q0 -16 16 -7 L16 39 11 81 Q2 88 -11 81 L-16 35Z",shadow)+path("M8 5 L15 1 13 63 7 80 -1 81 4 42Z","#252936","none")+ink("M-8 53 Q-1 58 3 66","#62606a",1)
        shin=path("M-11 -5 Q0 -11 12 -4 L9 39 13 79 Q4 85 -11 80 L-9 43Z",shadow)+path("M6 12 L11 7 8 46 11 76 3 78Z","#252936","none")+ink("M-8 70 L7 74 M-8 75 L7 78","#66616b",1)
        foot=path("M-10 -4 L9 -4 12 3 Q16 6 25 7 Q31 9 29 15 L-13 16Z","#463c36")+path("M-13 12 Q6 14 29 10 L29 16 -13 18Z","#24252a")+ink("M3 2 L10 5 M6 0 L13 3","#a18c72",1)
        for key,art,box in (("Thigh",thigh,(-20,-15,40,105)),("Shin",shin,(-17,-12,34,101)),("Foot",foot,(-16,-8,50,30))):slot(side+key,side+key,"base",{"base":(art,box)})
    def hands():
        openp=path("M-8 -4 Q-3 -8 6 -3 L10 4 17 2 Q21 3 18 7 L12 11 25 10 Q29 11 26 14 L14 18 23 17 Q27 18 24 21 L11 25 17 25 Q19 28 13 30 L3 31 Q-4 29 -8 23 L-11 9Z",skin)+ink("M1 17 Q6 20 12 18 M-1 10 Q2 13 4 16",shade,1.1)
        point=path("M-8 -4 Q-2 -7 6 -1 L11 6 29 1 Q34 1 33 5 L14 13 14 18 Q13 29 1 28 L-7 24 -10 10Z",skin)+ink("M1 17 L9 14 M1 22 L9 19",shade,1.4)
        fist=path("M-8 -3 Q0 -8 7 -2 L11 4 Q16 5 15 12 L12 23 Q6 29 -2 25 L-10 18 -10 7Z",skin)+ink("M0 8 Q7 7 9 11 M-3 14 L6 18 M-3 19 L4 22",shade,1.2)
        money=group(rect(-20,-12,45,25,"#abaf91",INK,1.7,2)+rect(-17,-10,39,18,"none","#586f65",1)+rect(-3,-12,9,25,"#b18558"),"rotate(-9)")
        phone=group(rect(-9,-24,18,36,"#202936","#11171e",2,3)+rect(-6,-19,12,23,"#526e7a")+ell(0,8,2,2,"#d1b889"),"rotate(-9)")
        receiver=path("M-15 -24 Q-9 -31 -1 -24 L3 -13 -2 -8 Q-4 0 5 10 L11 8 19 17 Q20 22 12 26 C1 27 -14 5 -15 -9Z","#34474a","#172328",2)+ink("M-10 -21 L-5 -15 M7 15 L12 21","#92a5a0",1.6)
        torch=group(rect(0,-3,33,10,"#445b63",INK,1.5,2)+path("M28 -4 L40 -10 44 -8 44 13 39 14 28 7Z","#637e80")+rect(40,-8,4,20,"#ffdf97"),"translate(-5 2)")
        letter=group(rect(-13,-15,40,33,"#e7d1a3","#5e4637",1.6)+ink("M-7 -7 L18 -7 M-7 -2 L12 -2 M-7 3 L17 3","#963f3f",1),"rotate(-7)")
        pencil=group(rect(-3,-22,4,43,"#e0aa51",INK,1,1)+path("M-3 20 L1 20 -1 27Z","#554032"),"rotate(27)")
        return {k:(s,(-36,-37,88,83)) for k,s in {"idle":fist,"open":openp,"point":point,"phone":phone+fist,"receiver":receiver+fist,"cash":money+fist,"torch":torch+fist,"letter":letter+fist,"write":pencil+fist,"grip":fist}.items()}
    def arm(side):
        upper=path("M-13 -5 Q-5 -16 8 -10 Q16 -8 16 4 L13 36 10 56 Q1 63 -11 56 L-16 18Z",shirt if side=="near" else dark)+path("M7 -6 Q17 -2 14 15 L10 53 3 55 6 17Z",dark,"none")+ink("M-12 45 Q-2 50 10 47",trim,1)
        if role in ("R","J"): upper+=path("M-13 34 Q-1 39 13 34 L11 52 Q1 57 -12 49Z",trim if role=="J" else dark)+ink("M-10 39 L9 42","#e6bb88",1)
        forecolor=skin if role in ("J","R") else shirt
        fore=path("M-10 -4 Q0 -10 10 -3 Q10 12 8 25 L8 48 5 55 -7 55 -10 32 Q-14 13 -10 -4Z",forecolor)+path("M6 4 Q13 0 9 24 L7 52 2 52 4 27Z",shade if role in ("J","R") else dark,"none")+ink("M-7 4 Q-4 8 -2 9",shade,1.2)
        if role in ("W","G"):fore+=path("M-10 43 L8 44 8 53 -8 54Z",dark)+ell(4,48,1.8,1.8,trim)
        slot(side+"Arm",side+"Arm","base",{"base":(upper,(-20,-16,42,80))})
        slot(side+"Fore",side+"Fore","base",{"base":(fore,(-17,-12,35,74))})
        slot(side+"Hand",side+"Hand","idle",hands())
    leg("far");leg("near");arm("far")
    def torso(back=False):
        cloth=path("M-41 -99 Q-37 -109 -17 -111 L-10 -124 11 -122 17 -110 Q31 -108 38 -99 L39 -65 31 -31 34 6 Q-1 16 -40 7 L-35 -36 -43 -70Z",shirt)
        cloth+=path("M-35 -94 Q-29 -76 -25 -65 L-29 -33 -23 7 -39 5 -34 -37Z",dark,"none")+path("M31 -91 L38 -91 37 -63 29 -31 34 5 17 8 Q23 -15 20 -34Z",dark,"none")
        if role=="G":
            cloth+=path("M-36 -61 L25 -62 35 40 12 39 4 24 -3 41 -43 43Z",shirt)+path("M-37 -96 L-17 -112 -5 -81 -23 -41 -17 -76Z",dark)+path("M15 -111 L32 -99 22 -76 28 -72 -2 -38 6 -84Z",dark)
        if back:return cloth+ink("M-30 -89 Q0 -83 28 -88 M-22 -29 Q-7 -25 1 -15",dark,2.2)
        cloth+=path("M-15 -111 L-9 -124 12 -123 18 -111 7 -90 -5 -86Z",mid)+path("M-16 -110 L4 -96 -6 -82 -23 -104Z",trim)+path("M14 -112 L24 -106 13 -85 4 -96Z",trim)
        cloth+=ink("M3 -94 Q5 -53 3 -4",dark,2)+ink("M-24 -32 Q-10 -30 -3 -22 M10 -24 Q19 -32 25 -32",dark,1.5)
        if role in ("J","W","R"):
            cloth+=path("M13 -73 L31 -75 29 -53 21 -49 13 -52Z",dark)+ink("M14 -69 L29 -71",trim,1.5)
        for y in (-76,-58,-40,-20):cloth+=ell(5,y,1.7,1.8,trim,INK,.65)
        if role=="J":
            cloth+=path("M-32 -97 L-22 -104 -15 -69 -22 -61Z","#b99c62",INK,1.3)+path("M20 -104 L29 -98 22 -65 14 -69Z","#b99c62",INK,1.3)+ink("M-24 -43 Q-13 -36 -7 -36",trim,1.4)
        if role=="W":
            cloth+=path("M-20 -114 L16 -112 21 -99 7 -87 -21 -99Z","#813f38")+path("M-12 -102 L1 -97 -7 -53 -19 -57Z","#713a35")+ink("M-15 -94 L4 -89 M-15 -68 L-5 -65","#c28c57",2)
        return cloth
    slot("coat","torso","front",{"front":(torso(),(-52,-130,104,180)),"back":(torso(True),(-52,-130,104,180))})
    def head(view):
        front=view=="front";back=view=="back";f=0 if front else 6
        art=path("M-16 -25 L14 -24 16 0 Q7 9 -4 7 L-18 -2Z",mid)+path("M-16 -20 Q1 -7 14 -13 L14 -5 Q0 1 -15 -5Z",shade,"none")
        shape=("M-35 -71 Q-37 -90 -9 -94 Q19 -100 35 -79 L37 -62 Q43 -67 46 -58 L43 -40 36 -35 Q32 -15 17 -7 Q3 -1 -12 -9 L-28 -25 -34 -40 Q-44 -40 -46 -52 Q-49 -65 -39 -63Z"
          if front else "M-37 -68 Q-37 -92 -9 -94 Q17 -99 34 -82 Q40 -74 37 -59 L38 -47 44 -39 Q46 -36 39 -33 L35 -32 33 -20 Q31 -9 13 -5 Q-2 -2 -15 -13 L-28 -27 -33 -42 Q-43 -40 -47 -54 Q-50 -68 -39 -63Z")
        art+=path(shape,skin,INK,2.8)
        art+=path("M-38 -61 Q-38 -37 -27 -37 L-20 -44 Q-21 -20 -2 -9 Q-18 -15 -29 -27 L-33 -42 Q-44 -42 -45 -54Z",mid,"none")
        art+=ink("M-40 -54 Q-38 -60 -33 -53 L-35 -48",shade,1.7)
        if role=="R":
            art+=path("M-39 -52 Q-47 -64 -43 -77 Q-49 -84 -42 -90 L-34 -94 Q-28 -106 -12 -103 Q4 -108 14 -103 Q28 -109 38 -102 Q50 -97 36 -84 Q28 -78 12 -81 Q-2 -84 -15 -76 L-23 -58 -25 -48 -33 -49 -33 -65Z",hair,INK,2.7)+ink("M-34 -87 Q-15 -101 3 -96 M-8 -88 Q13 -97 27 -91","#5c4a43",1.9)
        elif role=="J":
            art+=path("M-39 -53 Q-47 -64 -43 -80 Q-46 -95 -26 -101 Q-9 -112 9 -100 Q27 -104 43 -91 L39 -83 Q28 -77 10 -80 L-3 -70 -4 -79 Q-17 -75 -23 -58 L-28 -48 -33 -51 -32 -62Z",hair,INK,2.6)+ink("M-41 -81 L-28 -83 -19 -90 M-6 -91 Q7 -94 19 -88","#475058",2)
        elif role=="W":
            art+=path("M-40 -62 Q-39 -79 -27 -84 L-21 -79 -28 -54 -32 -49 -34 -62Z",hair)+path("M-43 -77 Q-48 -92 -35 -103 Q-11 -112 16 -103 Q35 -98 37 -84 L27 -79 -10 -79 -36 -72Z","#485f68")+path("M-42 -77 Q-6 -94 36 -85 L45 -80 Q17 -73 -24 -72Z","#2c424a")+ink("M-36 -91 Q-13 -98 21 -91","#c1ad7c",2)+ink("M-3 -91 L7 -91 M2 -96 L2 -83",trim,1.4)
        else:
            art+=path("M-40 -57 Q-49 -73 -41 -91 L-29 -102 Q-9 -109 15 -99 L35 -89 39 -77 29 -80 24 -72 15 -84 2 -78 -5 -84 -11 -72 -16 -76 -27 -57 -30 -44Z",hair,INK,2.4)+ink("M-35 -82 L-22 -94 -12 -94 M8 -93 L24 -83","#616974",1.8)
        if back:
            art+=path("M-38 -75 Q-33 -93 -9 -95 Q25 -100 36 -78 L39 -54 34 -34 26 -24 20 -15 12 -22 1 -14 -11 -21 -19 -17 -30 -31 -38 -48Z",hair)+ink("M-29 -63 Q-25 -45 -17 -40 M0 -50 L12 -33","#59606a",1.8)
            return art
        if front:art+=ink("M2 -53 Q2 -46 -2 -38 Q4 -34 11 -39",shade,1.9)
        else:art+=path("M14 -53 Q14 -47 20 -39 L15 -35 9 -37","none",shade,2)
        art+=ink("M-16 -35 Q-9 -32 -5 -34 M18 -14 Q11 -11 5 -14",mid,1.4)
        if role=="J":
            art+=ink("M-18 -31 l2 -1 M-13 -29 l1 -1 M-9 -31 l1 -1",shade,1.4)
        if role=="W":
            art+=path("M-30 -27 Q-20 -12 -7 -7 Q9 1 24 -12 L31 -27 20 -16 12 -11 3 -15 -10 -11 -19 -18Z","#b7b5a7",INK,1.5)+ink("M-20 -19 L-12 -12 M20 -19 L15 -12","#787f78",1.2)
            art+=path("M-7 -29 Q0 -35 9 -32 Q15 -34 20 -31 L29 -25 Q23 -24 19 -27 L14 -25 8 -29 1 -25 -7 -23Z",hair,INK,1.4)+ink("M-22 -43 Q-14 -39 -5 -41 M21 -42 L31 -44 M-14 -24 L-10 -18",shade,1.3)
        if role=="G":
            art+=path("M-32 -36 Q-12 -21 3 -22 Q20 -19 37 -31 L34 -12 Q22 2 -7 1 L-22 -8Z","#495361","#222936",2)+ink("M-21 -26 Q7 -11 31 -22 M-14 -13 Q5 -6 22 -13","#77818b",1.4)
        return art
    variants={v:(head(v),FACEBOX) for v in ("three","front","back")}
    slot("face","head","three",variants)
    def eyeart(mode,front=False):
        out=""
        for i,(x,y,s) in enumerate([(-12,-53,1),(18 if front else 23,-54,0.80 if not front else .94)]):
            if role=="G":
                out+=group(path("M-14 -1 Q-12 -10 0 -9 Q10 -10 14 -4 L12 2 Q8 9 2 12 Q-6 10 -13 6Z","#68727c","none")+path("M-11 4 Q0 10 12 3 Q9 11 1 12Z","#56616f","none")+ink("M-8 12 Q0 14 7 11","#737d84",1.1),f"translate({x} {y}) scale({s} 1)")
            if mode=="closed":
                out+=ink(f"M{x-10*s} {y+1} q{9*s} 5 {18*s} -1",INK,2);continue
            h={"open":5.3,"half":2.4,"wide":8.6,"angry":3.8}[mode]
            d=f"M{x-10*s} {y+1} Q{x} {y-2*h} {x+10*s} {y} Q{x+2*s} {y+h*1.5} {x-10*s} {y+1} Z"
            out+=path(d,"#ede2cd",INK,1.65)+ell(x+(2 if not front else 0),y,2.9*s,min(3.6,h),"#292b2d")+ell(x+2,y-1.25,0.8,.8,"#fff1d9")
            if role=="W":out+=ink(f"M{x-7*s} {y+h+2} q{6*s} 3 {13*s} -1","#9a5c55",1)
        return out
    eyes={view+"-"+m:(eyeart(m,view=="front"),(-37,-71,82,38)) for view in ("three","front") for m in ("open","half","closed","wide","angry")}
    slot("eyes","head","three-open",eyes)
    def browart(mode,front):
        res=""
        for i,(x,s) in enumerate([(-13,1),(19 if front else 23,.76)]):
            y=-64
            tilt={"neutral":0,"angry":5,"worried":-4,"greedy":(-5 if i==0 else 2),"terrified":-5}[mode]*(1 if i==0 else -1)
            lift=-3 if mode in ("terrified","greedy") else 0
            res+=group(path("M-12 1 Q-7 -4 0 -4 L10 -2 10 1 Q0 -1 -11 4Z",hair if role!="W" else "#686858",INK,.9),f"translate({x} {y+lift}) rotate({tilt*2.2}) scale({s} 1)")
        return res
    brows={v+"-"+b:(browart(b,v=="front"),(-40,-82,87,34)) for v in ("front","three") for b in ("neutral","angry","worried","greedy","terrified")}
    slot("brows","head","three-neutral",brows)
    def mouth(v):
        if v=="X":return ink("M-9 0 Q-1 2 9 -1","#633d36",1.7)
        if v=="A":return ink("M-10 0 Q0 -2 10 0 M-6 2 Q0 4 6 2","#633d36",1.5)
        widths={"B":11,"C":9,"D":9,"E":7,"F":4,"G":9,"H":8};depth={"B":3,"C":6,"D":11,"E":7,"F":4,"G":4,"H":5}
        w,h=widths[v],depth[v]
        d=f"M{-w} -1 Q0 {-h*.8} {w} -1 Q{w-1} {h} 1 {h} Q{-w+1} {h} {-w} -1Z"
        a=path(d,"#653735","#39292b",1.45)
        if v in "BCDG":a+=path(f"M{-w+1} -1 Q0 {-h*.62} {w-1} -1 Q2 2 {-w+1} 0Z","#ead9c0","none")
        if v in "CDH":a+=path(f"M{-w+3} {h-1.5} Q0 {h-5} {w-3} {h-2} Q0 {h+1} {-w+3} {h-1.5}Z","#b76d66","none")
        return a
    mouths={}
    for v in ("front","three"):
        for k in "ABCDEFGHX":
            mouths[v+"-"+k]=(group(mouth(k),f"translate({4 if v=='front' else 11} {-22 if role!='G' else -21})"),(-20,-40,58,39))
    slot("mouth","head","three-X",mouths)
    arm("near")
    timeline=lambda b,p,vals:dict(target="bone",id=b,property=p,keys=[dict(time=t,value=v,curve=[.42,0,.58,1]) for t,v in vals])
    animations=[dict(id="idle",name="idle",events=[],duration=3.2,timelines=[timeline("torso","y",[(0,0),(1.6,1.9),(3.2,0)]),timeline("head","rotation",[(0,-1),(1.6,1),(3.2,-1)])])]
    for action,step in (("walk",21),("pedal",38)):
        trs=[]
        for i,side in enumerate(("near","far")):
            k=step*(1 if i==0 else -1)
            trs += [timeline(side+"Thigh","rotation",[(0,k),(.5,-k),(1,k)]),timeline(side+"Shin","rotation",[(0,-8),(.5,-abs(k)),(1,-8)])]
        animations.append(dict(id=action,name=action,events=[],duration=1,timelines=trs))
    doc=dict(format="openbone",version=1,name=name,width=320,height=445,originX=146,originY=411,background="#9a9990",fps=24,images=images,skeleton=dict(bones=bones,slots=slots,skins=[dict(id="default",name="default",attachments=attachments)],ik=[],transform=[],path=[],physics=[]),events=[],animations=animations,stateMachines=[],scripts=[],audio=dict(master=1,muted=False,assets=[],buses=[],sounds=[]))
    (folder/(role+".obone")).write_text(json.dumps(doc,indent=1)+"\n")
if __name__=="__main__":
    for role in "JWG":build(role)
