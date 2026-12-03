import json,subprocess,urllib.request,os,sys
from PIL import Image,ImageDraw,ImageFont
S=int(sys.argv[1]) if len(sys.argv)>1 else 112
RECITER="ar.alafasy"
def get(u): return json.load(urllib.request.urlopen(u,timeout=30))
ar=get(f"https://api.alquran.cloud/v1/surah/{S}/quran-uthmani")["data"]
en=get(f"https://api.alquran.cloud/v1/surah/{S}/en.sahih")["data"]
BIS="بِسْمِ ٱللَّهِ ٱلرَّحْمَٰنِ ٱلرَّحِيمِ "
W,H=1080,1920
FA=ImageFont.truetype("/usr/share/fonts/truetype/noto/NotoNaskhArabic-Regular.ttf",84)
FE=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",42)
FT=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",40)
FTA=FA
def wrap(d,t,f,maxw,**k):
    ws=t.split(" ");lines=[];cur=""
    for w in ws:
        c=(cur+" "+w).strip()
        if d.textlength(c,font=f,**k)<=maxw: cur=c
        else: lines.append(cur);cur=w
    lines.append(cur);return lines
bg=Image.new("RGB",(W,H))
px=bg.load()
for y in range(H):
    for x in range(0,W):
        t=y/H; v=abs(x-W/2)/(W/2)
        px[x,y]=(int(8+14*t-6*v),int(24+40*(1-t)-10*v),int(40+30*(1-t)-12*v))
clips=[]
for i,a in enumerate(ar["ayahs"]):
    txt=a["text"]
    if i==0 and S not in (1,9): txt=" ".join(txt.split(" ")[4:])
    tr=en["ayahs"][i]["text"].strip()
    if tr.endswith('"') and tr.count('"')%2==1: tr=tr[:-1].rstrip()
    im=Image.new('RGBA',(W,H),(0,0,0,0));d=ImageDraw.Draw(im)
    d.text((W/2,130),f'Surah {ar["englishName"]}',font=FT,fill=(200,170,110),anchor="mm")
    d.text((W/2,230),ar['name'],font=ImageFont.truetype('/usr/share/fonts/truetype/noto/NotoNaskhArabic-Regular.ttf',64),fill=(200,170,110),anchor='mm',direction='rtl',language='ar')
    y=700
    for l in wrap(d,txt,FA,900,direction="rtl",language="ar"):
        d.text((W/2,y),l,font=FA,fill=(255,255,255),anchor="mm",direction="rtl",language="ar");y+=130
    y+=60
    d.line((340,y,740,y),fill=(200,170,110),width=3);y+=70
    for l in wrap(d,tr,FE,900):
        d.text((W/2,y),l,font=FE,fill=(220,225,235),anchor="mm");y+=62
    d.text((W/2,1780),f'Verse {a["numberInSurah"]} · Reciter: Mishary Alafasy · Text & audio: AlQuran.cloud',font=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",28),fill=(140,150,165),anchor="mm")
    im.save(f"f{i}.png")
    subprocess.run(["curl","-sL","-o",f"a{i}.mp3",f'https://cdn.islamic.network/quran/audio/128/{RECITER}/{a["number"]}.mp3'],check=True)
    subprocess.run(["ffmpeg","-y","-loglevel","error","-i",f"a{i}.mp3","-af","apad=pad_dur=0.8","-ar","44100","-ac","2",f"p{i}.wav"],check=True)
    dur=float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",f"p{i}.wav"]))
    clips.append((i,dur))
T=sum(d for _,d in clips)
open("list.txt","w").write("".join(f"file 'p{i}.wav'\n" for i,_ in clips))
subprocess.run(["ffmpeg","-y","-loglevel","error","-f","concat","-i","list.txt","-c","copy","all.wav"],check=True)
cmd=["ffmpeg","-y","-loglevel","error","-f","lavfi","-i",f"gradients=s=1080x1920:d={T+1}:r=30:speed=0.012:c0=0x06222e:c1=0x0b1530:c2=0x123b3a:c3=0x1b1a3a:nb_colors=4:type=radial","-i","all.wav"]
for i,_ in clips: cmd+=["-i",f"f{i}.png"]
fc="[0:v]gblur=sigma=40,vignette=PI/5[b0];";t=0;prev="b0"
for k,(i,d) in enumerate(clips):
    fc+=f"[{prev}][{k+2}:v]overlay=0:0:enable='between(t,{t:.3f},{t+d:.3f})'[b{k+1}];";prev=f"b{k+1}";t+=d
fc+=f"[{prev}]format=yuv420p[v]"
cmd+=["-filter_complex",fc,"-map","[v]","-map","1:a","-t",f"{T:.3f}","-c:v","libx264","-preset","veryfast","-c:a","aac",f"reel_{S}.mp4"]
subprocess.run(cmd,check=True)
meta={"title":f'Surah {ar["englishName"]} ({ar["englishNameTranslation"]}) | Quran Recitation',"tags":["quran","recitation","shorts",ar["englishName"]]}
json.dump(meta,open(f"meta_{S}.json","w"),indent=1)
