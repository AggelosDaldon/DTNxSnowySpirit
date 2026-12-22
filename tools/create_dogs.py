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
'rocky_coat':('393736','645d51','989083'),
'rocky_scruff':('363532','807365','b2a08a'),
'rocky_face':('736b5b','a99a7c','d2c3a5'),
'rocky_beard':('858071','c0b49a','e1d3b9'),
'rocky_ear':('292927','49443e','7b6b53'),
'rocky_paw':('807764','c5b99c','e4d7b9'),
'rocky_chest':('6b6458','b4a58c','d6c9b0'),
'leon_coat':('a46d3c','c58b54','dfa76a'),
'leon_chest':('b38554','e5cda9','f0dfc0'),
'leon_face':('b48050','d4a36a','e4b980'),
'leon_muzzle':('b8aa96','e1d4be','f3e8d2'),
'leon_ear':('805533','b87943','d29a60'),
'leon_paw':('a77f59','e0cba9','eddbc1'),
'rocky_nose':('18191a','30302f','484744'),
'leon_nose':('322827','77524c','a37a72'),
'mouth':('261d1e','46302b','705052'),
}
class Atlas:
    def __init__(self,breed):
        self.breed=breed;self.im=Image.new('RGBA',(SIZE,SIZE),(0,0,0,0))
        self.x=1;self.y=1;self.row=0;self.seed=0;self.cubes=[]
    def color(self,mat,face,x,y,w,h,tag):
        rng=random.Random(self.seed*9349 + x*3127 + y*7121 + sum(map(ord,face))*17)
        dark,mid,light=map(rgb,PALETTE[mat])
        # subdued, directional pixel-grain rather than random high-contrast noise
        v=rng.random()
        c=mix(mid,light,.30) if v>.83 else mix(dark,mid,.72) if v<.23 else mid
        if self.breed=='rocky' and mat.startswith('rocky_') and 'nose' not in mat:
            streak=(x+2*y+self.seed)%7
            if streak in (0,1):c=mix(c,light,.32)
        if 'nose' in mat:
            if face=='north' and y==0:c=mix(mid,light,.35)
            if face=='north' and x in (0,w-1) and y==h-1:c=dark
        if tag=='head' and face=='north':
            if self.breed=='rocky':
                c=mix(c,dark,.42) if y==0 or x==0 or x==w-1 else c
                if x in (w//2-1,w//2) and y<3:c=mix(c,light,.55)
            else:
                if x in (w//2-1,w//2) and y>=2:c=mix(c,rgb('eee2ce'),.72)
            # paired expressive, dark eyes and one warm glint, both above the jaw
            if y==2 and x in (1,w-2):c=rgb('46352a') if self.breed=='leon' else rgb('44372f')
            if y==3 and x in (1,w-2):c=rgb('151615')
            if y==2 and x in (2,w-3):c=mix(c,dark,.28)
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
def rocky():
    a=Atlas('rocky');c=a.cube;b=a.bodycube
    hp=(0,10.8,-7.0)
    # All head fur is on the head/ear bones, all muzzle and chin fur on movable jaw bones.
    head_cubes=[c((-3.5,8.6,-9.6),(3.5,14.6,-4.6),'rocky_face','head'),
      c((-3.5,13.4,-9.3),(3.5,15.4,-5.3),'rocky_scruff'),
      c((-3.8,10.7,-9.2),(-2.8,14.7,-5.2),'rocky_ear'),
      c((2.8,10.9,-9.3),(3.8,14.9,-5.3),'rocky_ear'),
      c((-.5,14.9,-8.7),(.5,16.9,-6.7),'rocky_beard'),
      c((-1.7,14.5,-8.9),(-.7,16.5,-6.9),'rocky_scruff'),
      c((.8,14.7,-8.5),(1.8,16.7,-6.5),'rocky_scruff')]
    ears=[]
    for side,sign in [('right',1),('left',-1)]:
        def xx(lo,hi):return (lo,hi) if sign==1 else (-hi,-lo)
        lo,hi=xx(2.4,4.4);lo2,hi2=xx(3.1,5.1)
        ears.append(part(side+'_ear',(sign*2.7,14.4,-7.1),[
         c((lo,10.8,-8.3),(hi,14.8,-5.3),'rocky_ear'),
         c((lo2,10.0,-7.9),(hi2,13.0,-5.9),'rocky_ear')],rot=(4,0,sign*10)))
    jaw_p=(0,10.0,-9)
    upper=[c((-2,9.8,-13.1),(2,11.8,-9.1),'rocky_beard','upper_muzzle'),
      c((-1.5,11.3,-12.1),(1.5,12.3,-9.1),'rocky_face'),
      c((-1,10.2,-13.8),(1,11.2,-12.8),'rocky_nose'),
      c((-2.5,9.4,-12.8),(-1.5,11.4,-9.8),'rocky_beard'),
      c((1.5,9.4,-12.8),(2.5,11.4,-9.8),'rocky_beard')]
    lower=[c((-1.5,8.7,-12.8),(1.5,9.7,-8.8),'rocky_beard','jaw'),
      c((-1.8,8.0,-12.3),(-.8,10.0,-9.3),'rocky_beard'),
      c((.8,8.0,-12.3),(1.8,10.0,-9.3),'rocky_beard'),
      c((-.5,7.8,-12.4),(.5,9.8,-9.4),'rocky_beard')]
    snout=part('snout',jaw_p,children=[part('snout_upper',jaw_p,upper),part('snout_lower',(0,9.4,-9),lower)])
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
      c((-2.5,9.0,-9.5),(2.5,12.0,-8.5),'leon_face'),
      c((-2.5,13.9,-8.7),(2.5,14.9,-4.7),'leon_coat')]
    ears=[]
    for side,s in [('right',1),('left',-1)]:
        def xx(lo,hi):return (lo,hi) if s==1 else (-hi,-lo)
        lo,hi=xx(2.2,5.2);lo2,hi2=xx(3.6,5.6)
        ears.append(part(side+'_ear',(s*2.6,14.0,-6.8),[
         c((lo,12.6,-8.0),(hi,14.6,-5.0),'leon_ear'),
         c((lo2,11.8,-7.6),(hi2,13.8,-5.6),'leon_ear')],rot=(8,0,s*15)))
    jaw_p=(0,10.0,-9)
    upper=[c((-2,9.8,-12.7),(2,11.8,-8.7),'leon_muzzle','upper_muzzle'),
      c((-1.5,11.2,-11.7),(1.5,12.2,-8.7),'leon_face'),
      c((-1,10.2,-13.4),(1,11.2,-12.4),'leon_nose')]
    lower=[c((-1.5,8.7,-12.4),(1.5,9.7,-8.4),'leon_muzzle','jaw')]
    snout=part('snout',jaw_p,children=[part('snout_upper',jaw_p,upper),part('snout_lower',(0,9.4,-9),lower)])
    head=part('head',hp,children=[part('real_head',hp,head_cubes,[*ears,snout])])
    bp=(0,10,2);up=(0,10,-3)
    body=part('body',bp,[b((-3.5,7.6,-1),(3.5,13.6,5),bp,'leon_coat'),
       b((-3,8.5,4.2),(3,13.5,9.2),bp,'leon_coat'),
       b((-2.5,7.1,-.5),(2.5,9.1,4.5),bp,'leon_chest')],rot=(-90,0,0))
    chest=part('upper_body',up,[b((-3.5,7.5,-6),(3.5,13.5,1),up,'leon_coat'),
       b((-3.0,6.8,-6.5),(3.0,10.8,-4.5),up,'leon_chest'),
       b((-3.5,11.5,-6.3),(3.5,14.5,-3.3),up,'leon_coat')],rot=(-90,0,0))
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
