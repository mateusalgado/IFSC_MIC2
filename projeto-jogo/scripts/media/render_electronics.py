"""Create screen-only and conceptual electronics videos from the C export.

Requires the outputs of render_video.py in build/media. Uses Pillow, NumPy and
FFmpeg on Linux/WSL. Geometry is illustrative, not a wiring diagram or board scan.
"""
import argparse
import csv
import hashlib
import json
import math
from pathlib import Path
import subprocess

import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT=Path(__file__).resolve().parents[2]
BUILD=ROOT/'build/media'; OUT=ROOT/'docs/assets/media'
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('--preview',type=float)
args=parser.parse_args()
W,H,FPS=1920,1080,30
frames=np.memmap(BUILD/'game.rgb',dtype=np.uint8,mode='r',shape=(900,128,160,3))
trace=list(csv.DictReader((BUILD/'trace.csv').open()))
tones=[int(row['hz']) for row in csv.DictReader((BUILD/'tones.csv').open())]
def font(size,bold=False):
    return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans'+('-Bold' if bold else '')+'.ttf',size)
FONTS={n:font(n) for n in [16,18,20,22,24,26,30]}; FONTS[48]=font(48,True)
def shade(color,factor):
    return tuple(max(0,min(255,round(int(color[i:i+2],16)*factor))) for i in [1,3,5])
def rectangle(cx,cy,w,h,z):return [(cx-w/2,cy-h/2,z),(cx+w/2,cy-h/2,z),(cx+w/2,cy+h/2,z),(cx-w/2,cy+h/2,z)]
def texture(kind,size):
    img=Image.new('RGBA',size);d=ImageDraw.Draw(img);w,h=size
    if kind=='lcd':
        d.rounded_rectangle((0,0,w-1,h-1),radius=16,fill='#a4212e',outline='#d96368',width=3)
        for x in [22,w-22]:
            for y in [22,h-22]:
                d.ellipse((x-10,y-10,x+10,y+10),fill='#d6c6a2');d.ellipse((x-6,y-6,x+6,y+6),fill='#595458')
        d.text((31,h-43),'1.8 TFT SPI 128 x 160',font=font(20),fill='#f9e8e8')
        for i,label in enumerate(['LED','SCK','SDA','A0','RESET','CS','GND','VCC']):
            y=60+i*45; d.rectangle((w-23,y,w-9,y+17),fill='#c9a96a')
            d.text((w-74,y),label,font=font(10),fill='white')
    elif kind=='mcu':
        d.rounded_rectangle((0,0,w-1,h-1),radius=7,fill='#1e272b',outline='#5d7278',width=3)
        for x in range(28,w-20,23):
            for y in [18,h-18]:
                d.ellipse((x-6,y-6,x+6,y+6),fill='#c4a563');d.ellipse((x-2,y-2,x+2,y+2),fill='#141c20')
                d.line((x,y+10 if y<50 else y-10,w*.53,h*.5),fill='#33474b',width=1)
        d.text((26,35),'STM32F411',font=font(18,True),fill='#edf2ef')
        d.text((27,h-49),'3V3  GND  GPIO  SWD',font=font(13),fill='#a7c0bf')
        for x in [130,165,340,360]:
            d.rectangle((x,60,x+13,75),fill='#b5ac93',outline='#d9dfd6',width=2)
    elif kind=='joy':
        d.rounded_rectangle((0,0,w-1,h-1),radius=10,fill='#202d31',outline='#56666b',width=2)
        for x in [18,w-18]:
            for y in [18,h-18]:
                d.ellipse((x-9,y-9,x+9,y+9),fill='#c7d1c9');d.ellipse((x-5,y-5,x+5,y+5),fill='#28373e')
        d.text((16,h-35),'VRY  VRX  SW',font=font(16),fill='white')
    elif kind=='breadboard':
        d.rounded_rectangle((0,0,w-1,h-1),radius=14,fill='#edece4',outline='#c3c6c2',width=2)
        d.line((20,24,w-20,24),fill='#bf6863',width=2);d.line((20,h-24,w-20,h-24),fill='#6389a3',width=2)
        for y in range(42,h-38,18):
            for x in range(28,w-22,18):
                if abs(y-h/2)<10:continue
                d.rounded_rectangle((x-2,y-2,x+2,y+2),radius=1,fill='#9ca4a1')
        d.rectangle((20,h/2-5,w-20,h/2+5),fill='#d4d7d0')
    return img

class Scene:
    def __init__(self):self.faces=[];self.lines=[];self.layer=0
    def box(self,cx,cy,w,h,z0,z1,color):
        bottom=rectangle(cx,cy,w,h,z0);top=rectangle(cx,cy,w,h,z1)
        for a,b,k in [(0,1,.63),(1,2,.8),(2,3,.7),(3,0,.9)]:
            self.faces.append(([bottom[a],bottom[b],top[b],top[a]],shade(color,k),None,self.layer))
        self.faces.append((top,shade(color,1),None,self.layer))
    def plane(self,cx,cy,w,h,z,image):self.faces.append((rectangle(cx,cy,w,h,z),None,image,self.layer))
    def cylinder(self,cx,cy,r,z0,z1,color,segments=40):
        bottom=[(cx+r*math.cos(a*2*math.pi/segments),cy+r*math.sin(a*2*math.pi/segments),z0) for a in range(segments)]
        top=[(x,y,z1) for x,y,_ in bottom]
        for a in range(segments):
            b=(a+1)%segments
            self.faces.append(([bottom[a],bottom[b],top[b],top[a]],shade(color,.62+.25*(1+math.cos(a*2*math.pi/segments))/2),None,self.layer))
        self.faces.append((top,shade(color,1.13),None,self.layer))
    def wire(self,points,color,width=4):self.lines.append((points,color,width))
    def curve(self,start,end,color,width=4,lift=65):
        a=np.array(start);b=np.array(end);points=[]
        for f in np.linspace(0,1,24):
            p=a+(b-a)*f;p[2]+=math.sin(math.pi*f)*lift;points.append(tuple(p))
        self.wire(points,color,width)

static=Scene()
# TFT breakout, actual screen orientation and colours drawn by the C renderer.
static.box(-440,-10,610,510,6,15,'#9c2433')
static.plane(-440,-10,610,510,15.1,texture('lcd',(610,510)))
static.layer=1
static.box(-465,-16,516,416,15,31,'#111b22')
# STM32 development board inspired by the component photograph, not a CAD replica.
static.layer=0
static.box(260,-225,480,185,8,16,'#252f33')
static.plane(260,-225,480,185,16.1,texture('mcu',(480,185)))
static.layer=1
for y in [-303,-147]:
    static.box(260,y,432,12,16,26,'#222d32')
    for x in range(58,473,23):static.box(x,y,5,5,26,37,'#b7a271')
static.box(270,-225,88,88,16,27,'#171d22')
for j in range(12):
    p=-37+j*6.5
    for y in [-274,-176]:static.box(270+p,y,3,13,16,20,'#b8c4be')
    for x in [221,319]:static.box(x,-225+p,13,3,16,20,'#b8c4be')
static.box(476,-225,52,57,16,42,'#a6b4b8')
static.box(503,-225,2,41,23,35,'#27333d')
for x in [160,365]:
    static.box(x,-217,28,28,16,22,'#a4b5b4');static.cylinder(x,-217,10,22,29,'#29363a',20)
static.box(120,-244,31,15,16,24,'#b7b5a3')
# Joystick breakout and gimbal.
static.layer=0
static.box(60,205,210,205,7,16,'#1d292f')
static.plane(60,205,210,205,16.1,texture('joy',(210,205)))
static.layer=1
static.box(60,195,118,110,17,46,'#b0b6ac')
static.cylinder(60,195,27,46,76,'#464e4f')
# Buzzer circuit on a small conceptual breadboard.
static.layer=0
static.box(530,205,440,255,4,19,'#c6c9c5')
static.plane(530,205,440,255,19.1,texture('breadboard',(440,255)))
static.layer=1
static.cylinder(625,194,73,20,57,'#202a2e',56)
static.cylinder(625,194,60,57,61,'#222e33',56)
static.cylinder(625,194,10,61,61.5,'#030a0d',24)
# BC547 and four resistors: deliberately labelled illustration, not a breadboard guide.
for x in [382,394,406]:static.wire([(x,202,20),(x,189,36)],'#8b9695',3)
static.box(394,180,36,22,28,57,'#293237')
for cx,cy,color in [(355,130,'#8b9fba'),(451,130,'#d6c5a2'),(440,260,'#8b9fba'),(515,195,'#d6c5a2')]:
    static.wire([(cx-32,cy,20),(cx-17,cy,32),(cx+17,cy,32),(cx+32,cy,20)],'#9ba4a0',3)
    static.box(cx,cy,32,12,28,38,color)
    for off,band in [(-9,'#71482f'),(-4,'#1d2a30'),(3,'#b45739'),(10,'#b19a50')]:
        static.box(cx+off,cy,3,12,38,38.4,band)
# Illustrative signal bundles, grounded and powered through common distribution.
wire_colors=['#ce655d','#485f6d','#d3b45e','#64aab4','#9b85b6','#ddd7b9','#6e9983','#ce9770']
for i,color in enumerate(wire_colors):
    static.curve((-141,-163+i*45,17),(58+i*23,-147,36),color,4,55+i*6)
for i,color in enumerate(['#65a5af','#d09b5f','#a98ab7','#cb6660','#425460']):
    static.curve((25+i*18,108,19),(312+i*23,-147,36),color,4,62+i*8)
for i,color in enumerate(['#65aa8c','#cf6e61','#435663']):
    static.curve((381+i*23,-147,36),(340+i*20,93,20),color,4,60+i*8)
static.curve((440,130,37),(625,126,20),'#b76a60',3,18)
static.curve((394,191,42),(625,262,20),'#697f8a',3,20)
# USB power cable exits away from the virtual work area.
static.curve((503,-225,29),(825,-340,5),'#34454e',13,18)

yy,xx=np.mgrid[0:H,0:W];light=np.exp(-(((xx-950)/1100)**2+((yy-560)/720)**2))
bg=np.empty((H,W,3),dtype=np.uint8)
for k,(base,amp) in enumerate([(215,22),(222,19),(222,17)]):bg[:,:,k]=base+amp*light
BASE=Image.fromarray(bg).convert('RGBA')
d=ImageDraw.Draw(BASE)
for x in range(40,W,50):d.line((x,170,x,950),fill='#d6dfdd',width=1)
for y in range(200,951,50):d.line((40,y,1880,y),fill='#d6dfdd',width=1)

def camera(t):
    ax=math.radians(33+4*math.sin(t*.17));az=math.radians(-7+5*math.sin(t*.13));ay=math.radians(7*math.sin(t*.12))
    rx=np.array([[1,0,0],[0,math.cos(ax),-math.sin(ax)],[0,math.sin(ax),math.cos(ax)]])
    rz=np.array([[math.cos(az),-math.sin(az),0],[math.sin(az),math.cos(az),0],[0,0,1]])
    ry=np.array([[math.cos(ay),0,math.sin(ay)],[0,1,0],[-math.sin(ay),0,math.cos(ay)]])
    return rz@rx@ry
def projected(points,rotation):
    p=np.asarray(points)@rotation.T
    f=1900/(1900-p[:,2]);return [(960+x*k,550+y*k) for (x,y,_),k in zip(p,f)]
def warp(image,points):
    # Crop transformation to the object's bounding box for efficient compositing.
    x0=max(0,int(min(x for x,y in points))-2);y0=max(0,int(min(y for x,y in points))-2)
    x1=min(W,int(max(x for x,y in points))+3);y1=min(H,int(max(y for x,y in points))+3)
    if x1<=x0 or y1<=y0:return None,None
    matrix=[];values=[]
    for (x,y),(u,v) in zip(points,[(0,0),(image.width,0),(image.width,image.height),(0,image.height)]):
        x-=x0;y-=y0
        matrix.extend([[x,y,1,0,0,0,-u*x,-u*y],[0,0,0,x,y,1,-v*x,-v*y]])
        values.extend([u,v])
    coeff=np.linalg.solve(np.array(matrix),np.array(values))
    return image.transform((x1-x0,y1-y0),Image.Transform.PERSPECTIVE,coeff,Image.Resampling.BICUBIC),(x0,y0)
def render(index):
    t=index/FPS;rotation=camera(t);row=trace[index];scene=Scene()
    scene.faces=list(static.faces);scene.lines=list(static.lines)
    scene.layer=1
    display=Image.fromarray(np.asarray(frames[index])).resize((480,384),Image.Resampling.NEAREST).convert('RGBA')
    scene.plane(-465,-16,480,384,32,display)
    jx=int(row['input_x'])/1000*13;jy=int(row['input_y'])/1000*13
    # Joystick cap follows the scripted input that drove the real C game.
    scene.cylinder(60+jx,195+jy,68,70,88,'#252e32',48)
    scene.cylinder(60+jx,195+jy,62,88,99,'#303b40',48)
    scene.cylinder(60+jx,195+jy,48,99,102,'#374247',48)
    canvas=BASE.copy();shadow=Image.new('RGBA',(W,H));sd=ImageDraw.Draw(shadow)
    for shape in [rectangle(-440,-10,610,510,0),rectangle(260,-225,480,185,0),rectangle(60,205,220,210,0),rectangle(530,205,440,255,0)]:
        sd.polygon([(x+10,y+20) for x,y in projected(shape,rotation)],fill=(31,45,49,75))
    canvas=Image.alpha_composite(canvas,shadow.filter(ImageFilter.GaussianBlur(15)))
    primitives=[]
    for face,color,img,layer in scene.faces:
        depth=np.mean((np.array(face)@rotation.T)[:,2]);primitives.append((layer,depth,'face',(face,color,img)))
    # Split wires into short segments so they occlude components by depth.
    for points,color,width in scene.lines:
        for a,b in zip(points,points[1:]):
            depth=np.mean((np.array([a,b])@rotation.T)[:,2]);primitives.append((2,depth,'line',([a,b],color,width)))
    for _,__,kind,data in sorted(primitives,key=lambda x:(x[0],x[1])):
        draw=ImageDraw.Draw(canvas)
        if kind=='line':
            points,color,width=data;p=projected(points,rotation)
            draw.line(p,fill=color,width=width)
        else:
            points,color,img=data;p=projected(points,rotation)
            if img is None:draw.polygon(p,fill=color)
            else:
                patch,pos=warp(img,p)
                if patch:canvas.alpha_composite(patch,pos)
    draw=ImageDraw.Draw(canvas)
    draw.text((65,40),'Labirinto de Precisão',font=FONTS[48],fill='#213b46')
    draw.text((68,105),'STM32F411  /  TFT SPI  /  JOYSTICK  /  BUZZER PWM',font=FONTS[22],fill='#4f6b75')
    # Short callouts identify functional blocks without implying exact physical routing.
    for anchor,label,point in [((-450,-270,0),'TFT ST7735 • jogo em execução',(85,220)),
                               ((260,-345,0),'STM32F411 • FreeRTOS',(1110,190)),
                               ((60,325,0),'Joystick • ADC + DMA',(665,900)),
                               ((590,340,0),'PT-3110P + BC547',(1360,890))]:
        tip=projected([anchor],rotation)[0];x,y=point
        draw.line([tip,(x+20,y-8)],fill='#7b989e',width=2)
        draw.rounded_rectangle((x-12,y-8,x+draw.textlength(label,font=FONTS[22])+12,y+29),radius=8,fill='#f1f5f2')
        draw.text((x,y),label,font=FONTS[22],fill='#294853')
    hz=tones[min(2999,int(t*100))]
    if hz:
        center=projected([(625,194,80)],rotation)[0]
        for n in range(3):
            r=58+n*22+8*math.sin(t*20)
            draw.arc((center[0]-r,center[1]-r*.55,center[0]+r,center[1]+r*.55),195,340,fill='#238f84',width=3)
        draw.text((1580,820),f'{hz} Hz',font=FONTS[24],fill='#197a71')
    draw.text((67,995),'Visualização conceitual • conexões ilustrativas • áudio sintetizado pelo código',font=FONTS[22],fill='#4c6770')
    draw.text((67,1032),'Não é filmagem da montagem nem esquema de ligação. Referência elétrica: docs/HARDWARE.md e docs/AUDIO.md.',font=FONTS[18],fill='#627b82')
    return canvas.convert('RGB')

if args.preview is not None:
    target=BUILD/f'eletronica-{args.preview:g}.jpg';render(round(args.preview*FPS)).save(target,quality=95)
    print(target);raise SystemExit

screen=OUT/'labirinto-so-tela.mp4';video=OUT/'labirinto-eletronica.mp4'
subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-y','-f','rawvideo','-pixel_format','rgb24',
                '-video_size','160x128','-framerate','30','-i',str(BUILD/'game.rgb'),'-i',str(BUILD/'audio.wav'),
                '-vf','scale=1280:1024:flags=neighbor','-c:v','libx264','-preset','fast','-crf','17','-pix_fmt','yuv420p',
                '-c:a','aac','-b:a','160k','-movflags','+faststart','-shortest',str(screen)],check=True)
encoder=subprocess.Popen(['ffmpeg','-hide_banner','-loglevel','error','-y','-f','rawvideo','-pixel_format','rgb24',
    '-video_size',f'{W}x{H}','-framerate','30','-i','-','-i',str(BUILD/'audio.wav'),'-c:v','libx264','-preset','fast',
    '-crf','19','-pix_fmt','yuv420p','-c:a','aac','-b:a','160k','-movflags','+faststart','-shortest',str(video)],stdin=subprocess.PIPE)
for i in range(900):
    picture=render(i);encoder.stdin.write(picture.tobytes())
    if i==360:picture.save(OUT/'capa-eletronica.jpg',quality=94)
    if i%150==0:print(f'Rendered electronics {i}/900',flush=True)
encoder.stdin.close();assert encoder.wait()==0
Image.fromarray(np.asarray(frames[360])).resize((1280,1024),Image.Resampling.NEAREST).save(OUT/'capa-so-tela.png')
manifest={'duration_seconds':30,'fps':30,'screen_resolution':[1280,1024],'electronics_resolution':[W,H],
          'source':'Same actual C frames and synthesized sequencer audio as labirinto-linkedin.mp4',
          'electronics':'Conceptual illustrated layout; not a wiring diagram or physical recording',
          'artifacts':{p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in [screen,video,OUT/'capa-eletronica.jpg',OUT/'capa-so-tela.png']}}
(OUT/'manifest-variantes.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8')
print(video,flush=True)
