#!/usr/bin/env python3
"""Original Rocky and Leon geometry and pixel art for DTN's JSON model system."""
from pathlib import Path
import math,json,random
from PIL import Image,ImageDraw
ROOT=Path(__file__).resolve().parents[1]
ASSETS=ROOT/'src/main/resources/assets/dtnxsnowyspirit'
SIZE=128
def part(id,pivot,cubes=(),children=(),rot=None):
    d={'id':id,'pivot':list(pivot)}
    if cubes:d['cubes']=list(cubes)
    if children:d['children']=list(children)
    if rot:d['rotation']=list(rot)
    return d

def rgb(c):return tuple(int(c[i:i+2],16) for i in (0,2,4))
def mix(a,b,t):return tuple(round(x+(y-x)*t) for x,y in zip(a,b))
def shade(c,v):return tuple(max(0,min(255,round(x+v))) for x in c)
PALETTE={
'rocky_coat':('211f20','48433e','857971'),
'rocky_scruff':('2d2927','746659','b29b82'),
'rocky_face':('615044','b49b77','e4cbaa'),
'rocky_beard':('73665a','c8b69b','f3e0c3'),
'rocky_ear':('1e1b19','3d3530','78644f'),
'rocky_paw':('77654e','d3c09d','f5e1bc'),
'rocky_chest':('665448','bcaa8f','f1ddba'),
'rocky_eye':('201714','493025','a16f41'),
'leon_coat':('9f582c','ce8d49','f0bb7a'),
'leon_chest':('ba854e','edd6b5','fff3da'),
'leon_face':('a96636','dca05c','f8c989'),
'leon_muzzle':('bca88c','eee1cb','fff4e4'),
'leon_ear':('6b3e24','b6753b','e9aa62'),
'leon_paw':('a5744b','e9d7ba','fff0d6'),
'leon_eye':('201613','543623','a77949'),
'rocky_nose':('121315','29282a','545455'),
'leon_nose':('392728','80574f','bd9080'),
'mouth':('261d1e','46302b','705052'),
'pink_tongue':('8f4147','c66a73','e48b93'),
'collar':('b7b7b7','eeeeee','ffffff'),
}
def _dot(a,b):return sum(x*y for x,y in zip(a,b))
def _add(a,b):return tuple(x+y for x,y in zip(a,b))
def _sub(a,b):return tuple(x-y for x,y in zip(a,b))
def _mul(m,p):return tuple(_dot(r,p) for r in m)
def _product(a,b):return tuple(tuple(_dot(r,c) for c in zip(*b)) for r in a)
def _rotation(rot):
    x,y,z=map(math.radians,rot);cx,sx=math.cos(x),math.sin(x);cy,sy=math.cos(y),math.sin(y);cz,sz=math.cos(z),math.sin(z)
    return _product(_product(((cz,-sz,0),(sz,cz,0),(0,0,1)),((cy,0,sy),(0,1,0),(-sy,0,cy))),((1,0,0),(0,cx,-sx),(0,sx,cx)))
def separate_coplanar(parts):
    """Separate overlapping coplanar outward faces in the bind pose.
    This is a geometry check, not a guarantee against pose-dependent intersections."""
    accepted=[];fixed=0
    def faces(c,M,t):
        i=c.get('inflate',0)
        low=[v-i for v in c['from']]; high=[v+i for v in c['to']]
        result=[]
        for axis in range(3):
            u,v=[k for k in range(3) if k!=axis]
            for sign in (-1,1):
                n=_mul(M,tuple(sign if k==axis else 0 for k in range(3)))
                U=_mul(M,tuple(1 if k==u else 0 for k in range(3))); V=_mul(M,tuple(1 if k==v else 0 for k in range(3)))
                corners=[]
                for A in (low[u],high[u]):
                    for B in (low[v],high[v]):
                        p=[0.,0.,0.];p[axis]=low[axis] if sign<0 else high[axis];p[u]=A;p[v]=B
                        corners.append(_add(_mul(M,p),t))
                result.append((n,U,V,_dot(n,corners[0]),corners))
        return result
    def collides(fs):
        for n,U,V,d,pts in fs:
            for n2,U2,V2,d2,pts2 in accepted:
                if _dot(n,n2)<.999999 or abs(d-d2)>.009:continue
                overlap=True
                for ax in (U,V,U2,V2):
                    a=[_dot(ax,p) for p in pts];b=[_dot(ax,p) for p in pts2]
                    if min(max(a),max(b))-max(min(a),min(b))<.025:overlap=False;break
                if overlap:return True
        return False
    def visit(p,M,t):
        nonlocal fixed
        r=_rotation(p.get('rotation',[0,0,0]));pivot=p['pivot']
        newM=_product(M,r); newt=_add(t,_mul(M,_sub(pivot,_mul(r,pivot))))
        for c in p.get('cubes',[]):
            old=c.get('inflate',0);fs=faces(c,newM,newt)
            if collides(fs):
                for step in range(1,11):
                    c['inflate']=round(old+step*.024,4)
                    fs=faces(c,newM,newt)
                    if not collides(fs):fixed+=1;break
            accepted.extend(fs)
        for child in p.get('children',[]):visit(child,newM,newt)
    for p in parts:visit(p,((1,0,0),(0,1,0),(0,0,1)),(0,0,0))
    return fixed
class Atlas:
    def __init__(self,breed):
        self.breed=breed;self.im=Image.new('RGBA',(SIZE,SIZE),(0,0,0,0))
        self.x=1;self.y=1;self.row=0;self.seed=0;self.cubes=[];self.collar=Image.new('RGBA',(SIZE,SIZE),(0,0,0,0))
    def color(self,mat,face,x,y,w,h,tag):
        rng=random.Random(self.seed*9349 + x*3127 + y*7121 + sum(map(ord,face))*17)
        dark,mid,light=map(rgb,PALETTE[mat])
        # Hand-shaped patches with restrained directional texture variation.
        v=rng.random()
        c=mix(mid,light,.36) if v>.79 else mix(dark,mid,.62) if v<.24 else mid
        if self.breed=='rocky' and mat.startswith('rocky_') and 'nose' not in mat:
            streak=(x+2*y+self.seed)%7
            if streak in (0,1):c=mix(c,light,.36)
            elif streak==5:c=mix(c,dark,.24)
        if 'nose' in mat:
            if face=='north' and y==0:c=mix(mid,light,.50)
            if face=='north' and x in (0,w-1) and y==h-1:c=dark
        if tag in ('head','rocky_crown','rocky_forehead','rocky_cheek','rocky_brow'):
            if self.breed=='rocky':
                # Hand-placed color fields: black temples/ears, pepper-gray
                # center part, wheat-beige eyebrows and long wiry cheeks.
                edge=min(x,w-1-x)
                midline=(w%2 and x==w//2) or (w%2==0 and x==w//2-1)
                if face=='north':
                    if tag=='rocky_crown':
                        c=rgb('9b9486') if midline else rgb('403a33')
                    elif tag=='rocky_forehead':
                        if midline:c=rgb(('a29a8c','b4aa96','bfb39f','aa9e8a')[min(y,3)])
                        elif y==0:c=rgb('413a31') if edge==0 else rgb('716451')
                        elif y==1:c=rgb('b8a17e') if edge>0 else rgb('74634d')
                        elif y==2:c=rgb('d3bc94') if edge>0 else rgb('a18b6e')
                        else:c=rgb('b9a17c') if edge>0 else rgb('9a8569')
                    elif tag in ('rocky_cheek','rocky_brow'):
                        c=mix(rgb('9a856a'),rgb('d6c39f'),.30+v*.45)
                    elif y<2:c=mix(rgb('3b3732'),rgb('776c5d'),.3+v*.2)
                    else:c=mix(rgb('72604d'),rgb('bba17b'),.35+v*.45)
                elif face=='up':
                    c=mix(rgb('38342f'),rgb('afa89a'),.78 if midline else .1+v*.25)
                elif tag in ('rocky_cheek','rocky_brow'):
                    c=mix(rgb('645748'),rgb('bca483'),.52+v*.25)
                else:
                    c=mix(rgb('443d35'),rgb('97846a'),.18+v*.24+(y/max(1,h-1))*.22)
            elif face=='north':
                if x==w//2-1 and y>=2:c=mix(c,rgb('fff1d9'),.88)
                if x==w//2 and y>=3:c=mix(c,rgb('fff1d9'),.86)
                if y==1 and x in (1,w-2):c=mix(c,rgb('f6c88d'),.35)
        if tag in ('eye_left','eye_right'):
            # Minimal Minecraft-style horizontal pair: one pale outer
            # texel and one black inner texel. No rims or highlights.
            if face!='north':return (0,0,0,0)
            outer_x=1-x if tag=='eye_left' else x
            return rgb(('d6d2c8' if self.breed=='rocky' else 'e5e3de') if outer_x==0 else '101013')+(255,)
        if tag=='rocky_bridge':
            if face in ('north','up'):
                c=mix(rgb('89857a'),rgb('c5b9a0'),.30+v*.40)
        if tag=='upper_muzzle' and face=='north':
            if self.breed=='leon':c=mix(c,rgb('f2e7d6'),.36)
        if tag=='paw' and face=='north' and y==h-1:
            if x%2==0:c=mix(c,dark,.38)
        if 'leon' in mat and tag=='leg' and y>=h-2 and face in ('north','west','east','south'):
            c=mix(c,rgb('e9d8bb'),.65)
        if (tag=='collar_head' and face in ('north','south')) or (tag=='collar_body' and face in ('up','down')):return (0,0,0,0)
        if tag=='tongue' and face=='up':c=rgb('c66a73') if x==0 else rgb('a6545b')
        if tag=='jaw' and face=='up':c=rgb('563d3e')
        if tag=='upper_muzzle' and face=='down':c=rgb('413334')
        return shade(c, rng.choice((-5,-3,0,0,3,5)))+(255,)
    def cube(self,fr,to,mat,tag='',inflate=None):
        fr=list(fr);to=list(to); w,h,d=[round(b-a) for a,b in zip(fr,to)]
        assert all(abs((b-a)-s)<0.001 for a,b,s in zip(fr,to,(w,h,d))), (fr,to)
        assert min(w,h,d)>0
        rw=2*(w+d)+2;rh=h+d+2
        if self.x+rw>=SIZE:self.x=1;self.y+=self.row;self.row=0
        if self.y+rh>=SIZE:raise ValueError('atlas full')
        u,v=self.x,self.y;self.x+=rw;self.row=max(self.row,rh);self.seed+=1
        rectangles={'up':(u+d,v,w,d),'down':(u+d+w,v,w,d),
            'west':(u,v+d,d,h),'north':(u+d,v+d,w,h),
            'east':(u+d+w,v+d,d,h),'south':(u+2*d+w,v+d,w,h)}
        for face,(a,b,fw,fh) in rectangles.items():
            for j in range(fh):
                for i in range(fw):
                    (self.collar if mat=='collar' else self.im).putpixel((a+i,b+j),self.color(mat,face,i,j,fw,fh,tag))
        cube={'from':fr,'to':to,'uv':[u,v]}
        if inflate is not None:cube['inflate']=inflate
        return cube
    def bodycube(self,fr,to,pivot,mat,tag='',inflate=None):
        # Body and upper-body use DTN's standard -90 degree rest pose.
        # Convert desired standing-world boxes into pre-rotation coordinates.
        px,py,pz=pivot;x0,y0,z0=fr;x1,y1,z1=to
        return self.cube((x0,py-(z1-pz),pz+(y0-py)),(x1,py-(z0-pz),pz+(y1-py)),mat,tag,inflate)
    def finish(self,name,parts,scale):
        fixed=separate_coplanar(parts)
        print(name, 'separated', fixed, 'coplanar cubes')
        model={'parts':parts,'props':{'scale':scale,'scale_baby':True,'accessory_props':{'use_default_model':True}},'texture_size':[SIZE,SIZE]}
        folder=ASSETS/'doggytalents/dog_models';folder.mkdir(parents=True,exist_ok=True)
        (folder/f'{name}.json').write_text(json.dumps(model,indent=2)+'\n')
        tex=ASSETS/'textures/entity/dog';tex.mkdir(parents=True,exist_ok=True)
        self.im.save(tex/f'{name}.png')
        self.collar.save(tex/f'{name}_collar.png')
        return model,self.im
def collar_ring(a,parent_p,center,width,height,depth,body_space=False):
    # A single open-ended surface shell: no front/back cap, no crossing
    # strips or overlapping collar faces. Dedicated overlay texture only.
    x,y,z=center; hw=width/2;hh=height/2;hd=depth/2
    lo=(x-hw,y-hh,z-hd);hi=(x+hw,y+hh,z+hd)
    c=(a.bodycube(lo,hi,parent_p,'collar','collar_body',inflate=.16)
       if body_space else a.cube(lo,hi,'collar','collar_head',inflate=.16))
    return part('dtn_snowy_collar',parent_p,[c])
def eye_pair(a,breed,center_x,center_y,front):
    # A two-by-one rectangular eye, shallow and flat against the face.
    # Transparent sides avoid protruding eye rims.
    eyes=[]
    # Rocky's eyes are slightly smaller relative to his longer face;
    # retain exactly two texels per eye as requested.
    inset = .18 if breed=='rocky' else .10
    for sign,label in [(-1,'eye_left'),(1,'eye_right')]:
        x=sign*center_x
        eyes.append(a.cube((x-1,center_y-.5,front-inset-.09),
                           (x+1,center_y+.5,front+1-inset-.09),
                           breed+'_eye',label,inflate=-inset))
    return eyes
def rocky():
    a=Atlas('rocky');c=a.cube;b=a.bodycube
    hp=(0,10.8,-7.0)
    # Rebuild the silhouette from the new reference photos.  A stepped,
    # rounded crown flows into slim cheeks rather than a square helmet.
    # No upright center tuft: the salt-and-pepper part is painted flat.
    head_cubes=[
      c((-2.5,9.3,-9.9),(2.5,15.3,-4.9),'rocky_face','head',inflate=-.08),
      # Shallow, almost full-width crown shelf: a gently stepped
      # silhouette, not the tall central tuft of older prototypes.
      c((-2.5,14.75,-9.72),(2.5,15.75,-4.72),'rocky_face','rocky_crown',inflate=-.22),
      c((-2.5,11.05,-10.65),(2.5,15.05,-8.65),'rocky_face','rocky_forehead',inflate=-.13),
      c((-2.0,8.7,-10.35),(2.0,11.7,-7.35),'rocky_face','rocky_cheek',inflate=-.08),
      # Side whisker fur tapers near the jaw. All direct head geometry
      # follows the native eyes/ears/head rotation.
      c((-2.48,9.2,-10.3),(-1.48,12.2,-7.3),'rocky_beard','rocky_cheek',inflate=-.13),
      c((1.48,9.2,-10.3),(2.48,12.2,-7.3),'rocky_beard','rocky_cheek',inflate=-.13),
      *eye_pair(a,'rocky',1.23,12.60,-10.52)]
    ears=[]
    for side,sign in [('right',1),('left',-1)]:
        def xx(lo,hi):return (lo,hi) if sign==1 else (-hi,-lo)
        lo,hi=xx(1.85,3.85);lo2,hi2=xx(2.05,4.05)
        # Dark floppy ears with a broad attached root and tapered lower tip.
        ears.append(part(side+'_ear',(sign*2.15,14.28,-8.1),[
         c((lo,11.06,-9.55),(hi,15.06,-6.55),'rocky_ear',inflate=-.16),
         c((lo2,10.65,-9.25),(hi2,13.65,-6.25),'rocky_ear',inflate=-.30)],rot=(7,0,sign*5)))
    jaw_p=(0,10.25,-9.9)
    # Long tapering muzzle with a gentle forehead-to-nose slope, black
    # nose, gray bridge, and the characteristic light scruffy beard.
    upper=[c((-2.0,9.45,-12.95),(2.0,11.45,-9.95),'rocky_beard','upper_muzzle',inflate=-.12),
      c((-1.5,9.65,-14.25),(1.5,11.65,-11.25),'rocky_beard','upper_muzzle',inflate=-.10),
      c((-1.0,11.0,-12.9),(1.0,12.0,-9.9),'rocky_face','rocky_bridge',inflate=-.06),
      c((-.5,10.85,-14.0),(.5,11.85,-12.0),'rocky_face','rocky_bridge',inflate=-.085),
      c((-1.0,10.05,-14.78),(1.0,11.05,-13.78),'rocky_nose',inflate=-.10),
      c((-2.05,9.0,-13.35),(-1.05,11.0,-10.35),'rocky_beard','rocky_cheek',inflate=-.13),
      c((1.05,9.0,-13.35),(2.05,11.0,-10.35),'rocky_beard','rocky_cheek',inflate=-.13)]
    lower=[c((-1.5,8.6,-14.0),(1.5,9.6,-10.0),'rocky_beard','jaw',inflate=-.06),
      c((-1.5,8.20,-12.85),(1.5,9.20,-9.85),'rocky_beard','rocky_cheek',inflate=-.12)]
    snout=part('snout',jaw_p,children=[part('snout_upper',jaw_p,upper),part('snout_lower',(0,9.5,-10.0),lower,children=[part('dtn_snowy_tongue',(0,9.35,-12.05),[c((-1,9.1,-14.25),(1,10.1,-11.25),'pink_tongue','tongue',inflate=-.32)])])])
    head=part('head',hp,children=[part('real_head',hp,head_cubes,[*ears,snout])])
    a.seed=19  # retain the previous Rocky body texture pattern
    bp=(0,10,2); up=(0,10,-3)
    body=part('body',bp,[b((-3.5,7.3,-1),(3.5,13.3,5),bp,'rocky_coat'),
     b((-3,8.1,4.7),(3,13.1,9.7),bp,'rocky_coat'),
     b((-3.8,8.1,.1),(-2.8,12.1,5.1),bp,'rocky_coat'),
     b((2.8,8.1,.1),(3.8,12.1,5.1),bp,'rocky_coat')],rot=(-90,0,0))
    chest=part('upper_body',up,[b((-3.5,7,-4.75),(3.5,13,1.25),up,'rocky_coat'),
     b((-3,6.35,-4.95),(3,10.35,-2.95),up,'rocky_chest',inflate=.045),
     b((-3,12.5,-4.6),(3,14.5,.4),up,'rocky_coat',inflate=-.025),
     b((-3.65,7.4,-4.5),(-2.65,11.4,-.5),up,'rocky_coat',inflate=.025),
     b((2.65,7.45,-4.5),(3.65,11.45,-.5),up,'rocky_coat',inflate=.035),
     b((-2.5,8.0,-7.2),(2.5,14.0,-3.2),up,'rocky_coat',inflate=-.035),
     b((-2.0,7.45,-7.3),(2.0,9.45,-4.3),up,'rocky_chest',inflate=-.045)],
     children=[collar_ring(a,up,(0,10.85,-6.0),5,6,1,True)],rot=(-90,0,0))
    legs=[]
    for name,x,z in [('right_front_leg',2,-4),('left_front_leg',-2,-4),('right_hind_leg',1.8,7.1),('left_hind_leg',-1.8,7.1)]:
        legs.append(part(name,(x,8,z),[
         c((x-1,1.15,z-1),(x+1,8.15,z+1),'rocky_paw','leg',inflate=-.045),
         c((x-1.5,5.05,z-1.5),(x+1.5,8.05,z+1.5),'rocky_scruff',inflate=-.08),
         c((x-1.5,-.19,z-1.65),(x+1.5,1.81,z+1.35),'rocky_paw','paw',inflate=-.22),
         c((x-1.0,-.075,z-2.0),(x+1.0,.925,z+1.0),'rocky_paw','paw',inflate=-.075)]))
    tailp=(0,12,8.2)
    tail=part('tail',tailp,children=[part('real_tail',tailp,[
     c((-1.5,7,6.7),(1.5,12,9.7),'rocky_coat'),
     c((-1.0,3.8,7.0),(1.0,8.8,10.0),'rocky_scruff'),
     c((-.5,2.1,7.7),(.5,5.1,9.7),'rocky_paw')])],rot=(-36,0,0))
    return a.finish('rocky',[head,chest,body,*legs,tail],1.12)
def leon():
    a=Atlas('leon');c=a.cube;b=a.bodycube
    hp=(0,10.5,-7)
    head_cubes=[c((-3,8.7,-9.2),(3,14.7,-4.2),'leon_face','head'),
      *eye_pair(a,'leon',1.72,12.48,-9.2)]
    ears=[]
    for side,s in [('right',1),('left',-1)]:
        def xx(lo,hi):return (lo,hi) if s==1 else (-hi,-lo)
        lo,hi=xx(2.2,5.2);lo2,hi2=xx(3.6,5.6)
        ears.append(part(side+'_ear',(s*2.6,14.0,-6.8),[
         c((lo,12.6,-8.0),(hi,14.6,-5.0),'leon_ear'),
         c((lo2,11.8,-7.6),(hi2,13.8,-5.6),'leon_ear')],rot=(8,0,s*15)))
    jaw_p=(0,10.0,-9)
    upper=[c((-2,9.8,-12.7),(2,11.8,-8.7),'leon_muzzle','upper_muzzle'),
      c((-1.0,11.2,-11.7),(1.0,12.2,-8.7),'leon_muzzle'),
      c((-1,10.2,-13.4),(1,11.2,-12.4),'leon_nose')]
    lower=[c((-1.5,8.7,-12.4),(1.5,9.7,-8.4),'leon_muzzle','jaw')]
    snout=part('snout',jaw_p,children=[part('snout_upper',jaw_p,upper),part('snout_lower',(0,9.4,-9),lower,children=[part('dtn_snowy_tongue',(0,9.55,-10.8),[c((-1,9.0,-13.0),(1,10.0,-10.0),'pink_tongue','tongue',inflate=-.32)])])])
    # Extend the skull forward while preserving the original head pivot at
    # the neck/shoulder joint; all facial and ear joints travel with the skull.
    dy,dz=1.65,-2.65
    def advance_cube(cube):
        for key in ('from','to'):
            cube[key][1]+=dy
            cube[key][2]+=dz
    def advance_part(p):
        p['pivot'][1]+=dy
        p['pivot'][2]+=dz
        for cube in p.get('cubes',[]):advance_cube(cube)
        for child in p.get('children',[]):advance_part(child)
    for cube in head_cubes:advance_cube(cube)
    for p in [*ears,snout]:advance_part(p)
    # A tapered neck, attached at the head's turning joint. Its back overlaps
    # the chest so head motion won't leave an exposed gap.
    neck=[c((-2.0,10.0,-8.8),(2.0,15.0,-4.8),'leon_coat',inflate=-.10),
          c((-1.5,8.8,-8.8),(1.5,11.8,-4.8),'leon_chest',inflate=-.12)]
    head=part('head',hp,neck,children=[part('real_head',hp,head_cubes,[*ears,snout]), collar_ring(a,hp,(0,11.90,-7.05),4,6,1)])
    bp=(0,10,2);up=(0,10,-3)
    body=part('body',bp,[b((-3.5,7.6,-1),(3.5,13.6,5),bp,'leon_coat'),
       b((-3,8.5,4.2),(3,13.5,9.2),bp,'leon_coat'),
       b((-2.5,7.1,-.5),(2.5,9.1,4.5),bp,'leon_chest')],rot=(-90,0,0))
    chest=part('upper_body',up,[b((-3.5,7.5,-5.4),(3.5,13.5,1.6),up,'leon_coat'),
       b((-3.0,6.8,-5.9),(3.0,10.8,-3.9),up,'leon_chest'),
       b((-3,11.0,-5.2),(3,14.0,-2.2),up,'leon_coat')],rot=(-90,0,0))
    legs=[]
    for name,x,z in [('right_front_leg',2,-4),('left_front_leg',-2,-4),('right_hind_leg',1.8,7),('left_hind_leg',-1.8,7)]:
        cubes=[c((x-1,0,z-1),(x+1,8,z+1),'leon_coat','leg'),
         c((x-1,0,z-1.8),(x+1,1,z+1.2),'leon_paw','paw')]
        if 'hind' in name:cubes.append(c((x-1.5,5,z-1.5),(x+1.5,8,z+1.5),'leon_coat'))
        legs.append(part(name,(x,8,z),cubes))
    tp=(0,12.5,8.5)
    tail=part('tail',tp,children=[part('real_tail',tp,[
      c((-1,6.5,7.5),(1,12.5,9.5),'leon_coat'),
      c((-.5,2.5,7.9),(.5,7.5,9.9),'leon_coat'),
      c((-.5,1.5,8.5),(.5,3.5,9.5),'leon_paw')])],rot=(-65,0,0))
    return a.finish('leon',[head,chest,body,*legs,tail],1.02)
def main():
    rocky();leon()
    skins={'dog_skins':[
      {'skin_name':'Rocky','skin_id':'dtnxsnowyspirit:textures/entity/dog/rocky','use_model':'dtnxsnowyspirit:rocky','author':'AggelosDaldon','tags':'rocky, custom, shaggy'},
      {'skin_name':'Leon','skin_id':'dtnxsnowyspirit:textures/entity/dog/leon','use_model':'dtnxsnowyspirit:leon','author':'AggelosDaldon','tags':'leon, custom, tan'}]}
    p=ASSETS/'textures/entity/dog/skin.json';p.write_text(json.dumps(skins,indent=2)+'\n')
if __name__=='__main__':main()
