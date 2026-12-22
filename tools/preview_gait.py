#!/usr/bin/env python3
"""Offline rig preview of the 0.3.7 bounded walk/trot (not a game capture)."""
from preview_dogs import *
import math

def smooth(x):
    x=max(0,min(1,x));return x*x*(3-2*x)

def pose(phase,speed,age):
    # Mirror the Java gait math in the original Y-up modeling coordinates.
    offset=math.pi*(.5+.5*smooth((speed-.035)/.085));amp=.42*smooth(speed/.145)
    result={}
    for name,p,hind in [('left_front_leg',phase,False),('right_front_leg',phase+math.pi,False),('left_hind_leg',phase+offset,True),('right_hind_leg',phase+offset+math.pi,True)]:
        angle=math.cos(p)*amp*(.88 if hind else 1)
        lift=.28*smooth(speed/.145)*max(0,math.sin(p))-min(.35,5*(1-math.cos(angle)))*max(0,-math.sin(p))
        result[name]=([-math.degrees(angle),0,0],[0,lift,0])
    pitch=1.10+.055*math.sin(age*.23)+.065*smooth(speed/.145)
    result['tail']=([-math.degrees(pitch),-math.degrees(math.sin(age*.39)*(.24+.20*smooth(speed/.145))),0],[0,0,0],True)
    mouth=min(.32,speed*2.7)
    result['snout_lower']=([-math.degrees(mouth),0,0],[0,0,0])
    if mouth>.13:result['dtn_snowy_tongue']=([0,0,0],[0,0,0])
    return result

def main():
    models=[load('rocky'),load('leon')];frames=[];speed=0;phase=0
    for tick in range(90):
        # 0.5s idle, 0.7s walk, 1.8s fast sled, 1.5s coast/stop.
        target=0 if tick<10 or tick>=60 else .055 if tick<24 else .36
        speed+=(target-speed)*(.28 if target>speed else .34)
        if speed<.0015:speed=0
        phase+=min(.50,speed*3.0)
        img=Image.new('RGB',(800,340),'#f4f1ea');dr=ImageDraw.Draw(img)
        dr.text((22,12),'ROCKY & LEON — SLED GAIT',font=font(23,True),fill='#252825')
        dr.text((23,42),'Offline model preview • real-time cadence test',font=font(13),fill='#6b6b63')
        for i,(m,t) in enumerate(models):
            x=i*386+16;dr.rounded_rectangle((x,68,x+382,306),radius=12,fill='white',outline='#e3ded5')
            dr.text((x+14,78),['Rocky','Leon'][i],font=font(19,True),fill='#252825')
            render(img,m,t,(x+12,100,358,196),[1.2,.65,-1.7],pose=pose(phase,speed,tick),zoom=12.8*m['props']['scale'],fixed_camera=True)
        dr.text((22,313),f"{'REST' if speed==0 else 'WALK' if speed<.10 else 'TROT'}  |  {min(.50,speed*3.0)*20/math.tau:.2f} stride cycles/s",font=font(14,True),fill='#5b635b')
        frames.append(img)
    out=OUT/'Rocky_and_Leon_Sled_Gait_v0.3.7.gif';frames[0].save(out,save_all=True,append_images=frames[1:],loop=0,duration=50,optimize=True);print(out)
if __name__=='__main__':main()
