"""Draws every texture used by the house. All patterns and pictures are original.
   python textures.py            (needs numpy + pillow)"""
import numpy as np, os
from PIL import Image, ImageDraw, ImageFilter
OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'textures'); os.makedirs(OUT,exist_ok=True)
rng=np.random.default_rng(7)

def noise(h,w,beta=2.0,seed=0,lo=1,hi=1e9):
    """Tileable fractal noise, 0..1."""
    r=np.random.default_rng(seed); f=np.hypot(np.fft.fftfreq(h)[:,None]*h,np.fft.fftfreq(w)[None]*w); a=np.where((f>=lo)&(f<=hi),1/np.maximum(f,1)**(beta/2),0)
    n=np.fft.ifft2(np.fft.fft2(r.normal(size=(h,w)))*a).real; n=(n-n.mean())/n.std(); return np.clip(.5+n/6,0,1)
def save(name,a,q=92):
    a=np.clip(np.asarray(a),0,255).astype(np.uint8); Image.fromarray(a).save(f'{OUT}/{name}.jpg',quality=q)
def col(c): return np.array(c,float)[None,None]
def lerp(a,b,t): return a+(b-a)*t[...,None]

# ---- building materials (tile size in metres is noted; house.py uses the same numbers)
def brick(name,cols,mortar,w=1.8,h=1.2,px=1024):           # 8 stretchers x 16 courses
    W,Hh=px,int(px*h/w); y,x=np.mgrid[:Hh,:W]; mx,my=x/W*w,y/Hh*h; row=(my/.075).astype(int); xs=mx+(row%2)*.1125; c=(xs/.225).astype(int)%8
    fx,fy=xs%.225,my%.075; m=(fx<.010)|(fy<.010); r=np.random.default_rng(3); pick=r.integers(0,len(cols),(17,9)); sh=r.normal(1,.07,(17,9)); C=np.array(cols,float)[pick[row,c]]*sh[row,c][...,None]
    n=noise(Hh,W,1.2,5,8); C*=(.86+.28*n)[...,None]; C=np.where(m[...,None],np.array(mortar,float)*(.9+.2*n)[...,None],C); save(name,C)
brick('brick_buff',[(196,120,66),(205,130,72),(186,108,60),(210,142,84),(176,104,66),(200,126,74)],(176,156,130))
brick('brick_red',[(150,66,50),(162,74,56),(140,58,46),(170,84,62)],(170,150,134))
def slate(px=1024):                                          # 2.4 x 2.4 m, courses .2, tile .3
    y,x=np.mgrid[:px,:px]; m=2.4/px; mx,my=x*m,y*m; row=(my/.2).astype(int); xs=mx+(row%2)*.15; c=(xs/.3).astype(int)%8; r=np.random.default_rng(4); sh=r.normal(1,.06,(13,9))[row,c]
    fy=my%.2; edge=(xs%.3<.006)|(fy<.008); n=noise(px,px,1.4,6,6); C=col((92,98,108))*(sh*(.85+.3*n)*(1-.25*np.exp(-(fy)/.02)))[...,None]; C=np.where(edge[...,None],col((44,47,54)),C); save('slate',C)
slate()
def carpet(name,c,amp=.10): n=noise(1024,1024,.35,11,30); s=noise(1024,1024,2.2,12,2,20); save(name,col(c)*((1-amp)+amp*2*n+ .10*(s-.5))[...,None])
carpet('carpet',(186,177,166),.16)
def planks(name,base,dark,w=1.2,h=1.2,pw=.15,px=1024):
    y,x=np.mgrid[:px,:px]; mx,my=x/px*w,y/px*h; row=(my/pw).astype(int); r=np.random.default_rng(8); off=r.random(9)[row]*w; L=(((mx+off)%w)<.004)|((my%pw)<.003)
    g=np.zeros((px,px)); base_n=noise(px,px,1.6,9,3); 
    for k in range(int(h/pw)):
        yy=slice(int(k*pw/h*px),int((k+1)*pw/h*px)); a=noise(256,px,2.2,20+k,1); a=np.array(Image.fromarray((a*255).astype(np.uint8)).resize((px,yy.stop-yy.start))).astype(float)/255
        fine=np.random.default_rng(50+k).normal(size=(yy.stop-yy.start,px//32)); fine=np.array(Image.fromarray(((fine*.15+.5).clip(0,1)*255).astype(np.uint8)).resize((px,yy.stop-yy.start),Image.BICUBIC)).astype(float)/255; g[yy]=.55*a+.45*fine+r.normal(0,.05)
    C=lerp(col(base),col(dark),np.clip((g-.35)*1.8,0,1)); C=np.where(L[...,None],col(dark)*.6,C); save(name,C)
planks('vinyl_oak',(196,160,116),(140,100,64)); planks('vinyl_grey',(168,160,152),(122,114,108)); planks('cladding_grain',(150,98,64),(116,72,46),pw=.6)
planks('oak',(206,160,104),(168,120,70),pw=.3)
def lawn(): a=noise(1024,1024,.5,31,20);b=noise(1024,1024,2,32,1,12); save('lawn',lerp(col((74,104,38)),col((124,150,66)),np.clip(.2+a*.7+(b-.5)*.8,0,1)))
lawn()
def paving():
    n=noise(1024,1024,1,33,8); y,x=np.mgrid[:1024,:1024]; m=((x%512)<8)|((y%512)<8); save('paving',np.where(m[...,None],col((128,122,110)),col((196,188,172))*(.86+.28*n)[...,None]))
paving(); save('tarmac',col((92,93,97))*(.8+.4*noise(1024,1024,.4,34,20))[...,None])
def sparkle():
    r=np.random.default_rng(40); a=np.zeros((1024,1024)); a[r.integers(0,1024,2600),r.integers(0,1024,2600)]=1; b=np.array(Image.fromarray((a*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(.9))).astype(float); b=b/b.max(); save('worktop',col((20,20,23))+(b*230)[...,None]*np.array([1,1,.95]))
sparkle(); save('laminate',lerp(col((104,98,94)),col((138,130,124)),noise(1024,1024,1.8,41,2)))
def mosaic():                                                # .6 x .6 m, strips .012 high
    r=np.random.default_rng(42); C=np.zeros((1024,1024,3)); pal=np.array([(66,42,30),(224,210,188),(150,116,86),(238,232,220),(96,66,48),(188,164,138)],float); row=0; H_=20
    for y in range(0,1024,H_):
        x=-r.integers(0,120)
        while x<1024: w=r.integers(60,230); C[y:y+H_,max(0,x):max(0,x+w)]=pal[r.integers(6)]*r.normal(1,.05); C[y:y+H_,max(0,x):max(0,x+3)]=(205,200,192); x+=w
        C[y:y+3]=(205,200,192)
    save('mosaic',C)
mosaic()
# ---- fabrics
def tweed():                                                 # .48 x .48 m: soft woven bands with paired rows of dark stitches
    N=1024; y,x=np.mgrid[:N,:N]; r=np.random.default_rng(77); C=np.zeros((N,N,3)); cols=[(186,166,144),(160,139,119),(196,178,157),(146,125,107),(178,157,136)]; j=0; k=0
    while j<N: h=min(int(r.integers(10,26)),N-j); C[j:j+h]=cols[(k*2+int(r.integers(2)))%5]; j+=h; k+=1
    for q in range(8):                                       # a stitched band every 6 cm, every other one lighter
        c=q*128+40; o=int(r.integers(32)); C[c-16:c+34]*=.86
        for w in (0,16): m=(((x[c+w:c+w+8]+o)%32)<17); C[c+w:c+w+8]=np.where(m[...,None],np.array((58,44,42) if q%2 else (84,66,60)),C[c+w:c+w+8])
        C[c+66:c+70]*=.78
    f=(((x//4)+(y//4))%2)*.12+.94; C*=f[...,None]; C*=(.88+.24*noise(N,N,.3,50,60))[...,None]; save('tweed',C)
tweed()
def swirl():                                                 # grey marble with fine dark lines that come and go
    y,x=np.mgrid[:1024,:1024]/1024.; n1=noise(1024,1024,3.6,61,1,5); n2=noise(1024,1024,3.0,62,2,8); g=noise(1024,1024,2.6,64,1,8); lo,hi=np.percentile(g,[8,92]); g=np.clip((g-lo)/(hi-lo),0,1); v=y*24+n1*11+n2*2.2+1.6*np.sin(2*np.pi*x+n1*5); f=v%1; soft=.5+.5*np.sin(2*np.pi*v*.5)
    C=lerp(col((112,107,112)),col((156,150,154)),soft); L=lerp(col((170,165,167)),col((228,224,224)),soft); C=lerp(C,L,np.clip((g-.42)*2.6,0,1)); ln=np.clip(1-np.abs(f-.5)/(.05+.16*g),0,1)**.6; C=lerp(C,col((44,38,48)),ln*np.clip((g-.30)*2.2,.12,.95)); save('swirl',C)
swirl()
def linen(name,c,k=.10): y,x=np.mgrid[:512,:512]; a=noise(512,512,.6,70,30); w=.5*np.sin(x*2*np.pi/6)+.5*np.sin(y*2*np.pi/6); save(name,col(c)*(1-k+k*2*a+.03*w)[...,None])
for n_,c_ in dict(linen_cream=(226,218,204),linen_yellow=(226,218,52),linen_charcoal=(58,62,72),linen_taupe=(164,154,142),linen_grey=(120,122,132),linen_plum=(116,66,72),linen_white=(238,236,232)).items(): linen(n_,c_)
def wicker(): y,x=np.mgrid[:512,:512]; a=((x//16)%2)*2-1; t=np.sin(y*2*np.pi/16*1+ (a>0)*np.pi); C=col((138,124,112))*(.78+.22*t+.1*noise(512,512,.5,71,20))[...,None]; save('wicker',C)
wicker()
def ribs(name,c,n=22): y,x=np.mgrid[:1024,:1024]; t=np.abs(np.sin(np.pi*y*n/1024)); save(name,col(c)*(.72+.32*t**.5+.08*noise(1024,1024,.8,72,12))[...,None])
ribs('quilt_grey',(104,112,130)); ribs('quilt_white',(232,232,234),40)
def draw(size,bg): im=Image.new('RGB',(size[0]*2,size[1]*2),bg); return im,ImageDraw.Draw(im)
def done(im,name,grain=0): im=im.resize((im.width//2,im.height//2),Image.LANCZOS); a=np.asarray(im).astype(float); a*= (1-grain+2*grain*noise(a.shape[0],a.shape[1],.6,80,10))[...,None] if grain else 1; save(name,a)
im,d=draw((1024,1024),(236,232,226)); s=2048/6                 # gold broken hexagons
for i in range(-1,8):
    for j in range(-1,9):
        cx,cy=i*s+(j%2)*s/2,j*s*.866*.98
        for k in range(3):
            if (i*7+j*3+k)%4==0: continue
            a=np.pi/6+k*2*np.pi/3; d.line([cx,cy,cx+s*.57*np.cos(a),cy+s*.57*np.sin(a)],fill=(172,140,92),width=16)
done(im,'gold_hex',.05)
im,d=draw((1024,1024),(232,230,226))                          # throw: stripes and zigzags
pal=[(120,132,150),(214,210,204),(150,150,154),(236,234,230),(96,110,130)]; y=0;k=0
while y<2048:
    hh=[150,60,110,40][k%4]; c=pal[k%5]; d.rectangle([0,y,2048,y+hh],fill=c)
    if k%4 in(0,2):
        pts=[(x,y+(hh*.25 if (x//64)%2 else hh*.75)) for x in range(0,2049,64)]; d.line(pts,fill=(238,236,232),width=22)
    y+=hh;k+=1
done(im,'throw_zigzag',.06)
def tri(name,a,b,c):
    im,d=draw((1024,1024),a); s=2048/16
    for i in range(16):
        for j in range(16): x,y=i*s,j*s; d.polygon([(x,y+s),(x+s,y+s),(x+s,y)],fill=b if (i+j)%3 else c)
    done(im,name,.04)
tri('tri_teal',(228,230,230),(150,164,170),(176,188,190)); tri('tri_pink',(240,232,232),(222,192,196),(228,206,208))
im,d=draw((512,512),(226,222,216))
for i in range(0,1024,64): d.rectangle([i,0,i+30,1024],fill=(212,207,200))
for i in range(0,1024,64): d.rectangle([0,i,1024,i+30],fill=(206,201,194))
done(im,'check_cream')
im,d=draw((1024,1024),(226,222,216)); s=2048/8                 # blind: leaning blocks
for i in range(-1,9):
    for j in range(8):
        if (i+j)%2: x,y=i*s,j*s; q=s*.3; d.polygon([(x,y),(x+s,y+q),(x+s,y+s),(x,y+s-q)],fill=(96,88,88))
done(im,'blind_blocks',.05)
im,d=draw((1024,1024),(238,236,232))
for i in range(0,2048,128):
    for j in range(-256,2300,64): d.line([(i,j),(i+64,j+64),(i+128,j)],fill=(150,140,140),width=20)
done(im,'herringbone')
im,d=draw((1024,512),(236,232,224)); r=np.random.default_rng(9)   # patterned ceramic
for i in range(16):
    for j in range(8):
        x,y=i*128+(j%2)*64,j*128+20; d.ellipse([x,y,x+92,y+92],outline=(36,34,38),width=14); d.ellipse([x+34,y+34,x+58,y+58],fill=(36,34,38))
done(im,'vase_pattern')
im=Image.new('RGB',(1024,1024),(16,16,17)); d=ImageDraw.Draw(im)
for i in range(0,1024,32): d.line([(0,i),(1024,i)],fill=(44,44,46),width=8); d.line([(i,0),(i,1024)],fill=(30,30,32),width=8)
im.save(f'{OUT}/placemat.jpg')
# ---- pictures
def art(name,size,fn,bg=(240,238,234)): im,d=draw(size,bg); im=fn(im,d,im.width,im.height) or im; done(im,name,.03)
def abstract(im,d,W,H):
    r=np.random.default_rng(21); L=Image.new('RGB',(W,H),(214,206,200))
    for c,(x,y,w,h) in [((186,176,184),(.05,.1,.5,.4)),((226,214,196),(.5,.05,.45,.5)),((222,196,28),(.36,.08,.32,.85)),((226,204,52),(.14,.38,.62,.26)),((146,138,158),(.62,.62,.3,.24)),((232,226,216),(.08,.68,.3,.26)),((206,176,20),(.42,.3,.2,.4))]:
        m=Image.new('L',(W,H),0); ImageDraw.Draw(m).rectangle([x*W,y*H,(x+w)*W,(y+h)*H],fill=225); m=m.filter(ImageFilter.GaussianBlur(W*.012)); n=Image.fromarray((np.clip((noise(H,W,2.4,int(r.integers(999)),2)-.28)*2.4,0,1)*255).astype(np.uint8)); L=Image.composite(Image.new('RGB',(W,H),c),L,Image.fromarray((np.asarray(m).astype(float)*np.asarray(n)/255).astype(np.uint8)))
    return L
art('art_abstract',(640,720),abstract)
def leaf(d,x,y,a,l,w,c): t=np.linspace(0,1,14); q=[(x+np.cos(a)*l*k-np.sin(a)*w*np.sin(np.pi*k),y+np.sin(a)*l*k+np.cos(a)*w*np.sin(np.pi*k)) for k in t]+[(x+np.cos(a)*l*k+np.sin(a)*w*np.sin(np.pi*k),y+np.sin(a)*l*k-np.cos(a)*w*np.sin(np.pi*k)) for k in t[::-1]]; d.polygon(q,fill=c)
def leaves(im,d,W,H):
    r=np.random.default_rng(22)
    for k in range(3):
        y0=H*(.25+.26*k); pts=[(x*W/20,y0+H*.05*np.sin(x*.5+k*2)) for x in range(21)]; d.line(pts,fill=(58,54,52),width=9)
        for x,y in pts[1::1]:
            for s in (-1,1): leaf(d,x,y,s*(1.0+r.normal(0,.2)),W*.13*r.uniform(.7,1.2),W*.028,[(232,190,24),(240,206,64),(222,170,16),(248,222,110)][r.integers(4)])
art('art_leaves',(720,900),leaves,(244,243,240))
def tree(im,d,W,H):
    r=np.random.default_rng(23)
    def br(x,y,a,l,w):
        x2,y2=x+np.cos(a)*l,y+np.sin(a)*l; d.line([(x,y),(x2,y2)],fill=(120,98,92),width=max(2,int(w)))
        if l<W*.035: d.ellipse([x2-9,y2-9,x2+9,y2+9],fill=(206,150,150) if r.random()<.6 else (150,110,112)); return
        for s in (-1,1): br(x2,y2,a+s*r.uniform(.25,.6),l*r.uniform(.68,.82),w*.68)
    br(W*.5,H*.9,-np.pi/2,H*.2,22)
art('art_tree',(640,640),tree,(238,232,228))
def hills(seed,sun):
    def f(im,d,W,H):
        d.ellipse([W*sun-W*.11,H*.2,W*sun+W*.11,H*.2+W*.22],outline=(120,116,114),width=6)
        for k in range(6):
            n=noise(4,W,3,seed*10+k,1,12)[0]; y=H*(.42+.085*k)+(n-.5)*H*.34; g=214-26*k; d.polygon([(0,H)]+[(x,float(y[x])) for x in range(0,W,6)]+[(W,H)],fill=(g,g+1,g+4))
    return f
art('art_hills_a',(560,760),hills(1,.3),(248,247,245)); art('art_hills_b',(560,760),hills(2,.66),(248,247,245)); art('art_hills_c',(640,480),hills(3,.5),(246,244,240))
def bloom(k,dark):
    def f(im,d,W,H):
        c=W/2; n=[8,12,6][k]
        for ring in range(4,0,-1):
            for i in range(n): a=2*np.pi*(i+ring*.5)/n; g=[60,96,140,200][4-ring] if dark else 90+30*ring; leaf(d,c,c,a,W*.1*ring+30,W*.022*ring,(g,g,g+4))
    return f
for k in range(3): art(f'art_bloom_{k}',(480,480),bloom(k,True),(26,26,28))
def pebbles(im,d,W,H):
    r=np.random.default_rng(24)
    for k in range(5): d.rectangle([0,k*H/5,W,k*H/5+5],fill=(188,176,184))
    x=W*.12
    for k in range(7): w=W*r.uniform(.05,.1); h=w*r.uniform(.6,.9); y=H*.55+r.normal(0,H*.05); g=int(r.integers(110,185)); d.ellipse([x-w+8,y-h+12,x+w+8,y+h+12],fill=(176,164,172)); d.ellipse([x-w,y-h,x+w,y+h],fill=(g,g-6,g-12)); d.ellipse([x-w*.5,y-h*.7,x+w*.1,y-h*.25],fill=(min(255,g+26),g+20,g+14)); x+=W*.125
    d.line([(W*.1,H*.82),(W*.5,H*.76),(W*.9,H*.84)],fill=(128,100,80),width=16)
art('art_pebbles',(900,560),pebbles,(214,202,210))
def pegs(im,d,W,H):
    r=np.random.default_rng(25)
    for k in range(9): a=r.uniform(-1.1,1.1); x,y=W*r.uniform(.25,.75),H*r.uniform(.3,.7); L=W*.28; dx,dy=np.cos(a)*L/2,np.sin(a)*L/2; d.line([(x-dx+8,y-dy+12),(x+dx+8,y+dy+12)],fill=(150,158,166),width=44); d.line([(x-dx,y-dy),(x+dx,y+dy)],fill=(214,184,146),width=40); d.line([(x-dx,y-dy),(x+dx*.3,y+dy*.3)],fill=(150,112,76),width=10); d.ellipse([x+dx-28,y+dy-28,x+dx+28,y+dy+28],fill=(222,194,158))
art('art_pegs',(700,620),pegs,(184,196,206))
def strokes(im,d,W,H):
    r=np.random.default_rng(26)
    for k in range(40): y=H*(.12+.76*k/40)+r.normal(0,H*.01); x=W*r.uniform(.08,.25); x2=W*r.uniform(.7,.92); c=[(120,124,132),(176,168,160),(214,196,150),(206,176,30),(90,92,100)][r.choice(5,p=[.3,.35,.15,.06,.14])]; d.line([(x,y),((x+x2)/2,y+r.normal(0,H*.02)),(x2,y+r.normal(0,H*.015))],fill=c,width=int(r.integers(14,44)))
art('art_strokes',(820,820),strokes,(242,240,236))
# ---- skies (equirect, front = -y). Tree line and far roofs are only shapes.
def sky(name,top,hor,cloud,ground,tree,cl,W=4096,H=2048):
    """Clouds are drawn on a flat layer overhead and seen in perspective, so they shrink towards the horizon."""
    seed,cover=cl; lat=(.5-(np.arange(H)+.5)/H)*np.pi; lon=(np.arange(W)+.5)/W*2*np.pi; s=np.clip(np.sin(lat),0,1)[:,None]; t=s**.55; C=lerp(col(hor),col(top),t)*np.ones((H,W,1))
    N=2048; n=noise(N,N,3.1,seed,2,260)*.8+noise(N,N,2.2,seed+50,12,500)*.2; m=1/(s+.10); X=((np.cos(lon)[None]*np.cos(lat)[:,None]*m*300)%N).astype(int); Y=((np.sin(lon)[None]*np.cos(lat)[:,None]*m*300)%N).astype(int); v=n[Y,X]; lo=np.quantile(n,1-cover); k=np.clip((v-lo)/.16,0,1); k=k*k*(3-2*k)*np.clip(s/.10,0,1)*.88; sh=np.clip((v-lo)/.35,0,1)
    C=lerp(C,col(cloud)*(1-.10*sh)[...,None],k); d=noise(4,W,1.6,seed+9,3,900)[0]; d2=noise(4,W,1.0,seed+10,30,1500)[0]; e=np.radians(1.2+3.2*d+1.6*d2); g=(lat[:,None]<e[None])&(lat[:,None]>0); C=np.where(g[...,None],col(tree)*(.85+.3*noise(H,W,1.4,seed+11,20))[...,None],C)
    C=np.where((lat<=0)[:,None,None],lerp(col(hor)*.55+col(ground)*.45,col(ground),np.clip(-np.sin(lat)[:,None]*6,0,1))*np.ones((H,W,1)),C); save(name,C)
sky('sky_day',(104,152,212),(212,226,238),(248,249,250),(112,128,78),(92,106,78),(5,.34)); sky('sky_dusk',(28,42,84),(214,142,112),(120,100,124),(34,40,38),(24,28,34),(4,.22))
print(len(os.listdir(OUT)),'textures',sum(os.path.getsize(f'{OUT}/{f}') for f in os.listdir(OUT))//1024,'KB')
