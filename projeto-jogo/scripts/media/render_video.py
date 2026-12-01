"""Render a LinkedIn video from actual C game frames and audio frequencies.

Run on Linux/WSL: Python 3 + Pillow + NumPy, GCC and FFmpeg on PATH.
No physical hardware recording, RTOS simulation or external media required.
"""
import argparse
import csv
import hashlib
import json
import math
from pathlib import Path
import subprocess
import wave

import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = Path(__file__).resolve().parents[2]
BUILD = ROOT/'build/media'
OUTPUT = ROOT/'docs/assets/media'
FPS, SECONDS = 30, 30
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--width', type=int, default=1080)
parser.add_argument('--preview', type=float, help='Render one frame at the given second')
parser.add_argument('--skip-export', action='store_true')
args = parser.parse_args()
BUILD.mkdir(parents=True, exist_ok=True)
OUTPUT.mkdir(parents=True, exist_ok=True)
if not args.skip_export:
    core = ROOT/'Game_Start2_STM32F411CE/Core'
    modules=['maze_game','maze_map','maze_mapdata','game_renderer','game_audio','fonts']
    subprocess.run(['gcc','-std=c11','-O2','-Wall','-Wextra','-Werror',
                    '-I'+str(ROOT/'tests/stubs'),'-I'+str(core/'Inc'),
                    str(ROOT/'scripts/media/export_game.c'),
                    *[str(core/'Src'/f'{m}.c') for m in modules],
                    '-o',str(BUILD/'export_game')],check=True)
    subprocess.run([str(BUILD/'export_game'),str(BUILD)],check=True)

trace=[{k:int(v) for k,v in row.items()} for row in csv.DictReader((BUILD/'trace.csv').open())]
tones=[int(row['hz']) for row in csv.DictReader((BUILD/'tones.csv').open())]
frames=np.memmap(BUILD/'game.rgb',dtype=np.uint8,mode='r',shape=(900,128,160,3))
W=args.width; H=W*16//9; S=W/1080
def font(size, bold=False, mono=False):
    stem='DejaVuSansMono' if mono else 'DejaVuSans'
    path=Path('/usr/share/fonts/truetype/dejavu')/(stem+('-Bold' if bold else '')+'.ttf')
    return ImageFont.truetype(str(path),max(1,round(size*S)))
F={key:font(size,bold,mono) for key,size,bold,mono in [
    ('hero',86,True,False),('subtitle',30,False,False),('label',22,False,True),
    ('phase',43,True,False),('body',27,False,False),('metric',40,True,True),
    ('small',21,False,False),('tiny',18,False,True)]}
TEAL='#61f4cd'; WHITE='#eef5f5'; MUTED='#9aafb8'
def xy(point): return tuple(round(v*S) for v in point)
def text(draw,point,value,key='body',color=WHITE):
    draw.text(xy(point),value,font=F[key],fill=color)

# A clean technical backdrop; all illustrated hardware is conceptual.
yy,xx=np.mgrid[0:H,0:W]
light=np.exp(-(((xx-W*.53)/(W*.7))**2+((yy-H*.49)/(H*.36))**2)*2)
background=np.empty((H,W,3),dtype=np.uint8)
for i,(base,boost) in enumerate([(9,8),(17,18),(25,21)]): background[:,:,i]=base+boost*light
BASE=Image.fromarray(background)
d=ImageDraw.Draw(BASE)
for x in range(60,1080,60): d.line([xy((x,490)),xy((x,1280))],fill='#172a34',width=1)
for y in range(500,1280,60): d.line([xy((60,y)),xy((1020,y))],fill='#172a34',width=1)

def project(points,t):
    # Perspective camera with gentle yaw/pitch: stable, legible display.
    ax=math.radians(13+3*math.sin(t*.24)); ay=math.radians(-13+7*math.sin(t*.18))
    az=math.radians(-5+2*math.sin(t*.15))
    rx=np.array([[1,0,0],[0,math.cos(ax),-math.sin(ax)],[0,math.sin(ax),math.cos(ax)]])
    ry=np.array([[math.cos(ay),0,math.sin(ay)],[0,1,0],[-math.sin(ay),0,math.cos(ay)]])
    rz=np.array([[math.cos(az),-math.sin(az),0],[math.sin(az),math.cos(az),0],[0,0,1]])
    p=np.asarray(points)@(rz@ry@rx).T
    factor=1450/(1450+p[:,2]); zoom=1+.025*math.sin(t*.13)
    return [(S*(540+x*f*zoom),S*(900+y*f*zoom)) for (x,y,_),f in zip(p,factor)]
def quad(x0,y0,x1,y1,z=0): return [(x0,y0,z),(x1,y0,z),(x1,y1,z),(x0,y1,z)]
def warp(image,points):
    # Inverse homography from destination canvas coordinates into source pixels.
    src=[(0,0),(image.width,0),(image.width,image.height),(0,image.height)]
    matrix=[]; values=[]
    for (x,y),(u,v) in zip(points,src):
        matrix.extend([[x,y,1,0,0,0,-u*x,-u*y],[0,0,0,x,y,1,-v*x,-v*y]])
        values.extend([u,v])
    coeff=np.linalg.solve(np.asarray(matrix),np.asarray(values))
    return image.transform((W,H),Image.Transform.PERSPECTIVE,coeff,
                           resample=Image.Resampling.BICUBIC)

def phase(row,t):
    state=row['state']
    if t>=26: return 'Do código à experiência.','C • ARM Cortex-M4 • FreeRTOS'
    if state==1: return 'Um joystick. Nove desafios.','Seleção de menu com resposta sonora.'
    if state==2: return 'Tudo pronto para jogar.','Entrada, regras e desenho em três tarefas.'
    if state==4: return 'Pausar também é um estado.','Posição, vidas e tempo são preservados.'
    if state==5: return 'Cada colisão tem resposta.','A regra muda o estado. O som acompanha.'
    if state==6: return 'Objetivo alcançado.','Pontuação calculada pela lógica do jogo.'
    if row['map']>1: return 'O próximo mapa começa.','9 mapas • 3 níveis de dificuldade'
    return 'Precisão em cada movimento.','ADC + DMA → entrada → lógica → display SPI'

def render(index):
    t=index/FPS; row=trace[index]
    canvas=BASE.copy(); draw=ImageDraw.Draw(canvas)
    text(draw,(78,65),'MICROCONTROLADORES II / IFSC','label',TEAL)
    text(draw,(72,120),'Labirinto','hero')
    text(draw,(72,218),'de Precisão','hero')
    text(draw,(78,341),'Um jogo embarcado em STM32F411.','subtitle',MUTED)
    draw.rounded_rectangle([xy((78,411)),xy((1002,464))],radius=round(15*S),fill='#19333d')
    text(draw,(98,424),'C / FREERTOS     160 × 128 PX     PWM / ÁUDIO','label',TEAL)

    top=project(quad(-408,-340,408,340),t)
    bottom=project(quad(-408,-340,408,340,30),t)
    shadow=Image.new('RGBA',(W,H)); sd=ImageDraw.Draw(shadow)
    sd.polygon([(x+15*S,y+45*S) for x,y in bottom],fill=(0,0,0,170))
    canvas=Image.alpha_composite(canvas.convert('RGBA'),shadow.filter(ImageFilter.GaussianBlur(25*S)))
    draw=ImageDraw.Draw(canvas)
    for a,b in [(1,2),(2,3),(3,0)]:
        draw.polygon([top[a],top[b],bottom[b],bottom[a]],fill='#10242d',outline='#28434e')
    draw.polygon(top,fill='#22424c',outline='#63808a')
    # Abstract PCB traces, screws and screen surround, deliberately not a board replica.
    for side in [-1,1]:
        for j in range(5):
            points=project([(side*379,-245+j*120,0),(side*348,-245+j*120,0),
                            (side*335,-226+j*120,0)],t)
            draw.line(points,fill='#4c7380',width=max(1,round(2*S)))
    for x in [-378,378]:
        for y in [-306,306]:
            cx,cy=project([(x,y,0)],t)[0]; r=8*S
            draw.ellipse((cx-r,cy-r,cx+r,cy+r),fill='#9ab3b7',outline='#c9d6d7',width=2)
            draw.line((cx-r*.5,cy,cx+r*.5,cy),fill='#29414b',width=2)
    draw.polygon(project(quad(-340,-279,340,279,-3),t),fill='#030b10',outline='#6d919b')
    display=Image.fromarray(np.asarray(frames[index])).resize((640,512),Image.Resampling.NEAREST).convert('RGBA')
    canvas=Image.alpha_composite(canvas,warp(display,project(quad(-320,-256,320,256,-5),t)))
    draw=ImageDraw.Draw(canvas)
    # Label and status of the real simulation, outside the screen.
    names={0:'CALIBRAÇÃO',1:'MENU',2:'PREPARAÇÃO',3:'JOGANDO',4:'PAUSA',5:'COLISÃO',6:'RESULTADO',7:'VITÓRIA',8:'DERROTA',9:'FALHA',10:'TUTORIAL'}
    text(draw,(78,1295),f"ESTADO / {names[row['state']]}",'label',TEAL)
    title,desc=phase(row,t)
    text(draw,(75,1340),title,'phase')
    text(draw,(78,1404),desc,'body',MUTED)
    # Sound visualisation: responds only to the sequencer's actual notes.
    hz=tones[min(len(tones)-1,int(t*100))]
    recent=any(tones[max(0,int(t*100)-10):int(t*100)+1])
    draw.rounded_rectangle([xy((78,1475)),xy((1002,1668))],radius=round(22*S),fill='#132a35',outline='#29424d',width=1)
    text(draw,(104,1497),'SOM DO CÓDIGO','label',TEAL)
    text(draw,(104,1534),f'{hz} Hz' if hz else 'silêncio','metric')
    for j in range(45):
        x=480+j*10; amp=(10+50*abs(math.sin(j*.53+t*27)))*int(hz>0)
        draw.line([xy((x,1570-amp)),xy((x,1570+amp))],fill=TEAL if hz else '#38505c',width=max(2,round(4*S)))
    if recent:
        for radius in [19,33,47]:
            draw.arc([xy((930-radius,1516-radius)),xy((930+radius,1516+radius))],-55,55,fill=TEAL,width=max(1,round(3*S)))
    text(draw,(104,1622),'Frequências do sequenciador • áudio sintetizado','small',MUTED)
    text(draw,(78,1712),'MATEUS SALGADO  /  ENGENHARIA ELETRÔNICA','label')
    text(draw,(78,1760),'github.com/mateusalgado/IFSC_MIC2','small',TEAL)
    text(draw,(78,1810),'SIMULAÇÃO DO CÓDIGO • MONTAGEM CONCEITUAL','tiny',MUTED)
    text(draw,(78,1840),'Não é filmagem da placa nem gravação do buzzer.','small',MUTED)
    draw.line([xy((78,1888)),xy((1002,1888))],fill='#29414b',width=max(1,round(3*S)))
    draw.line([xy((78,1888)),xy((78+924*t/SECONDS,1888))],fill=TEAL,width=max(1,round(3*S)))
    return canvas.convert('RGB')

if args.preview is not None:
    path=BUILD/f'preview-{args.preview:g}.jpg'
    render(min(899,round(args.preview*FPS))).save(path,quality=94)
    print(path);raise SystemExit

# Band-limited square-wave approximation at exact sequencer frequencies.
# It illustrates PWM notes, not the measured acoustic response of the piezo.
rate=48000; per_tick=rate//100; signal=np.zeros(SECONDS*rate,dtype=np.float64)
phase_value=0.0
for tick,hz in enumerate(tones):
    if not hz: continue
    ph=phase_value+2*np.pi*hz*np.arange(per_tick)/rate
    block=sum(np.sin(n*ph)/n for n in [1,3,5,7] if n*hz<rate/2)*.13
    # Smooth note boundaries over 1ms to avoid artificial clicks.
    if tick==0 or tones[tick-1]!=hz: block[:48]*=np.linspace(0,1,48)
    if tick==len(tones)-1 or tones[tick+1]!=hz: block[-48:]*=np.linspace(1,0,48)
    signal[tick*per_tick:(tick+1)*per_tick]=block
    phase_value=(ph[-1]+2*np.pi*hz/rate)%(2*np.pi)
wav=BUILD/'audio.wav'
with wave.open(str(wav),'wb') as out:
    out.setnchannels(1);out.setsampwidth(2);out.setframerate(rate)
    out.writeframes((np.clip(signal,-1,1)*32767).astype('<i2').tobytes())
video=OUTPUT/'labirinto-linkedin.mp4'
command=['ffmpeg','-hide_banner','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24',
         '-s',f'{W}x{H}','-r',str(FPS),'-i','-','-i',str(wav),'-c:v','libx264',
         '-preset','fast','-crf','19','-pix_fmt','yuv420p','-c:a','aac','-b:a','160k',
         '-movflags','+faststart','-shortest',str(video)]
encoder=subprocess.Popen(command,stdin=subprocess.PIPE)
for i in range(900):
    picture=render(i)
    encoder.stdin.write(picture.tobytes())
    if i==360: picture.save(OUTPUT/'capa-linkedin.jpg',quality=94)
    if i%150==0: print(f'Rendered {i}/900',flush=True)
encoder.stdin.close()
assert encoder.wait()==0
subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-y','-ss','7','-t','5','-i',str(video),
    '-filter_complex','fps=10,scale=360:-1:flags=lanczos,split[a][b];[a]palettegen[p];[b][p]paletteuse',
    str(OUTPUT/'previa-perspectiva.gif')],check=True)
info={'duration_seconds':SECONDS,'fps':FPS,'width':W,'height':H,
      'source':'actual maze_game.c, game_renderer.c and game_audio.c; scripted input',
      'sound':'synthesized from Audio_Tick frequencies; not recorded from hardware',
      'physical_audio_validated':False,'frames':900,'sample_rate':rate,
      'states':sorted(set(row['state'] for row in trace)),
      'frequencies_hz':sorted(set(tones))}
info['game_source_commit']=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()
info['source_sha256']={name:hashlib.sha256((ROOT/'Game_Start2_STM32F411CE/Core/Src'/name).read_bytes()).hexdigest()
                       for name in ['maze_game.c','maze_map.c','maze_mapdata.c','game_renderer.c','game_audio.c','fonts.c']}
info['artifact_sha256']={p.name:hashlib.sha256(p.read_bytes()).hexdigest()
                         for p in [video,OUTPUT/'capa-linkedin.jpg',OUTPUT/'previa-perspectiva.gif']}
(BUILD/'media-manifest.json').write_text(json.dumps(info,indent=2),encoding='utf-8')
(OUTPUT/'manifest.json').write_text(json.dumps(info,indent=2),encoding='utf-8')
print(video,flush=True)
