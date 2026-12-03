import random, math
from PIL import Image, ImageDraw, ImageFilter, ImageChops

def grad(W,H,stops):
    img=Image.new("RGB",(W,H)); d=ImageDraw.Draw(img)
    for y in range(H):
        t=y/(H-1)
        for (t0,c0),(t1,c1) in zip(stops,stops[1:]):
            if t0<=t<=t1:
                u=(t-t0)/(t1-t0); d.line((0,y,W,y),fill=tuple(int(c0[i]+(c1[i]-c0[i])*u) for i in range(3))); break
    return img
def clouds(img,n,ymin,ymax,col,seed,scale=1.0):
    W,H=img.size; random.seed(seed)
    cl=Image.new("RGBA",(W,H),col[:3]+(0,)); cd=ImageDraw.Draw(cl)
    for _ in range(n):
        cx,cy=random.randint(0,W),random.randint(ymin,ymax)
        for k in range(5):
            r=random.randint(int(55*scale),int(110*scale)); ox=cx+k*int(70*scale)-int(140*scale)
            cd.ellipse((ox-r*1.6,cy-r*0.5,ox+r*1.6,cy+r*0.5),fill=col)
    cl=cl.filter(ImageFilter.GaussianBlur(20)); img.paste(cl,(0,0),cl)
def sparkle(d,x,y,s,fill):
    d.polygon([(x,y-s),(x+s*0.25,y-s*0.25),(x+s,y),(x+s*0.25,y+s*0.25),(x,y+s),(x-s*0.25,y+s*0.25),(x-s,y),(x-s*0.25,y-s*0.25)],fill=fill)
def crescent(img,mx,my,R,col,glowcol):
    W,H=img.size
    glow=Image.new("RGBA",(W,H),(0,0,0,0)); gd=ImageDraw.Draw(glow)
    for r,al in ((int(R*2.6),22),(int(R*1.9),34),(int(R*1.4),50)): gd.ellipse((mx-r,my-r,mx+r,my+r),fill=glowcol+(al,))
    glow=glow.filter(ImageFilter.GaussianBlur(30)); img.paste(glow,(0,0),glow)
    m=Image.new("L",(W,H),0); md=ImageDraw.Draw(m)
    md.ellipse((mx-R,my-R,mx+R,my+R),fill=255); md.ellipse((mx-R+int(R*.52),my-R-int(R*.16),mx+R+int(R*.52),my+R-int(R*.16)),fill=0)
    img.paste(Image.new("RGB",(W,H),col),(0,0),m)

def day(W,H,seed):
    random.seed(seed)
    PAL=[((120,180,235),(214,236,252)),((150,190,240),(255,236,220)),((135,200,230),(226,246,244)),((170,190,245),(250,230,245)),((110,170,225),(235,245,255)),((140,185,235),(255,244,214))]
    top,bot=PAL[seed%len(PAL)]
    img=grad(W,H,[(0,top),(1,bot)])
    clouds(img,14,200,1700,(255,255,255,120),seed,1.3)
    return img

def night(W,H,seed):
    random.seed(seed)
    img=grad(W,H,[(0,(14,20,58)),(0.6,(52,44,108)),(1,(214,120,138))])
    clouds(img,9,380,1100,(255,214,230,26),seed)
    sd=ImageDraw.Draw(img)
    for _ in range(170):
        x,y,r=random.randint(0,W),random.randint(0,360),random.choice([1,1,2,2,3])
        sd.ellipse((x-r,y-r,x+r,y+r),fill=random.choice([(255,255,255),(255,244,200),(210,225,255)]))
    for _ in range(22): sparkle(sd,random.randint(0,W),random.randint(40,300),random.randint(9,17),(255,248,215))
    crescent(img,1900,215,88,(255,240,190),(255,236,170))
    def layer(base,hmin,hmax,col,wmin,wmax,win,s2):
        random.seed(s2); x=-20; ld=ImageDraw.Draw(img)
        while x<W:
            w=random.randint(wmin,wmax); h=random.randint(hmin,hmax); ty=min(base-h,H-30)
            ld.rounded_rectangle((x,ty,x+w,H),radius=random.choice([10,26,w//2 if w<150 else 30]),fill=col)
            if random.random()<0.4: ld.ellipse((x+w*0.35,ty-18,x+w*0.65,ty+18),fill=col)
            if win:
                for wy in range(ty+28,base-10,46):
                    for wx in range(x+16,x+w-30,38):
                        if random.random()<0.42: ld.rounded_rectangle((wx,wy,wx+17,wy+24),radius=5,fill=random.choice([(255,214,120),(255,226,150),(255,190,110)]))
            x+=w+random.randint(-6,10)
    layer(1960,160,300,(68,56,120),110,200,False,1); layer(2000,120,240,(40,34,86),100,190,True,2); layer(2040,60,160,(24,20,58),90,170,True,3)
    return img

def hills(W,H,seed):  # soft sunrise over pastel hills
    random.seed(seed)
    img=grad(W,H,[(0,(255,196,170)),(0.35,(255,222,196)),(0.65,(255,240,214)),(1,(255,226,190))])
    d=ImageDraw.Draw(img)
    sx=random.choice([700,1480]); sy=1480
    glow=Image.new("RGBA",(W,H),(0,0,0,0)); gd=ImageDraw.Draw(glow)
    for r,al in ((420,30),(300,46),(200,70)): gd.ellipse((sx-r,sy-r,sx+r,sy+r),fill=(255,236,170,al))
    glow=glow.filter(ImageFilter.GaussianBlur(40)); img.paste(glow,(0,0),glow)
    d=ImageDraw.Draw(img); d.ellipse((sx-120,sy-120,sx+120,sy+120),fill=(255,244,190))
    clouds(img,12,150,1200,(255,255,255,150),seed,1.2)
    # birds
    d=ImageDraw.Draw(img)
    for _ in range(7):
        x,y=random.randint(100,W-100),random.randint(120,320); s=random.randint(16,28)
        d.arc((x-s,y-s//2,x,y+s//2),200,340,fill=(120,90,100),width=4); d.arc((x,y-s//2,x+s,y+s//2),200,340,fill=(120,90,100),width=4)
    # rolling hills, 3 layers
    cols=[(255,190,170),(236,168,160),(204,140,150)]
    bases=[1700,1780,1850]; amps=[70,80,90]
    for k in range(3):
        ph=random.random()*6; pts=[(0,H)]
        for x in range(0,W+20,20):
            y=bases[k]+amps[k]*math.sin(x/(260+k*60)+ph)+amps[k]*.5*math.sin(x/110+ph*2)
            pts.append((x,int(y)))
        pts.append((W,H)); d.polygon(pts,fill=cols[k])
    # tiny cute trees
    random.seed(seed+5)
    for _ in range(16):
        x=random.randint(0,W); y=random.randint(1830,1890); d.rectangle((x-3,y,x+3,y+30),fill=(150,100,110)); d.ellipse((x-22,y-38,x+22,y+8),fill=(186,120,138))
    return img

def dunes(W,H,seed):  # teal-to-gold desert dusk with palms and lantern stars
    random.seed(seed)
    img=grad(W,H,[(0,(20,52,88)),(0.5,(48,88,120)),(0.8,(112,100,128)),(1,(158,108,112))])
    d=ImageDraw.Draw(img)
    clouds(img,8,300,1000,(255,230,200,30),seed)
    d=ImageDraw.Draw(img)
    for _ in range(140):
        x,y,r=random.randint(0,W),random.randint(0,340),random.choice([1,2,2,3]); d.ellipse((x-r,y-r,x+r,y+r),fill=(255,248,225))
    for _ in range(16): sparkle(d,random.randint(0,W),random.randint(40,300),random.randint(9,15),(255,248,215))
    # hanging lanterns (cute)
    for lx in (230,1140,1960):
        ly=random.randint(120,260)
        d.line((lx,0,lx,ly),fill=(200,170,110),width=3)
        d.rounded_rectangle((lx-22,ly,lx+22,ly+54),radius=10,fill=(255,208,110)); d.polygon([(lx-26,ly),(lx+26,ly),(lx,ly-22)],fill=(210,150,70))
        g=Image.new("RGBA",(W,H),(0,0,0,0)); ImageDraw.Draw(g).ellipse((lx-90,ly-60,lx+90,ly+120),fill=(255,214,120,40)); g=g.filter(ImageFilter.GaussianBlur(25)); img.paste(g,(0,0),g); d=ImageDraw.Draw(img)
    cols=[(150,104,112),(122,84,100),(88,62,84)]; bases=[1720,1790,1860]
    for k in range(3):
        ph=random.random()*6; pts=[(0,H)]
        for x in range(0,W+20,20): pts.append((x,int(bases[k]+60*math.sin(x/(380-k*50)+ph)+25*math.sin(x/140+ph))))
        pts.append((W,H)); d.polygon(pts,fill=cols[k])
    # cute palms on the front dune
    for px in (320,1000,1700):
        py=1880; d.line((px,py,px+14,py-130),fill=(60,44,60),width=9)
        for ang in (-150,-110,-70,-30):
            ex=px+14+90*math.cos(math.radians(ang)); ey=py-130+60*math.sin(math.radians(ang))
            d.line((px+14,py-130,ex,ey),fill=(52,74,84),width=10)
    return img

STYLES=[("day",day,"light"),("night",night,"dark"),("sunrise",hills,"light"),("dunes",dunes,"dark")]
