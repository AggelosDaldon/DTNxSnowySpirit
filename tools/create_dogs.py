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
}
class Atlas:
    def __init__(self,breed):
        self.breed=breed;self.im=Image.new('RGBA',(SIZE,SIZE),(0,0,0,0))
        self.x=1;self.y=1;self.row=0;self.seed=0;self.cubes=[]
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
        if tag=='head':
            if self.breed=='rocky':
                # Dark cap and floppy dark ears, pale irregular central blaze and eyebrows.
                if face=='up':
                    c=mix(rgb('403833'),rgb('a99a85'),.58 if x in (w//2-1,w//2) else .12+(v*.15))
                elif face=='north':
                    if y==0:
                        c=rgb('9e9181') if x in (w//2-1,w//2) else rgb('423932')
                    elif y==1:
                        c=mix(c,rgb('e4c7a0'),.55) if x not in (0,w-1) else rgb('655348')
                    elif x in (w//2-1,w//2):
                        c=mix(c,rgb('ded0b8'),.45)
                    elif x in (0,w-1):
                        c=mix(c,rgb('665447'),.42)
                elif face in ('east','west','south'):
                    c=mix(c,rgb('4c4139'),.63 if y<3 else .29)
            elif face=='north':
                # Leon's white nose stripe narrows up the forehead.
                if x==w//2-1 and y>=2:c=mix(c,rgb('fff1d9'),.88)
                if x==w//2 and y>=3:c=mix(c,rgb('fff1d9'),.86)
                if y==1 and x in (1,w-2):c=mix(c,rgb('f6c88d'),.35)
        if tag in ('eye_left','eye_right'):
            if face=='north':
                # Dark brown iris with a small off-white reflection at
                # the upper outer corner and a muted warm iris around it.
                pixels=[
                    ['3b291e','755840','30221d'],
                    ['67452e','1c1513','321e17'],
                    ['241a17','553724','211817']]
                outer=2 if tag=='eye_left' else 0
                if y==0 and x==outer:return rgb('f4ecdf')+(255,)
                if y==1 and x==outer:return rgb('8b6a4e')+(255,)
                return rgb(pixels[y][x])+(255,)
            return shade(dark,3)+(255,)
        if tag=='upper_muzzle' and face=='north':
            if self.breed=='leon':c=mix(c,rgb('f2e7d6'),.36)
        if tag=='paw' and face=='north' and y==h-1:
            if x%2==0:c=mix(c,dark,.38)
        if 'leon' in mat and tag=='leg' and y>=h-2 and face in ('north','west','east','south'):
            c=mix(c,rgb('e9d8bb'),.65)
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
                    self.im.putpixel((a+i,b+j),self.color(mat,face,i,j,fw,fh,tag))
        cube={'from':fr,'to':to,'uv':[u,v]}
        if inflate is not None:cube['inflate']=inflate
        return cube
    def bodycube(self,fr,to,pivot,mat,tag='',inflate=None):
        # Body and upper-body use DTN's standard -90 degree rest pose.
        # Convert desired standing-world boxes into pre-rotation coordinates.
        px,py,pz=pivot;x0,y0,z0=fr;x1,y1,z1=to
        return self.cube((x0,py-(z1-pz),pz+(y0-py)),(x1,py-(z0-pz),pz+(y1-py)),mat,tag,inflate)
    def finish(self,name,parts,scale):
        model={'parts':parts,'props':{'scale':scale,'scale_baby':True,'accessory_props':{'use_default_model':True}},'texture_size':[SIZE,SIZE]}
        folder=ASSETS/'doggytalents/dog_models';folder.mkdir(parents=True,exist_ok=True)
        (folder/f'{name}.json').write_text(json.dumps(model,indent=2)+'\n')
        tex=ASSETS/'textures/entity/dog';tex.mkdir(parents=True,exist_ok=True)
        self.im.save(tex/f'{name}.png')
        return model,self.im
def eye_pair(a,breed,center_x,center_y,front):
    # Each eye has a shallow inset face; its 3x3 painted iris is smaller
    # than two full model units. All eye geometry follows real_head.
    eyes=[]
    for sign,label in [(-1,'eye_left'),(1,'eye_right')]:
        x=sign*center_x
        eyes.append(a.cube((x-1.5,center_y-1.5,front-1.22),
                           (x+1.5,center_y+1.5,front+.78),
                           breed+'_eye',label,inflate=-.80))
    return eyes
def rocky():
    a=Atlas('rocky');c=a.cube;b=a.bodycube
    hp=(0,10.8,-7.0)
    # All head fur is on the head/ear bones, all muzzle and chin fur on movable jaw bones.
    head_cubes=[c((-2.5,8.7,-10.65),(2.5,15.7,-4.65),'rocky_face','head'),
      c((-2.55,9.3,-10.25),(-1.55,13.3,-7.25),'rocky_scruff',inflate=-.17),
      c((1.55,9.3,-10.25),(2.55,13.3,-7.25),'rocky_scruff',inflate=-.17),
      *eye_pair(a,'rocky',1.45,12.85,-10.65)]
    ears=[]
    for side,sign in [('right',1),('left',-1)]:
        def xx(lo,hi):return (lo,hi) if sign==1 else (-hi,-lo)
        lo,hi=xx(1.95,3.95);lo2,hi2=xx(2.5,3.5)
        ears.append(part(side+'_ear',(sign*2.15,15.0,-8.1),[
         c((lo,10.6,-9.6),(hi,15.6,-6.6),'rocky_ear',inflate=-.18),
         c((lo2,9.8,-9.35),(hi2,12.8,-7.35),'rocky_ear',inflate=-.08)],rot=(3,0,sign*4)))
    jaw_p=(0,10.15,-10.2)
    upper=[c((-1.5,9.3,-14.5),(1.5,11.3,-10.5),'rocky_beard','upper_muzzle'),
      c((-1.0,10.95,-13.6),(1.0,11.95,-10.6),'rocky_face'),
      c((-1,9.7,-15.15),(1,10.7,-14.15),'rocky_nose',inflate=-.10),
      c((-1.95,8.9,-13.9),(-.95,10.9,-10.9),'rocky_beard',inflate=-.15),
      c((.95,8.9,-13.9),(1.95,10.9,-10.9),'rocky_beard',inflate=-.15)]
    lower=[c((-1.5,8.30,-14.15),(1.5,9.30,-10.15),'rocky_beard','jaw'),
      c((-1.45,7.65,-13.65),(-.45,8.65,-10.65),'rocky_beard',inflate=-.12),
      c((.45,7.65,-13.65),(1.45,8.65,-10.65),'rocky_beard',inflate=-.12),
      c((-.5,7.45,-13.75),(.5,8.45,-10.75),'rocky_beard',inflate=-.09)]
    snout=part('snout',jaw_p,children=[part('snout_upper',jaw_p,upper),part('snout_lower',(0,9.15,-10.35),lower)])
    head=part('head',hp,children=[part('real_head',hp,head_cubes,[*ears,snout])])
    bp=(0,10,2); up=(0,10,-3)
    body=part('body',bp,[b((-3.5,7.3,-1),(3.5,13.3,5),bp,'rocky_coat'),
     b((-3,8.1,4.7),(3,13.1,9.7),bp,'rocky_coat'),
     b((-3.8,8.1,.1),(-2.8,12.1,5.1),bp,'rocky_scruff'),
     b((2.8,8.1,.1),(3.8,12.1,5.1),bp,'rocky_scruff')],rot=(-90,0,0))
    chest=part('upper_body',up,[b((-3.5,7,-6),(3.5,13,1),up,'rocky_coat'),
     b((-3.6,6.2,-6.4),(3.4,10.2,-3.4),up,'rocky_chest'),
     b((-3,12.5,-5),(3,14.5,0),up,'rocky_scruff'),
     b((-3.8,7.4,-5.2),(-2.8,11.4,-1.2),up,'rocky_scruff'),
     b((2.8,7.5,-5.2),(3.8,11.5,-1.2),up,'rocky_scruff')],rot=(-90,0,0))
    legs=[]
    for name,x,z in [('right_front_leg',2,-4),('left_front_leg',-2,-4),('right_hind_leg',1.8,7.1),('left_hind_leg',-1.8,7.1)]:
        legs.append(part(name,(x,8,z),[
         c((x-1,0,z-1),(x+1,8,z+1),'rocky_paw','leg'),
         c((x-1.5,5,z-1.5),(x+1.5,8,z+1.5),'rocky_scruff'),
         c((x-1.5,0,z-1.8),(x+1.5,2,z+1.2),'rocky_paw','paw')]))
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
      *eye_pair(a,'leon',1.72,12.23,-9.2)]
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
    snout=part('snout',jaw_p,children=[part('snout_upper',jaw_p,upper),part('snout_lower',(0,9.4,-9),lower)])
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
    head=part('head',hp,neck,children=[part('real_head',hp,head_cubes,[*ears,snout])])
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
