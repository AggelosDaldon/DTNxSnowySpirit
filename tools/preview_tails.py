#!/usr/bin/env python3
"""Offline render of v0.3.7's actual tail pose (not a Minecraft screenshot)."""
from preview_dogs import Image,ImageDraw,font,load,render,OUT
from preview_gait import pose

def main():
    im=Image.new('RGB',(1260,480),'#e7edf1')
    dr=ImageDraw.Draw(im)
    dr.text((28,20),'ROCKY & LEON — SLED TAIL POSE',font=font(29,True),fill='#263139')
    dr.text((30,55),'Hitched • natural rearward tilt • geometric preview',font=font(17),fill='#53616a')
    # Age 0 yields the same rearward pitch as the default wolf and neutral wag.
    for i,name in enumerate(('rocky','leon')):
        x=i*620+20
        dr.rounded_rectangle((x,96,x+600,452),radius=12,fill='white')
        dr.text((x+18,108),name.capitalize(),font=font(23,True),fill='#263139')
        m,t=load(name)
        render(im,m,t,(x+16,141,568,294),[1.9,.26,.4],pose=pose(0,0,0),zoom=18*m['props']['scale'])
    dest=OUT/'Rocky_and_Leon_Tail_Preview_v0.3.7.png'
    im.save(dest);print(dest)

if __name__=='__main__':main()
