"""Rebuild every picture embedded in test.html from the original files in source/art.
Each embedded picture is matched to its original (SIFT features + affine fit), the original is re-sampled at up to
2x the old size, the cut-out edge is kept from the old picture, and any part that was retouched is kept too.
Usage: python3 hd_art.py in.html out.html"""
import re,base64,io,sys,glob,os,json
import numpy as np,cv2
from PIL import Image
D=os.path.dirname(os.path.abspath(__file__));src,dst=sys.argv[1:3]
SKIP=['Player ship','Drone (round','Swarm (small','Gunner','Heavy','Lancer','Mine-layer','Splitter','Mine.jpg','Dart (wasp)','Shield bearer','Serpent head (green','Drone wingman','Missile','Cloaker','Carrier pod','Shard spinner','Prism turret','Spitter','Egg cluster','Rivet','Spark swarmer','Smelter','Shield loader','Mine dropper']   # already sharper than the screen
s=open(src).read();S=cv2.SIFT_create(4000);O={}
for f in sorted(glob.glob(D+'/art/**/*.jp*g',recursive=True)+glob.glob(D+'/art/*.jp*g')):
    if '/unused/' in f:continue
    im=cv2.imread(f);k,d=S.detectAndCompute(cv2.cvtColor(im,cv2.COLOR_BGR2GRAY),None);O[f[len(D)+5:]]=(im,k,d)
print(len(O),'originals');M=cv2.BFMatcher();log=[];cache={}
def redo(uri):
    b=base64.b64decode(uri);im=Image.open(io.BytesIO(b));w,h=im.size;E=np.asarray(im.convert('RGBA'));A=E[:,:,3];rgb=E[:,:,:3][:,:,::-1].copy()
    if w*h<5000:return None,(w,h,'small')
    if w>=1000:return None,(w,h,'full size already')
    up=1 if w>=900 else 2;g=cv2.cvtColor(rgb,cv2.COLOR_BGR2GRAY);g=np.where(A>128,g,0).astype(np.uint8);big=cv2.resize(g,None,fx=2,fy=2,interpolation=cv2.INTER_CUBIC) if w<700 else g;bs=2 if w<700 else 1
    k,d=S.detectAndCompute(big,(cv2.resize((A>128).astype(np.uint8)*255,(big.shape[1],big.shape[0]))));
    if d is None or len(k)<12:return None,(w,h,'few features')
    best=(0,)
    for n,(im0,k0,d0) in O.items():
        m=[a for a,c in M.knnMatch(d,d0,k=2) if a.distance<.72*c.distance]
        if len(m)<10:continue
        a=np.float32([k[x.queryIdx].pt for x in m])/bs;c=np.float32([k0[x.trainIdx].pt for x in m]);T,inl=cv2.estimateAffine2D(c,a,ransacReprojThreshold=1.2)
        if T is not None and inl.sum()>best[0]:best=(int(inl.sum()),n,T)
    if best[0]<14:return None,(w,h,'no match',best[:2])
    n,T=best[1:];im0=O[n][0].astype(np.float32);sc=np.sqrt(abs(np.linalg.det(T[:,:2])))   # embedded px per original px
    if any(q in n for q in SKIP):return None,(w,h,'sharp enough already',n)
    f=min(up,max(1,1/sc));
    if f<1.05:return None,(w,h,'already full size',n)
    W2,H2=round(w*f),round(h*f);fx,fy=W2/w,H2/h
    def warp(fx,fy,W,H):
        Q=T.copy();Q[0]*=fx;Q[1]*=fy;Q[0,2]+=(fx-1)/2;Q[1,2]+=(fy-1)/2
        z=sc*fx;src0=cv2.GaussianBlur(im0,(0,0),max(.01,.45*(1/z-1))) if z<.85 else im0
        return cv2.warpAffine(src0,Q,(W,H),flags=cv2.INTER_LANCZOS4 if z>=.85 else cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    lo=warp(1,1,w,h);inn=cv2.erode((A>250).astype(np.uint8),np.ones((5,5)))>0;E3=rgb.astype(np.float32)
    if inn.sum()<200:return None,(w,h,'thin')
    # match colours (some pictures were graded), then find retouched areas
    X=np.c_[lo[inn],np.ones(inn.sum())];C=np.linalg.lstsq(X,E3[inn],rcond=None)[0];fit=lambda z:(np.c_[z.reshape(-1,3),np.ones(z.shape[0]*z.shape[1])]@C).reshape(z.shape).astype(np.float32)
    df=np.abs(cv2.GaussianBlur(fit(lo)-E3,(0,0),2)).max(2);bad=(df>26)&(A>60);err=float(np.abs(fit(lo)-E3)[inn].mean());share=float(bad[inn].mean())
    if err>20 or share>.35:return None,(w,h,'mismatch',n,round(err,1),round(share,2))
    hi=fit(warp(fx,fy,W2,H2));old=cv2.resize(E3,(W2,H2),interpolation=cv2.INTER_CUBIC);Aup=cv2.resize(A.astype(np.float32),(W2,H2),interpolation=cv2.INTER_CUBIC)
    keep=cv2.GaussianBlur(cv2.dilate(cv2.resize(bad.astype(np.float32),(W2,H2)),np.ones((5,5))),(0,0),2);opaque=A.min()>250
    if not opaque:   # near the cut-out edge the original has its plain background: stay with the old, cleaned pixels there
        edge=1-cv2.GaussianBlur(cv2.erode((Aup>200).astype(np.float32),np.ones((5,5))),(0,0),1.2);keep=np.maximum(keep,np.clip(edge,0,1));a2=np.clip((Aup-127)*(1.6 if f>1.2 else 1)+127,0,255)
    else:a2=np.full((H2,W2),255.)
    keep=np.clip(keep,0,1)[:,:,None];out=np.clip(hi*(1-keep)+old*keep,0,255)[:,:,::-1].astype(np.uint8)
    im2=Image.fromarray(out if opaque else np.dstack([out,a2.astype(np.uint8)]),'RGB' if opaque else 'RGBA');o=io.BytesIO();im2.save(o,'WEBP',quality=92,method=6,alpha_quality=100)
    return o.getvalue(),(w,h,'->',W2,H2,n,'err',round(err,1),'kept',round(share,3),'inl',best[0],len(b),'->',o.tell())
if __name__=='__main__':
    from multiprocessing import Pool
    cv2.setNumThreads(1);U=list(dict.fromkeys(re.findall(r'data:image/webp;base64,([A-Za-z0-9+/=]+)',s)))
    with Pool() as p:
        for u,(r,l) in zip(U,p.imap(redo,U)):cache[u]=base64.b64encode(r).decode() if r else u;print(*l,flush=True)
    t=re.sub(r'data:image/webp;base64,([A-Za-z0-9+/=]+)',lambda m:'data:image/webp;base64,'+cache[m[1]],s);open(dst,'w').write(t);print(len(s),'->',len(t))
