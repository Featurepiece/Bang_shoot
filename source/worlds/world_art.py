"""v4.3 worlds, painted in code in the same dithered pixel style as the Stage 2 crystals:
nebula skies, planets, stage 1 mountains and city, stage 3 ribs and membrane, ground textures, foreground rocks, the armoured train.
python3 world_art.py -> world_art.json + preview"""
import numpy as np,io,base64,json,sys,os
from PIL import Image
from scipy import ndimage
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','stage2-build'))
R=np.random.default_rng(11);hx=lambda h:np.array([int(h[i:i+2],16) for i in(1,3,5)],float)
B4=np.array([[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]])/16+1/32
L=np.array([-.55,-.6,.58]);L/=np.linalg.norm(L)
def pal(v,cols,dith=1.0):
    r=np.array([hx(c) for c in cols]);k=np.clip(v,0,1)*(len(r)-1);lo=np.floor(k).astype(int);h,w=v.shape
    B=np.tile(B4,(h//4+1,w//4+1))[:h,:w];B=.5+(B-.5)*dith;return r[np.clip(lo+((k-lo)>B),0,len(r)-1)]
def fbm(h,w,oct,base,rng,px=True):
    """fractal noise, seamless left to right"""
    o=np.zeros((h,w));a=1;t=0
    for i in range(oct):
        gw=base*2**i;gh=max(2,int(round(gw*h/w)))+2;g=rng.random((gh,gw));y=np.linspace(0,gh-1.001,h);x=np.arange(w)/w*gw
        y0=y.astype(int);x0=x.astype(int);fy=y-y0;fx=x-x0;fy=(fy*fy*(3-2*fy))[:,None];fx=(fx*fx*(3-2*fx))[None];x1=(x0+1)%gw;x0%=gw;y1=np.minimum(y0+1,gh-1)
        o+=a*((g[y0][:,x0]*(1-fx)+g[y0][:,x1]*fx)*(1-fy)+(g[y1][:,x0]*(1-fx)+g[y1][:,x1]*fx)*fy);t+=a;a*=.5
    return o/t
def rgba(rgb,a):return Image.fromarray(np.dstack([rgb.clip(0,255),np.clip(a,0,1)*255]).astype(np.uint8),'RGBA')
def light(z,k=1.0):
    gy,gx=np.gradient(z);n=np.stack([-gx*k,-gy*k,np.ones_like(z)],2);n/=np.linalg.norm(n,axis=2,keepdims=True);return n@L
out={};prev=[]
def add(k,im,scale=2,q=86):
    b=io.BytesIO();im.save(b,'WEBP',quality=q,method=6,alpha_quality=90);out[k]={'uri':'data:image/webp;base64,'+base64.b64encode(b.getvalue()).decode(),'w':im.width/scale,'h':im.height/scale};prev.append((k,im))
# ---------- nebula skies: soft clouds over the sky gradient, 960 x 270 game pixels, loop sideways
def sky(cols,seed,dens=.5):
    r=np.random.default_rng(seed);h,w=270,960;wx=fbm(h,w,3,4,r);n=fbm(h,w,6,5,r);m=fbm(h,w,5,3,r)
    sh=((wx-.5)*90).astype(int);yy,xx=np.mgrid[0:h,0:w];n=n[(yy+sh)%h if False else np.clip(yy+sh,0,h-1),(xx+sh*2)%w]
    N=lambda q:np.interp(q,np.quantile(q,np.linspace(0,1,64)),np.linspace(0,1,64))   # spread evenly, so no sky is empty or blown out
    n=N(n);m=N(m);fil=np.clip(1-np.abs(n-.55)*7,0,1);v=np.clip((n-dens)*1.5,0,1)*(.25+.75*m)+fil*.22*m
    fall=np.interp(yy,[0,90,190,269],[.85,1,.6,.25]);v=ndimage.gaussian_filter(v*fall,.6)
    return rgba(pal(np.clip(v*.8+.02,0,.86),cols),np.clip(v*2.2,0,.9))
add('sky0',sky(['#1d0b3a','#3a1450','#6e2458','#b0405a','#f07850','#ffc27a'],3),1);add('sky1',sky(['#170a38','#341468','#5a24a0','#9040d0','#d070f0','#ffc0ff'],8,.47),1)
add('sky2',sky(['#04140a','#0c3016','#1a5020','#3a8026','#80c030','#d8ff70'],21,.5),1);add('sky3',sky(['#060c20','#0e1e44','#1a3c70','#2c6ca0','#60b0d0','#c0f0ff'],5,.47),1)
# ---------- planets: 3D sphere, banded or cratered, lit from upper left, with atmosphere (and a ring in two halves)
def planet(cols,seed,kind,ring=None,S=300,r=100):
    g=np.random.default_rng(seed);y,x=np.mgrid[0:S,0:S];c=S/2;X=(x+.5-c)/r;Y=(y+.5-c)/r;d2=X*X+Y*Y;ins=d2<1;Z=np.sqrt(np.clip(1-d2,0,1))
    t=.35;u=X*np.cos(t)+Y*np.sin(t);v=-X*np.sin(t)+Y*np.cos(t);lon=np.arctan2(u,Z+1e-6);lat=np.arcsin(np.clip(v,-1,1))
    n=fbm(256,512,6,6,g);n2=fbm(256,512,5,14,g);sx=lambda a,lo_,la_:ndimage.map_coordinates(a,[np.clip((la_/np.pi+.5)*255,0,255),((lo_/(2*np.pi)+.5)*512)%511],order=1)
    if kind=='gas':
        w=sx(n,lon,lat);tex=.5+.34*np.sin(lat*11+w*7)+.22*(sx(n2,lon*1.0,lat)-.5)*2
        sp=np.exp(-(((lon+.25)/.24)**2+((lat-.36)/.1)**2)*1.5);tex=tex*(1-sp)+.95*sp
    else:
        z=sx(n,lon,lat)*1.0;
        for _ in range(26):
            a=g.uniform(-1.2,1.2);b=g.uniform(-1.1,1.1);q=g.uniform(.05,.26);D=np.sqrt(((lon-a)*np.cos(lat))**2+(lat-b)**2)/q;z+=np.where(D<1,-(1-D**2)*.16,0)+np.exp(-((D-1)/.16)**2)*.1
        gy,gx=np.gradient(z);tex=.42+(z-.5)*.9+(-gx-gy)*5.5*(1 if kind=='rock' else .6)
        if kind=='lava':lv=1-np.abs(n2.mean()-sx(n2,lon,lat))*16;tex=tex*.55+np.clip(lv,0,1)**2*.75
    lam=np.clip(X*L[0]+Y*L[1]+Z*L[2],0,1);lit=np.clip(lam*1.25,0,1)**.85;val=tex*lit*.95+.03
    if kind=='lava':val=np.maximum(val,np.clip(1-np.abs(n2.mean()-sx(n2,lon,lat))*16,0,1)**2*.5)
    val+=np.clip(1-Z,0,1)**3*.35*lit;a=ndimage.gaussian_filter(ins.astype(float),.7);rgb=pal(val,cols)
    halo=np.exp(-np.clip(np.sqrt(d2)-1,0,9)*13)*np.clip(.25+lam*0+(-(X*L[0]*-1+Y*L[1]*-1)*-.0),0,1)*np.clip(.55-(X*.6+Y*.6)*.5,0,1)
    base=np.where(ins[:,:,None],rgb,hx(cols[-2])[None,None]);al=np.where(ins,1,halo*.55);
    if ring:
        ry=(-X*np.sin(-.32)+Y*np.cos(-.32))/.26;rx=X*np.cos(-.32)+Y*np.sin(-.32);rr=np.sqrt(rx*rx+ry*ry);on=(rr>1.18)&(rr<1.62);front=ry>0
        band=.45+.4*np.sin(rr*46)+.2*np.sin(rr*101);rc=pal(np.clip(band*.75,0,1),ring);ra=np.where(on,np.clip(band+.15,0,.9),0)*np.where((np.abs(rx)<.95)&(~front),0,1);shade=np.where((rx>.15)&(~front)&(rr<1.5),.35,1)
        m=on&(front|~ins);base=np.where(m[:,:,None],base*(1-ra[:,:,None])*(al[:,:,None])+rc*ra[:,:,None]*shade[:,:,None]+base*0,base);al=np.where(m,np.maximum(al*(ins),ra),al)
    return rgba(base,al)
add('pl0',planet(['#1a0818','#4a1430','#8c2c3c','#d05c3c','#f4985a','#ffd49a','#fff4dc'],4,'gas',['#3a1830','#8a4a50','#e0a070','#ffe0b0']),2,90)
add('pl1',planet(['#120828','#2c1458','#50309a','#8060d0','#b49cf4','#e4d8ff','#ffffff'],9,'gas',['#2a1850','#6a48b0','#c8a8ff','#ffffff']),2,90)
add('pl2',planet(['#040e04','#12300c','#2c5c14','#5c9020','#a0c838','#e0f480','#fcffd8'],14,'rock'),2,90);add('pl3',planet(['#060a14','#141e34','#2a3c5c','#4c688c','#84a4c0','#c0d8e8','#ffffff'],23,'rock'),2,90)
add('pl4',planet(['#120604','#30100a','#5c2010','#a03c14','#f07018','#ffc040','#fff0b0'],31,'lava'),2,90)
# ---------- terrain helpers: a skyline whose height field is lit like rock
def mountains(cols,seed,H,base,amp,rough,W=1920,snow=None):
    g=np.random.default_rng(seed);prof=np.zeros(W)
    for k,a in ((5,1),(8,.8),(13,.55),(21,.34),(37,.2),(66,.1)):
        ph=g.uniform(0,6.28);prof+=(1-np.abs(np.sin(np.pi*k*np.arange(W)/W+ph)))**1.3*a
    prof=(prof-prof.min())/(prof.max()-prof.min());top=H-base-prof*amp;y,x=np.mgrid[0:H,0:W];dep=y-top[None]
    n=fbm(H,W,6,14,g);# ridges run down from each peak
    run=ndimage.gaussian_filter1d(np.gradient(prof),3,mode='wrap')[None]*amp*1.0;z=n*26;gx=(np.roll(z,-2,1)-np.roll(z,2,1))/4;gy=np.gradient(z,axis=0)
    v=.40+run*.16-gx*.17-gy*.12;v*=np.clip(1.05-dep/(amp+base)*.85,.12,1);v+=np.exp(-dep/3)*.22*(run>-.4)
    return rgba(pal(np.clip(v,0,1),cols),(dep>=0).astype(float))
add('mtn0',mountains(['#12061f','#1f0b34','#341050','#54195f','#86295f','#c64c56','#f58a58'],41,190,22,92,3),2,84)
# ---------- stage 1 city: towers with lit faces, antennae and pixel windows
def far(x):return 62+20*np.sin(6.28319*2*x/960+1.3)+10*np.sin(6.28319*5*x/960+4.1)+5*np.sin(6.28319*11*x/960+2.7)+2*np.sin(6.28319*23*x/960+5.6)
def city(W=1920,H0=540):
    a=np.zeros((H0,W));rgb=np.zeros((H0,W,3));g=np.random.default_rng(17)
    for layer,(c0,c1,edge,hmin,hmax,gap) in enumerate([('#1c0a30','#2a1044','#4a1c60',30,120,.9),('#120620','#20093a','#7a2e6a',20,86,1.5)]):
        x=0
        while x<W-6:
            w=int(g.integers(14,40));w=min(w,W-x);h=int(g.integers(hmin,hmax));st=g.random();H=int(H0-2*min(far(x/2),far((x+w)/2))+8);y0=H-h
            def box(X0,Y0,X1,Y1):
                X1=min(X1,W);wd=X1-X0
                if wd<2:return
                rgb[Y0:H,X0:X1]=hx(c0);rgb[Y0:H,X0:X0+max(2,wd//3)]=hx(c1);rgb[Y0:H,X0:X0+1]=hx(edge);rgb[Y0:Y0+2,X0:X1]=hx(edge)*1.15;a[Y0:H,X0:X1]=1
                for wy in range(Y0+6,H-4,5):
                    lit=g.random()<.75
                    for wx in range(X0+3,X1-3,4):
                        if lit and g.random()<.42:
                            q=g.random();rgb[wy:wy+2,wx:wx+2]=hx('#ffd24a' if q<.6 else '#ff9a5a' if q<.8 else '#7ff3ff')*(.55 if layer==0 else .95)
            box(x,y0,x+w,H)
            if st<.35:box(x+w//4,max(4,y0-int(g.integers(8,22))),x+w-w//4,H)
            if st>.55:
                ax=x+w//2;ah=int(g.integers(10,26));t=max(0,y0-ah);rgb[t:y0,ax:ax+1]=hx(edge);a[t:y0,ax:ax+1]=1;rgb[t:t+2,ax-1:ax+2]=hx('#ff3d6e');a[t:t+2,ax-1:ax+2]=1
            x+=int(w*(1+g.random()*gap*.6))
    return rgba(rgb,a)
add('city0',city(),2,90)
# ---------- stage 3: ribs like the inside of a chest, and a wet cell wall behind them
def tube(z,X,Y,pts,rad):
    """height field of a bent tube through points, tapering"""
    best=np.full(X.shape,-1.)
    for i in range(len(pts)-1):
        (x0,y0),(x1,y1)=pts[i],pts[i+1];r0=rad(i/(len(pts)-1));r1=rad((i+1)/(len(pts)-1));bx=[int(max(0,min(x0,x1)-r0-3)),int(min(X.shape[1],max(x0,x1)+r0+3))];by=[int(max(0,min(y0,y1)-r0-3)),int(min(X.shape[0],max(y0,y1)+r0+3))]
        if bx[1]<=bx[0] or by[1]<=by[0]:continue
        XX=X[by[0]:by[1],bx[0]:bx[1]];YY=Y[by[0]:by[1],bx[0]:bx[1]];dx,dy=x1-x0,y1-y0;t=np.clip(((XX-x0)*dx+(YY-y0)*dy)/(dx*dx+dy*dy+1e-9),0,1);d=np.hypot(XX-x0-dx*t,YY-y0-dy*t);r=r0+(r1-r0)*t;h=np.where(d<r,np.sqrt(np.clip(r*r-d*d,0,None))+.01,-1)
        sub=z[by[0]:by[1],bx[0]:bx[1]];np.maximum(sub,h,out=sub)
def hive(W=1920,H=540):
    g=np.random.default_rng(77);y,x=np.mgrid[0:H,0:W].astype(float);rgb=np.zeros((H,W,3));al=np.zeros((H,W))
    for lay,(n,rr,cols,op) in enumerate([(9,15,['#020a03','#06180a','#0c2a10','#164018','#2a6022','#5a9030'],1),(7,22,['#030c04','#0a220c','#143c14','#24601c','#4a9028','#9ad848','#e8ffa8'],1)]):
        for i in range(n):
            z=np.full((H,W),-1.);cx=(i+.5+(lay*.5))/n*W+g.uniform(-30,30);sp=g.uniform(70,110);hh=g.uniform(150,215) if lay else g.uniform(190,250);rr2=rr*g.uniform(.8,1.15)
            for wrap in(-W,0,W):
                c=cx+wrap
                if c<-300 or c>W+300:continue
                for sgn,bot in((1,True),(1,False)):
                    P=[]
                    for q in range(15):
                        t=q/14;px=c-sp*.5+np.sin(t*np.pi*.62)*sp*1.35;py=(H+6-hh*np.sin(t*np.pi*.5)**.9 ) if bot else (-6+hh*.62*np.sin(t*np.pi*.5)**.9);P.append((px,py))
                    tube(z,x,y,P,lambda t,r=rr2:r*(1-t*.86))
            m=z>0;v=np.clip(light(np.where(m,z,0),.95),0,1);no=fbm(H,W,4,40,g) if i%4==0 else no
            v=.10+.62*v**1.4+.5*np.clip(v-.8,0,1)*2+(no-.5)*.22;seg=np.sin(np.hypot(x-cx,y-H/2)*.24);v-=np.where(seg>.86,.13,0);fade=np.clip(np.where(y>H/2,1.25-(H-y)/330,1.25-y/230),.45,1) if lay==0 else 1
            c=pal(np.clip(v*fade,0,1),cols);rim=ndimage.binary_dilation(m,iterations=2)&~m;rgb[rim]=(1,6,2);al[rim]=1;rgb[m]=c[m];al[m]=op
    return rgba(rgb,al)
add('ribs2',hive(),2,82)
def membrane(W=960,H=270):
    from scipy.spatial import cKDTree
    g=np.random.default_rng(5);n=70;p=np.c_[g.random(n)*W,g.random(n)*H];T=np.concatenate([p+[a,0] for a in(-W,0,W)]);y,x=np.mgrid[0:H,0:W];d,i=cKDTree(T).query(np.c_[x.ravel(),y.ravel()],k=2);d1=d[:,0].reshape(H,W);e=(d[:,1]-d[:,0]).reshape(H,W)
    r=np.clip(e/16,0,1);z=np.sqrt(r)*13;v=np.clip(light(z,.8),0,1);nuc=np.exp(-(d1/7)**2)*((i[:,0]%n%3==0).reshape(H,W));vein=np.clip(1-np.abs(fbm(H,W,5,8,g)-.5)*26,0,1)
    v=.06+.34*v*r+.5*nuc+vein*.16;return rgba(pal(np.clip(v,0,1),['#020a04','#06180a','#0b2a0f','#174416','#33701e','#70b030','#d0ff70']),np.full((H,W),.95))
add('memb2',membrane(),1,84)
# ---------- ground textures for the ridges (stage 5: plates and rubble)
import crystal_art as CA
def metal(S=256):
    g=np.random.default_rng(3);z=np.zeros((S,S));v=np.full((S,S),.36);
    for (x0,y0,w,h) in [(0,0,96,64),(96,0,64,40),(160,0,96,88),(0,64,64,80),(64,64,96,56),(96,40,64,24),(160,88,96,56),(64,120,96,72),(0,144,64,112),(160,144,48,112),(208,144,48,56),(208,200,48,56),(64,192,96,64)]:
        t=g.uniform(.26,.44);v[y0:y0+h,x0:x0+w]=t;v[y0:y0+2,x0:x0+w]=t+.2;v[y0:y0+h,x0:x0+2]=t+.14;v[y0+h-2:y0+h,x0:x0+w]=.05;v[y0:y0+h,x0+w-2:x0+w]=.08
        for rx in(x0+6,x0+w-9):
            for ry in(y0+6,y0+h-9):v[ry:ry+3,rx:rx+3]=.12;v[ry:ry+2,rx:rx+2]=.62
        if g.random()<.35 and w>60:
            for k in range(4):v[y0+h//2-9+k*5:y0+h//2-7+k*5,x0+16:x0+w-16]=.06
    v+=(fbm(S,S,5,6,g)-.5)*.34;return Image.fromarray(pal(np.clip(v*.8,0,1),['#080504','#140c0a','#241612','#3a241a','#583624','#84522f','#c08048']).astype(np.uint8),'RGB')
add('gtex4',metal(),2,82)
# ---------- foreground boulders, blurred slightly: they pass close to the camera
for k in range(3):
    a,m=CA.polygem(150,104,int(R.integers(6,9)),'rock',R,table=.5,rot=R.random()*3,jag=.32,gloss=.4);add(f'rock{k}',CA.finish(a*.55,m,(5,2,10)),2,84)
# ---------- the armoured train (stage 5 set piece). Wagons are 168 px (84 game px) long, drawn from plates, ribs, rivets and hazard stripes
IR=['#07060a','#14131a','#25242e','#3b3a46','#5a5a66','#868690','#b8bcc4','#eef2f6'];RU=['#0c0504','#26100a','#4a2012','#7a3818','#b05c20','#e08c30','#ffc868']
def wagon(kind,W=168,H=104):
    g=np.random.default_rng({'gun':1,'tank':2,'pod':3,'crew':4,'loco':5}[kind]);v=np.zeros((H,W));m=np.zeros((H,W),bool);col=np.zeros((H,W),int);y,x=np.mgrid[0:H,0:W]
    def plate(x0,y0,x1,y1,t,c=0,bev=2,riv=True):
        x0,y0,x1,y1=map(int,(x0,y0,x1,y1));v[y0:y1,x0:x1]=t+np.linspace(.07,-.10,y1-y0)[:,None];v[y0:y0+bev,x0:x1]=t+.3;v[y0:y1,x0:x0+bev]=t+.18;v[y1-bev:y1,x0:x1]=.08;v[y0:y1,x1-bev:x1]=.12;m[y0:y1,x0:x1]=True;col[y0:y1,x0:x1]=c
        if riv:
            for rx in range(x0+6,x1-5,12):
                for ry in(y0+5,y1-7):
                    if y1-y0>16:v[ry:ry+3,rx:rx+3]=.1;v[ry:ry+2,rx:rx+2]=t+.38
    def disc(cx,cy,r,t,c=0,dome=True):
        d=np.hypot(x-cx,y-cy)/r;q=d<1;z=np.sqrt(np.clip(1-d*d,0,1));l=(-(x-cx)/r*.5-(y-cy)/r*.62+z*.6) if dome else .55-d*.2;v[q]=np.clip(t*.3+l*.62,0.04,1)[q] if dome else (t+(d<.35)*.2-((d>.8)*.2))[q];m[q]=True;col[q]=c
    def hazard(x0,y0,x1,y1):
        q=np.zeros_like(m);q[y0:y1,x0:x1]=True;s_=((x+y)//8)%2==0;v[q]=np.where(s_,.72,.12)[q];col[q]=1;m[q]=True
    def glow_(x0,y0,x1,y1):v[y0:y1,x0:x1]=.95;col[y0:y1,x0:x1]=1;v[y0:y0+1,x0:x1]=.6
    # underframe, bogies
    plate(4,76,W-4,86,.3,riv=False);hazard(6,78,W-6,83)
    for cx in(28,50,W-50,W-28):disc(cx,91,11,.35);disc(cx,91,5,.75)
    if kind=='gun':
        plate(6,44,W-6,76,.36);plate(22,34,W-34,46,.44);disc(70,34,22,.6);plate(48,34,96,40,.5,riv=False)
        for k in range(4):plate(112+k*11,50,120+k*11,70,.2,riv=False,bev=1)
        glow_(14,56,22,62);glow_(30,56,38,62)
    if kind=='tank':
        q=(y>22)&(y<74)&(x>8)&(x<W-8);u=(y-22)/52;l=np.clip(1.05-np.abs(u-.27)*2.1,.06,1);ex=np.minimum(x-8,W-8-x);q&=~((ex<12)&(np.abs(y-48)>26-(12-ex)**2*.0-np.sqrt(np.clip(144-(12-ex)**2,0,None))*0-14+ex*1.2));v[q]=l[q]*.9;col[q]=1;m[q]=True
        for bx in(30,64,98,132):v[24:73,bx:bx+4]*=.55;col[24:73,bx:bx+4]=0
        plate(70,14,98,24,.5,riv=False);hazard(44,42,60,58);v[45:55,104:126]=np.where(((x-104)//4+(y-45)//5)%2==0,.95,.2)[45:55,104:126]
    if kind=='pod':
        plate(6,50,W-6,76,.34);plate(16,14,W-22,52,.38)
        for r in range(2):
            for c in range(6):disc(32+c*20,25+r*17,7,.2,dome=False);disc(32+c*20,25+r*17,4,.9,1,dome=False)
    if kind=='crew':
        plate(6,24,W-6,76,.36);plate(12,16,W-12,26,.46)
        for k in range(6):glow_(18+k*23,36,32+k*23,46)
        plate(66,50,100,76,.26);hazard(66,50,100,55)
    if kind=='loco':
        plate(4,40,W-4,76,.38);plate(20,20,W-50,42,.44);plate(W-52,8,W-6,42,.40);glow_(W-46,14,W-14,26)
        for k in range(5):plate(28+k*16,26,38+k*16,38,.16,riv=False,bev=1)
        disc(24,56,15,.5);disc(24,56,8,.95,1);hazard(44,62,W-10,72)
    v+=(fbm(H,W,5,9,g)-.5)*.26;rust=(fbm(H,W,5,7,g)>.62)&(col==0);c=pal(np.clip(v,0,1),IR);c2=pal(np.clip(v,0,1),RU);rgb=np.where(((col==1)|rust)[:,:,None],c2,c)
    im=CA.finish(rgb,m,(6,3,4));return im.transpose(Image.FLIP_LEFT_RIGHT) if kind=='loco' else im
for k in('gun','tank','pod','crew','loco'):add('tr_'+k,wagon(k),2,92)
def barrel():
    H,W=16,72;y,x=np.mgrid[0:H,0:W];h=np.where(x<12,8,np.where(x>58,7,4.6));d=np.abs(y-7.5)/h;m=d<1;v=np.clip(.95-np.abs((y-7.5)/h+.35)*.8,.08,1);v[:,10:12]=.1;v[:,30:32]*=.6;return CA.finish(pal(v,IR),m,(6,3,4))
add('tr_barrel',barrel(),2,92)
if __name__=='__main__':
    json.dump(out,open('world_art.json','w'));print({k:len(v['uri'])//1000 for k,v in out.items()},sum(len(v['uri']) for v in out.values())//1000,'KB')
    P=Image.new('RGB',(1940,2300),(30,30,50));x=y=rh=0
    for k,im in prev:
        if im.width>1000:im=im.resize((im.width//2,im.height//2))
        if x+im.width>1930:x=0;y+=rh+6;rh=0
        P.paste(im,(x,y),im if im.mode=='RGBA' else None);x+=im.width+8;rh=max(rh,im.height)
    P.crop((0,0,1940,min(2300,y+rh))).save('/home/claude/lab/shots/world.png')
