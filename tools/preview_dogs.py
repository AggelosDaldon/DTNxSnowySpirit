#!/usr/bin/env python3
"""Offline orthographic preview of the actual DTN JSON cuboids and UV atlas.
This is a geometry/texture preview, not a capture of Minecraft's animation renderer.
"""
from pathlib import Path
import math,json,sys,zipfile
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageChops
ROOT=Path(__file__).resolve().parents[1]
ASSETS=ROOT/'src/main/resources/assets/dtnxsnowyspirit'
OUT=ROOT/'build/preview'
OUT.mkdir(parents=True,exist_ok=True)
def R(rot):
    x,y,z=np.radians(rot);cx,sx=np.cos(x),np.sin(x);cy,sy=np.cos(y),np.sin(y);cz,sz=np.cos(z),np.sin(z)
    return np.array([[cz,-sz,0],[sz,cz,0],[0,0,1]])@np.array([[cy,0,sy],[0,1,0],[-sy,0,cy]])@np.array([[1,0,0],[0,cx,-sx],[0,sx,cx]])
def cuboid_faces(c):
    (x0,y0,z0),(x1,y1,z1)=c['from'],c['to']; u,v=c['uv']; w,h,d=map(round,(x1-x0,y1-y0,z1-z0));i=c.get('inflate',0)
    x0-=i;x1+=i;y0-=i;y1+=i;z0-=i;z1+=i
    return [
     ((0,0,-1), np.array([(x1,y1,z0),(x0,y1,z0),(x1,y0,z0)]),(u+d,v+d,w,h)),
     ((0,0,1), np.array([(x0,y1,z1),(x1,y1,z1),(x0,y0,z1)]),(u+2*d+w,v+d,w,h)),
     ((1,0,0), np.array([(x1,y1,z1),(x1,y1,z0),(x1,y0,z1)]),(u,v+d,d,h)),
     ((-1,0,0), np.array([(x0,y1,z0),(x0,y1,z1),(x0,y0,z0)]),(u+d+w,v+d,d,h)),
     ((0,1,0), np.array([(x1,y1,z1),(x0,y1,z1),(x1,y1,z0)]),(u+d,v,w,d)),
     ((0,-1,0),np.array([(x1,y0,z0),(x0,y0,z0),(x1,y0,z1)]),(u+d+w,v,w,d)),
    ]
def geometry(model,pose=None):
    if pose is None:pose={}
    fs=[]
    def visit(p,M,t):
        if p['id']=='dtn_snowy_tongue' and p['id'] not in pose:return
        pivot=np.array(p['pivot'],float)
        extra=pose.get(p['id'],([0,0,0],[0,0,0]))
        r=R(extra[0]) if len(extra)>2 and extra[2] else R(p.get('rotation',[0,0,0]))@R(extra[0]); shift=np.array(extra[1])
        newM=M@r; newt=t+M@(pivot+shift-r@pivot)
        for c in p.get('cubes',[]):
            for n,pts,uv in cuboid_faces(c):fs.append((newM@np.array(n),pts@newM.T+newt,uv))
        for child in p.get('children',[]):visit(child,newM,newt)
    for p in model['parts']:visit(p,np.eye(3),np.zeros(3))
    return fs
def render(img, model, tex, rect, camera, pose=None, zoom=None, shadow=True, fixed_camera=False):
    L,T,W,H=rect; fs=geometry(model,pose)
    cam=np.array(camera,float);cam/=np.linalg.norm(cam)
    right=np.cross(cam,[0,1,0]);right/=np.linalg.norm(right)
    up=np.cross(right,cam);up/=np.linalg.norm(up)
    proj=np.stack((right,-up));bounds=[]
    for n,pts,uv in (geometry(model) if fixed_camera else fs):bounds.extend([pts[0],pts[1],pts[2],pts[1]+pts[2]-pts[0]])
    b=np.array(bounds)@proj.T
    mn=b.min(axis=0);mx=b.max(axis=0)
    scale=min((W-24)/(mx[0]-mn[0]),(H-24)/(mx[1]-mn[1]))
    if zoom:scale=min(scale,zoom)
    offset=np.array([L+W/2,T+H/2])-scale*(mn+mx)/2
    pixels=[]
    light=np.array([-.55,.8,-.4]);light/=np.linalg.norm(light)
    for normal,pts,uv in fs:
        if np.dot(normal,cam)<0.0001:continue
        origin=pts[0]; du=pts[1]-origin;dv=pts[2]-origin
        u,v,w,h=uv
        brightness=.78+.23*max(0,np.dot(normal,light))
        for y in range(h):
            for x in range(w):
                col=tex.getpixel((u+x,v+y))
                if col[3]<128:continue
                q0=origin+du*x/w+dv*y/h
                q1=q0+du/w;q2=q1+dv/h;q3=q0+dv/h
                polygon=np.array([q0,q1,q2,q3])
                p=polygon@proj.T*scale+offset
                # Slightly enlarge polygons at sub-pixel scale to keep edges seamless.
                center=p.mean(axis=0);p=center+(p-center)*1.025
                rgba=tuple(min(255,round(a*brightness)) for a in col[:3])
                pixels.append((float(polygon.mean(axis=0)@cam),[tuple(x) for x in p],rgba))
    dr=ImageDraw.Draw(img)
    feet=int(offset[1]+mx[1]*scale)
    if shadow:dr.ellipse((L+W*.19,feet-10,L+W*.81,feet+12), fill='#dedbd4')
    for _,p,c in sorted(pixels,key=lambda v:v[0]):dr.polygon(p,fill=c)
    return scale
def load(name):
    model=json.loads((ASSETS/f'doggytalents/dog_models/{name}.json').read_text())
    tex=Image.open(ASSETS/f'textures/entity/dog/{name}.png').convert('RGBA')
    mask=Image.open(ASSETS/f'textures/entity/dog/{name}_collar.png').convert('RGBA')
    dyed=ImageChops.multiply(mask.convert('RGB'),Image.new('RGB',mask.size,(151,42,38))).convert('RGBA')
    dyed.putalpha(mask.getchannel('A'))
    tex=Image.alpha_composite(tex,dyed)
    return model,tex
def font(size,bold=False):
    for p in ['/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf' if bold else '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf']:
        if Path(p).exists():return ImageFont.truetype(p,size)
    return ImageFont.load_default()
def main():
    rest_pose={}
    if len(sys.argv)>1:
        with zipfile.ZipFile(sys.argv[1]) as dt:
            anim=json.loads(dt.read('assets/doggytalents/doggytalents/dog_animations/rest_idle.json'))
        for channel in anim['channels']:
            p=rest_pose.setdefault(channel['part'],[[0,0,0],[0,0,0]])
            p[0 if channel['type']=='rotation' else 1]=channel['keyframes'][0].get('value',[0,0,0])
    im=Image.new('RGB',(1600,920),'#f4f1ea');dr=ImageDraw.Draw(im)
    dr.text((48,34),'ROCKY & LEON',font=font(36,True),fill='#2b2c2c')
    dr.text((49,85),'DTN custom models • shorter Rocky muzzle and pointed ears • v0.3.5',font=font(20),fill='#66645e')
    for y,name,description in [(150,'rocky','Shaggy charcoal & cream'),(535,'leon','Golden tan & cream')]:
        model,tex=load(name)
        dr.rounded_rectangle((36,y-14,1564,y+338),radius=18,fill='#ffffff',outline='#e3ded5',width=2)
        dr.text((59,y+4),name.capitalize(),font=font(29,True),fill='#2c2b28')
        dr.text((60,y+44),description,font=font(17),fill='#77716a')
        render(im,model,tex,(255,y+32,310,262),[.95,.49,-1.3],zoom=15.4*model['props']['scale'])
        render(im,model,tex,(572,y+32,310,262),[1.9,.26,-.12],zoom=14.3*model['props']['scale'])
        # Straight-on close-up of the actual head, centered for the eyes.
        face_model=dict(model,parts=[model['parts'][0]])
        render(im,face_model,tex,(885,y+32,310,262),[0,.01,-1],shadow=False)
        dr.text((360,y+307),'3/4 VIEW',font=font(15,True),fill='#77716a')
        dr.text((707,y+307),'SIDE',font=font(15,True),fill='#77716a')
        dr.text((976,y+307),'FACE CLOSE-UP',font=font(15,True),fill='#77716a')
        if rest_pose:
            render(im,model,tex,(1200,y+32,330,262),[1.2,.65,-1.7],pose=rest_pose,zoom=14.2*model['props']['scale'])
            dr.text((1273,y+307),'REST POSE TEST',font=font(15,True),fill='#77716a')
    im.save(OUT/'Rocky_and_Leon_Model_Preview_v0.3.5.png')
    print(OUT/'Rocky_and_Leon_Model_Preview_v0.3.5.png')

if __name__=="__main__": main()
