"""Regenerate brand icons + social preview. Requires Pillow.

Run from anywhere: python3 docs/assets/make_icon.py
Outputs: custom_components/tzm1026_manager/brand/icon.png (256),
icon@2x.png (512), docs/assets/social-preview.png (1280x640).
"""
from PIL import Image, ImageDraw, ImageFont
import math, os
REPO=os.path.abspath(os.path.join(os.path.dirname(__file__),'..','..'))  # repo root
S=1024; NAVY=(10,46,79); TEAL=(45,212,191); WHITE=(255,255,255)
img=Image.new('RGBA',(S,S),NAVY+(255,))
mask=Image.new('L',(S,S),0); ImageDraw.Draw(mask).rounded_rectangle([0,0,S-1,S-1],radius=225,fill=255)
img.putalpha(mask); d=ImageDraw.Draw(img)
# ridges: rx, ry, cy, start(lower-left), end(lower-right), color
ridges=[
 (338,398,512,124, 56,WHITE),
 (276,332,506,112, 44,WHITE),
 (214,266,500,138, 30,TEAL),
 (154,200,494,126, 52,WHITE),
 ( 96,136,488,150, 34,WHITE),
]
for rx,ry,cy,a0,a1,col in ridges:
    w=36; cx=512
    d.arc([cx-rx,cy-ry,cx+rx,cy+ry],start=a0,end=a1,fill=col+(255,),width=w)
    for a in (a0,a1):
        x=cx+rx*math.cos(math.radians(a)); y=cy+ry*math.sin(math.radians(a))
        d.ellipse([x-w/2,y-w/2,x+w/2,y+w/2],fill=col+(255,))
# core loop
d.arc([512-42,482-66,512+42,482+66],start=155,end=25,fill=TEAL+(255,),width=34)
for a in (155,25):
    x=512+42*math.cos(math.radians(a)); y=482+66*math.sin(math.radians(a))
    d.ellipse([x-17,y-17,x+17,y+17],fill=TEAL+(255,))
os.makedirs(f'{REPO}/docs/assets',exist_ok=True)
img.resize((512,512),Image.LANCZOS).save(f'{REPO}/custom_components/tzm1026_manager/brand/icon@2x.png',optimize=True)
img.resize((256,256),Image.LANCZOS).save(f'{REPO}/custom_components/tzm1026_manager/brand/icon.png',optimize=True)
sp=Image.new('RGB',(1280,640),NAVY); sd=ImageDraw.Draw(sp)
for y in range(640):
    t=y/640; c=tuple(int(a+(b-a)*t) for a,b in zip((13,58,96),(6,30,54)))
    sd.line([(0,y),(1280,y)],fill=c)
icon=img.resize((440,440),Image.LANCZOS); sp.paste(icon,(80,100),icon)
def font(sz,bold=True):
    p='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf' if bold else '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
    return ImageFont.truetype(p,sz)
sd.text((580,150),'TZM1026',font=font(110),fill=WHITE)
sd.text((584,285),'Fingerprint Manager',font=font(54),fill=TEAL)
sd.text((584,375),'Home Assistant integration',font=font(36,False),fill=(203,225,245))
sd.text((584,430),'+ ESPHome UART component',font=font(36,False),fill=(203,225,245))
sp.save(f'{REPO}/docs/assets/social-preview.png',optimize=True)
print('ok')
