"""Cuts the Brood Beetle picture into moving parts. Writes beetle_parts.json (webp data, positions in the original picture's pixels)
and, with an argument, a contact sheet of the parts."""
import os,sys,json,base64,io
import numpy as np,cv2
from PIL import Image,ImageDraw
D=os.path.dirname(os.path.abspath(__file__));K=0.61
im=np.asarray(Image.open(D+'/../art/stage3-hive/The Brood Beetle (mini-boss).jpg').convert('RGB')).astype(int)
H,W=im.shape[:2];r,g,b=im[...,0],im[...,1],im[...,2]
mag=np.minimum(r,b)-g                                  # how magenta each pixel is
bg=mag>60;bg[660:,1290:]=True                          # and the maker's mark in the corner
n,lab,st,_=cv2.connectedComponentsWithStats((~bg).astype('uint8'));bg=lab!=1+np.argmax(st[1:,4])
A=~bg;RGB=im.copy();e=A&(mag>12);RGB[e]=np.minimum(RGB[e],g[e][:,None]+8)   # no pink fringe
def poly(*ps):
    m=Image.new('L',(W,H),0);ImageDraw.Draw(m).polygon(ps,fill=255);return np.asarray(m)>0
M={
 'head':poly((40,290),(190,330),(200,395),(340,385),(375,370),(392,384),(440,410),(462,445),(466,480),(476,500),(440,545),(405,535),(400,520),(372,518),(350,540),(340,575),(290,600),(40,420)),
 'jaw':poly((345,560),(352,538),(372,518),(400,520),(412,560),(380,605),(335,605)),
 'shin1':poly((556,508),(600,512),(600,545),(560,592),(527,602),(527,648),(470,648),(466,690),(420,690),(406,622),(540,520)),
 'foot1':poly((265,645),(400,640),(418,622),(452,640),(468,660),(468,692),(420,714),(265,725)),
 'shin2':poly((776,498),(816,495),(836,535),(860,580),(886,622),(882,640),(850,668),(812,658),(800,628),(768,628),(768,560)),
 'foot2':poly((812,652),(838,632),(872,626),(985,660),(985,735),(890,732),(812,690)),
 'shin3':poly((1000,500),(1039,496),(1064,528),(1090,558),(1124,597),(1155,620),(1153,645),(1115,668),(1112,685),(1068,685),(1060,638),(1034,638),(1034,592)),
 'foot3':poly((1102,660),(1112,640),(1150,628),(1305,655),(1305,728),(1170,724),(1105,688)),
 'wing':poly((826,424),(852,424),(905,390),(988,352),(988,316),(1020,324),(1100,346),(1160,380),(1200,398),(1270,410),(1285,425),(1362,462),(1362,496),(1172,496),(1140,488),(1000,482),(900,464),(826,446)),
 'shell':poly((694,298),(735,294),(800,250),(900,240),(930,248),(965,300),(988,330),(988,352),(905,388),(850,424),(800,438),(725,438),(694,400)),
 'sac':poly((888,60),(886,150),(908,190),(912,212),(945,242),(985,242),(1008,218),(1036,226),(1042,300),(1090,322),(1106,298),(1126,284),(1156,296),(1162,345),(1205,376),(1245,386),(1285,384),(1350,300),(1350,60),(1000,30)),
}
body=A.copy()
for k in M:body&=~M[k]
# ---- paint in the body behind the pieces, on the picture's own chunky pixel grid ----
G=5.5
fill=poly((560,500),(612,496),(606,575),(585,588))|poly((770,485),(862,485),(862,590),(845,590),(800,562),(772,562))|poly((990,490),(1112,490),(1112,592),(1035,592),(990,590))
BR=RGB.copy();q=fill&~body;BR[q]=(24,26,20);BA=body|q
back=(M['shell']|M['wing'])&A&~(M['sac']);xx=np.arange(W)
back&=~body&poly((600,200),(1200,300),(1290,384),(1294,430),(1282,500),(1240,520),(600,520))   # the soft back under the wing cases, rounded off at the tail
yy,XX=np.mgrid[0:H,0:W];band=((XX*0.9+yy*0.45)//G*G%66)
col=np.zeros((H,W,3),int);col[:]=(30,34,24);col[band<11]=(12,14,10);col[(band>=11)&(band<17)]=(44,68,24)
col[~poly((600,200),(1190,300),(1278,388),(1282,430),(1270,498),(1230,520),(600,520))]=(4,5,4);BR[back]=col[back];BA=BA|back
P={k:(RGB,A&M[k]) for k in M};P['body']=(BR,BA)
out={};shots=[]
for k,(c,m) in P.items():
    n,lab,st,_=cv2.connectedComponentsWithStats(m.astype('uint8'))
    for i in range(1,n):
        if st[i,4]<400:m=m&(lab!=i)                      # crumbs along the cuts
    ys,xs=np.where(m);x0,x1,y0,y1=xs.min()-3,xs.max()+4,ys.min()-3,ys.max()+4
    x0,y0=max(0,x0),max(0,y0);a=m[y0:y1,x0:x1].astype(float);q=c[y0:y1,x0:x1]*a[...,None]
    w,h=round((x1-x0)*K),round((y1-y0)*K);a2=cv2.resize(a,(w,h),interpolation=cv2.INTER_AREA);q2=cv2.resize(q,(w,h),interpolation=cv2.INTER_AREA)/np.maximum(a2,1e-3)[...,None]
    I=Image.fromarray(np.dstack([q2.clip(0,255),a2*255]).astype('uint8'),'RGBA');f=io.BytesIO();I.save(f,'WEBP',quality=92,method=6)
    out[k]={'x':int(x0),'y':int(y0),'w':int(x1-x0),'h':int(y1-y0),'src':'data:image/webp;base64,'+base64.b64encode(f.getvalue()).decode()};shots.append((k,I))
ys,xs=np.where(A);out['box']=[int(xs.min()),int(ys.min()),int(xs.max()+1),int(ys.max()+1)]
json.dump(out,open(D+'/beetle_parts.json','w'));print(out['box'],{k:len(v['src']) for k,v in out.items() if k!='box'})
if len(sys.argv)>1:
    S=Image.new('RGB',(1500,1300),(90,60,130));x=y=hh=0
    for k,I in shots:
        if x+I.width>1500:x=0;y+=hh+16;hh=0
        S.paste(I,(x,y+12),I);ImageDraw.Draw(S).text((x,y),k,fill=(255,255,255));x+=I.width+10;hh=max(hh,I.height)
    S.save(sys.argv[1])
