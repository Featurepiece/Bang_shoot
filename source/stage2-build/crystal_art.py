"""Stage 2 graphics, made in code: crystals rendered as real faceted solids (each facet is a plane, the
height is the lowest plane, the light comes from the facet's normal), coloured through a small palette
with a dark outline so they sit with the painted sprites. Also the three tunnel wall textures.
Run: python3 crystal_art.py  ->  crystal_art.json (data URIs) and preview.png"""
import numpy as np,io,base64,json
from PIL import Image
from scipy import ndimage
from scipy.spatial import cKDTree
R=np.random.default_rng(7)
RAMPS={'violet':['#12051f','#2a0d4a','#4a1a7c','#7430b4','#a558e0','#d596ff','#f6dcff','#ffffff'],
 'pink':['#1c0420','#4a0c4c','#861a7e','#c42cae','#f04fd0','#ff8fe4','#ffd2f4','#ffffff'],
 'deep':['#0a0314','#170829','#281044','#3b1a61','#54297f','#7440a3','#a06fd0','#d8b8ff'],
 'gold':['#2a0a06','#6a1a10','#b23a14','#f0701c','#ffa93c','#ffd97a','#fff3c4','#ffffff'],
 'rock':['#0d0716','#1a0f28','#29183a','#3a234e','#4e3164','#6b4680','#91669f','#c79ac4'],
 'hive':['#030c04','#08190a','#0f2a10','#1a4018','#2a5c20','#43822a','#77b53c','#c4f070']}
def ramp(n):return np.array([[int(h[i:i+2],16) for i in (1,3,5)] for h in RAMPS[n]],float)
L=np.array([-0.5,-0.68,0.54]);L/=np.linalg.norm(L)
def shade(z,idx,normals,mask,col,rng,grain=.05,gloss=1.0):
    n=normals[idx];lam=(n@L);v=0.16+0.62*np.clip(lam,0,1)**1.1
    v+=0.32*gloss*np.clip(lam,0,1)**14
    # seams between facets catch the light
    e=(idx!=np.roll(idx,1,0))|(idx!=np.roll(idx,1,1));v=np.where(e&mask,v+0.2,v)
    v+=(rng.random(z.shape)-.5)*grain
    r=ramp(col);k=np.clip(v*(len(r)-1),0,len(r)-1);lo=np.floor(k).astype(int)
    # ordered dither between palette steps, like hand-made pixel art
    b=np.array([[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]])/16+1/32
    B=np.tile(b,(z.shape[0]//4+1,z.shape[1]//4+1))[:z.shape[0],:z.shape[1]]
    q=np.clip(lo+((k-lo)>B),0,len(r)-1);return r[q]
def finish(rgb,mask,outline=(12,3,22)):
    o=ndimage.binary_dilation(mask,iterations=1)&~mask;out=np.zeros(mask.shape+(4,),np.uint8)
    out[mask,:3]=rgb[mask].clip(0,255);out[mask,3]=255;out[o,:3]=outline;out[o,3]=255;return Image.fromarray(out,'RGBA')
def gem(w,h,planes,col,rng,gloss=1.0):
    """planes: (a,b,c) height c-a*x-b*y over x,y in [-1,1]; solid where the lowest plane is above 0"""
    y,x=np.mgrid[0:h,0:w];x=(x+.5)/w*2-1;y=(y+.5)/h*2-1;P=np.array(planes,float)
    z=P[:,2,None,None]-P[:,0,None,None]*x-P[:,1,None,None]*y;idx=z.argmin(0);zz=z.min(0);mask=zz>0
    N=np.stack([P[:,0],P[:,1],np.full(len(P),0.8)],1);N/=np.linalg.norm(N,axis=1,keepdims=True)
    return shade(zz,idx,N,mask,col,rng,gloss=gloss),mask
def prism(w,h,col,rng,tip=.36,lean=0.):
    """an upright crystal column with a pointed tip"""
    s=rng.uniform(-.25,.25)
    pl=[(1.25,0,1.0),(-1.25,0,1.0),(.35+s,0,.62),(-.45+s,0,.62),(.9,-1/tip*.55,1/tip*.55*.98),(-.9,-1/tip*.55,1/tip*.55*.98),(.1,-1/tip*.45,1/tip*.45*.93)]
    a,m=gem(w,h,pl,col,rng);return a,m
def paste(dst,mask,a,m,x,y,ang=0):
    im=Image.fromarray(np.dstack([a.clip(0,255),m*255]).astype(np.uint8),'RGBA')
    if ang:im=im.rotate(ang,Image.NEAREST,expand=True)
    o=np.asarray(im);om=o[:,:,3]>128;ring=ndimage.binary_dilation(np.pad(om,1),iterations=1);o=np.pad(o,((1,1),(1,1),(0,0)))
    om=np.pad(om,1);H,W=mask.shape
    for (yy,xx) in zip(*np.where(ring)):
        Y=int(y)+yy;X=int(x)+xx
        if 0<=Y<H and 0<=X<W:dst[Y,X]=o[yy,xx,:3] if om[yy,xx] else (12,3,22);mask[Y,X]=True
def cluster(W,H,n,col,rng,col2=None):
    d=np.zeros((H,W,3));m=np.zeros((H,W),bool)
    it=[]
    for i in range(n):
        u=(i+.5)/n*2-1+rng.uniform(-.12,.12);h=H*(1-abs(u)*.62)*rng.uniform(.72,.98);it.append((h,u))
    it.sort(key=lambda t:-t[0])
    for k,(h,u) in enumerate(it):
        w=max(9,int(h*rng.uniform(.2,.3)));a,mm=prism(w,int(h),col2 if col2 and rng.random()<.3 else col,rng,tip=rng.uniform(.28,.45))
        ang=-u*26+rng.uniform(-5,5);im_w=int(w*abs(np.cos(np.radians(ang)))+h*abs(np.sin(np.radians(ang))))
        base=W/2+u*W*.2;cx=base+u*h*.2;paste(d,m,a,mm,cx-im_w/2,H-h*abs(np.cos(np.radians(ang)))-2,ang)
    return finish(d,m)
def polygem(w,h,sides,col,rng,table=.45,rot=0,jag=.12,gloss=1.1):
    """a cut stone seen from the front: ring of facets round a flat table"""
    pl=[(0,0,table)]
    for i in range(sides):
        t=rot+i*2*np.pi/sides;k=1/(1-rng.uniform(0,jag));pl.append((np.cos(t)*k,np.sin(t)*k,.97))
        t+=np.pi/sides;pl.append((np.cos(t)*.62,np.sin(t)*.62,.74))
    return gem(w,h,pl,col,rng,gloss=gloss)
def uri(im,q=90):
    b=io.BytesIO();im.save(b,'WEBP',quality=q,method=6);return 'data:image/webp;base64,'+base64.b64encode(b.getvalue()).decode()
def cells(S,n,col,rng,kind):
    """seamless wall texture: facets (crystal), broken slabs (rock) or swollen cells (hive)"""
    p=rng.random((n,2))*S
    for _ in range(2):   # even the cells out
        yy,xx=np.mgrid[0:S:4,0:S:4];g=np.stack([xx.ravel(),yy.ravel()],1)
        T=np.concatenate([p+[a,b] for a in(-S,0,S) for b in(-S,0,S)]);i=cKDTree(T).query(g)[1];off=T[i]-p[i%n]
        p=np.array([(g[i%n==k]-off[i%n==k]).mean(0) if (i%n==k).any() else p[k] for k in range(n)])%S
    T=np.concatenate([p+[a,b] for a in(-S,0,S) for b in(-S,0,S)]);y,x=np.mgrid[0:S,0:S]
    sc=np.array([1,1.35 if kind=='rock' else 1]);q=np.stack([x.ravel(),y.ravel()],1)
    d,i=cKDTree(T).query(q,k=2);cell=(i[:,0]%n).reshape(S,S);d1=d[:,0].reshape(S,S);d2=d[:,1].reshape(S,S);edge=d2-d1
    c=T[i[:,0]].reshape(S,S,2);dx=x-c[:,:,0];dy=y-c[:,:,1]
    if kind=='hive':
        r=np.clip(edge/11,0,1);nz=.35+.65*r;nx=dx/14*(1-r*.4);ny=dy/14*(1-r*.4);N=np.stack([nx,ny,nz],2);N/=np.linalg.norm(N,axis=2,keepdims=True)
        lam=np.clip(N@L,0,1);v=.06+.5*lam*r+.5*lam**16;v[edge<1.6]=0
    else:
        k=4 if kind=='crystal' else 3;ph=rng.random(n)*6.28;a=(np.arctan2(dy,dx)+ph[cell])%(2*np.pi);sec=np.floor(a/(2*np.pi)*k)
        mid=(sec+.5)*2*np.pi/k-ph[cell];t=.85 if kind=='crystal' else .5;N=np.stack([np.cos(mid)*t,np.sin(mid)*t,np.ones_like(mid)*.8],2);N/=np.linalg.norm(N,axis=2,keepdims=True)
        lam=np.clip(N@L,0,1);v=.05+(.5 if kind=='crystal' else .42)*lam+rng.random(n)[cell]*.1
        if kind=='crystal':
            v+=.35*lam**10;s2=np.floor(((a+.02)%(2*np.pi))/(2*np.pi)*k);v[(s2!=sec)&(d1>2)]+=.16
        else:v+=(ndimage.gaussian_filter(rng.random((S,S)),1.2,mode='wrap')-.5)*.5
        v[edge<1.5]=0;v[(edge>=1.5)&(edge<3)]+=.06
    v*=.62   # walls stay darker than anything you have to dodge
    r=ramp(col);kk=np.clip(v*(len(r)-1),0,len(r)-1);lo=np.floor(kk).astype(int)
    b=np.array([[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]])/16+1/32;B=np.tile(b,(S//4,S//4));return Image.fromarray(r[np.clip(lo+((kk-lo)>B),0,len(r)-1)].astype(np.uint8),'RGB')
def build():
    global R
    out={};prev=[]
    def add(k,im,scale,q=90):out[k]={'uri':uri(im,q),'w':im.width/scale,'h':im.height/scale};prev.append((k,im))
    # scenery clusters: far (dim) and near (rich)
    for i,(w,h,n) in enumerate([(70,96,5),(96,70,6),(60,120,4),(110,100,7)]):add(f'far{i}',cluster(w,h,n,'deep',R),2)
    for i,(w,h,n) in enumerate([(84,76,5),(110,60,6),(64,92,4)]):add(f'near{i}',cluster(w,h,n,'violet',R,'pink'),2)
    # wall blocks: ordinary, and the glowing weak kind
    for k,c in(('blk0','violet'),('blk1','violet'),('blk2','violet'),('weak','pink')):
        a,m=polygem(76,74,int(R.integers(5,8)),c,R,table=.5,rot=R.random()*3,jag=.1);m2=np.pad(m,1);add(k,finish(np.pad(a,((1,1),(1,1),(0,0))),m2),2.6)
    # mirror: a tall thin cut plate
    a,m=polygem(64,116,6,'violet',R,table=.6,rot=.5,jag=.06,gloss=1.6);add('mirror',finish(np.pad(a,((1,1),(1,1),(0,0))),np.pad(m,1)),2.6)
    # the Kaleidoscope: a big stone ringed with eight points, a pink heart in the middle
    S=230;d=np.zeros((S,S,3));mm=np.zeros((S,S),bool)
    for i in range(8):
        ang=i*45;h=82 if i%2==0 else 62;a,m=prism(34 if i%2==0 else 26,h,'violet' if i%2==0 else 'deep',R,tip=.4)
        t=np.radians(ang);r=66+(h-62)/2;im=Image.fromarray(np.zeros((1,1)),'F').rotate(0)
        iw=34*abs(np.cos(t))+h*abs(np.sin(t));ih=h*abs(np.cos(t))+34*abs(np.sin(t))
        if i%2:iw=26*abs(np.cos(t))+h*abs(np.sin(t));ih=h*abs(np.cos(t))+26*abs(np.sin(t))
        paste(d,mm,a,m,S/2-np.sin(t)*r-iw/2-1,S/2-np.cos(t)*r-ih/2-1,ang)
    a,m=polygem(136,136,8,'violet',R,table=.62,rot=.2,jag=.02);paste(d,mm,a,m,S/2-69,S/2-69)
    a,m=polygem(66,66,6,'pink',R,table=.45,rot=.5,jag=.02,gloss=1.8);paste(d,mm,a,m,S/2-34,S/2-34)
    add('kal',finish(d,mm),2.6,92)
    add('tex0',cells(256,34,'rock',R,'rock'),2,80);add('tex1',cells(256,42,'deep',R,'crystal'),2,80);add('tex2',cells(256,46,'hive',R,'hive'),2,80)
    json.dump(out,open('crystal_art.json','w'));print({k:len(v['uri'])for k,v in out.items()},sum(len(v['uri'])for v in out.values()))
    P=Image.new('RGB',(1300,760),(40,20,70));x=y=0;rh=0
    for k,im in prev:
        if x+im.width>1290:x=0;y+=rh+6;rh=0
        P.paste(im,(x,y),im if im.mode=='RGBA' else None);x+=im.width+8;rh=max(rh,im.height)
    P.save('/home/claude/lab/shots/art.png')
if __name__=='__main__':build()
