import json,subprocess,urllib.request,os,sys
from PIL import Image,ImageDraw,ImageFont
DAY=int(sys.argv[1]) if len(sys.argv)>1 else 0
CH=5   # verses per day
RECITER="ar.alafasy"
def get(u): return json.load(urllib.request.urlopen(u,timeout=30))
PLAN=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"plan.json")))
S,v1,v2,_d=PLAN[DAY%len(PLAN)]
lo,hi=v1-1,v2
ar=get(f"https://api.alquran.cloud/v1/surah/{S}/quran-uthmani")["data"]
en=get(f"https://api.alquran.cloud/v1/surah/{S}/en.sahih")["data"]
ar["ayahs"]=ar["ayahs"][lo:hi]; en["ayahs"]=en["ayahs"][lo:hi]
PAL=[((120,180,235),(214,236,252)),((150,190,240),(255,236,220)),((135,200,230),(226,246,244)),((170,190,245),(250,230,245)),((110,170,225),(235,245,255)),((140,185,235),(255,244,214))]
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
import random
from PIL import ImageFilter, ImageChops
random.seed(DAY)
CW=W*2
def layer(sz,seed):
    random.seed(seed)
    n=Image.effect_noise((sz[0],sz[1]),90)
    return n
cl=Image.new("L",(CW,H),0)
acc=None
for k,(cell,wt) in enumerate([(480,0.55),(240,0.3),(120,0.15)]):
    n=Image.effect_noise((CW//cell+2,H//cell+2),64).resize((CW,H),Image.BICUBIC)
    n=n.point(lambda v,w=wt:int(v*w))
    acc=n if acc is None else ImageChops.add(acc,n)
acc=acc.filter(ImageFilter.GaussianBlur(25))
acc=acc.point(lambda v:max(0,min(255,int((v-118)*5.5))))
# make it tile horizontally for a seamless pan
sky=Image.new("RGB",(CW,H))
sp=sky.load()
top,bot=PAL[DAY%len(PAL)]
for y in range(H):
    t=y/H;c=tuple(int(top[q]+(bot[q]-top[q])*t) for q in range(3))
    for x in range(0,CW,1): sp[x,y]=c
sky=Image.composite(Image.new("RGB",(CW,H),(255,255,255)),sky,acc.filter(ImageFilter.GaussianBlur(6)))
sky.save("sky.png")
clips=[]
for i,a in enumerate(ar["ayahs"]):
    txt=a["text"]
    tr=en["ayahs"][i]["text"].strip()
    if tr.endswith('"') and tr.count('"')%2==1: tr=tr[:-1].rstrip()
    im=Image.new('RGBA',(W,H),(0,0,0,0));d=ImageDraw.Draw(im)
    d.text((W/2,130),f'Surah {ar["englishName"]}',font=FT,fill=(138,98,24),anchor="mm")
    d.text((W/2,230),ar['name'],font=ImageFont.truetype('/usr/share/fonts/truetype/noto/NotoNaskhArabic-Regular.ttf',64),fill=(138,98,24),anchor='mm',direction='rtl',language='ar')
    tr_font=FE;ar_font=FA;ls=130;ts=62
    for sc in (1,0.85,0.7,0.58,0.48,0.4):
        ar_font=ImageFont.truetype("/usr/share/fonts/truetype/noto/NotoNaskhArabic-Regular.ttf",int(84*sc))
        tr_font=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",int(42*sc))
        ls=int(130*sc);ts=int(62*sc)
        al=wrap(d,txt,ar_font,900,direction="rtl",language="ar");tl=wrap(d,tr,tr_font,900)
        if len(al)*ls+len(tl)*ts+130<=1300: break
    tot=len(al)*ls+130+len(tl)*ts
    y=max(330,int(1050-tot/2))+ls//2
    for l in al:
        d.text((W/2,y),l,font=ar_font,fill=(16,44,84),anchor="mm",direction="rtl",language="ar");y+=ls
    y+=40
    d.line((340,y,740,y),fill=(138,98,24),width=3);y+=60
    for l in tl:
        d.text((W/2,y),l,font=tr_font,fill=(34,64,100),anchor="mm");y+=ts
    d.text((W/2,1780),f'Verse {a["numberInSurah"]} · Reciter: Mishary Alafasy · Text & audio: AlQuran.cloud',font=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",28),fill=(80,108,134),anchor="mm")
    im.save(f"f{i}.png")
    subprocess.run(["curl","-sL","-o",f"a{i}.mp3",f'https://cdn.islamic.network/quran/audio/128/{RECITER}/{a["number"]}.mp3'],check=True)
    subprocess.run(["ffmpeg","-y","-loglevel","error","-i",f"a{i}.mp3","-af","apad=pad_dur=0.8","-ar","44100","-ac","2",f"p{i}.wav"],check=True)
    dur=float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",f"p{i}.wav"]))
    clips.append((i,dur))
T=sum(d for _,d in clips)
open("list.txt","w").write("".join(f"file 'p{i}.wav'\n" for i,_ in clips))
subprocess.run(["ffmpeg","-y","-loglevel","error","-f","concat","-i","list.txt","-c","copy","all.wav"],check=True)
cmd=["ffmpeg","-y","-loglevel","error","-loop","1","-framerate","30","-i","sky.png","-i","all.wav"]
for i,_ in clips: cmd+=["-i",f"f{i}.png"]
fc=f"[0:v]crop=1080:1920:x='(iw-1080)*t/{T:.3f}':y=0,fps=30[b0];";t=0;prev="b0"
for k,(i,d) in enumerate(clips):
    fc+=f"[{prev}][{k+2}:v]overlay=0:0:enable='between(t,{t:.3f},{t+d:.3f})'[b{k+1}];";prev=f"b{k+1}";t+=d
fc+=f"[{prev}]format=yuv420p[v]"
cmd+=["-filter_complex",fc,"-map","[v]","-map","1:a","-t",f"{T:.3f}","-shortest","-c:v","libx264","-preset","veryfast","-c:a","aac",f"reel_day{DAY}.mp4"]
subprocess.run(cmd,check=True)
meta={"title":f'Surah {ar["englishName"]} {ar["ayahs"][0]["numberInSurah"]}-{ar["ayahs"][-1]["numberInSurah"]} | Quran Recitation',"tags":["quran","recitation","shorts",ar["englishName"]]}
json.dump(meta,open(f"meta_day{DAY}.json","w"),indent=1)
