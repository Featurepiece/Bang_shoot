import os,json,sys
from playwright.sync_api import sync_playwright
H=os.path.dirname(os.path.abspath(__file__))
BOT="""()=>{window.step=(n,o={})=>{const T=window.__T,G=T.G;for(let k=0;k<n;k++){
  if(o.bot!==false){const p=T.pl;let ty=T.H/2,best=1e9;for(const e of T.enemies){if(e.dead||e.dying||e.prot||e.x<p.x+20||e.x>T.W+10||e.type==='mb_magnet')continue;const s=Math.abs(e.y-p.y)+(e.x-p.x)*0.25-(e.isBoss?-40:0);if(s<best){best=s;ty=e.y+(e.weak?e.weak[1]:0);}}
    if(p.alive){p.y+=Math.max(-2.2,Math.min(2.2,Math.max(24,Math.min(T.H-50,ty))-p.y));}
    T.keys.Space=(Math.floor(G.t*20)%2===0);}
  if(T.hitstop>0){T.hitstop=0;}
  T.update(1/60);T.updateFx(1/60);} T.render();return G.stageT;}}"""
def page(p,file='h.html',w=960,h=540):
    b=p.chromium.launch(args=['--autoplay-policy=user-gesture-required']);pg=b.new_page(viewport={'width':w,'height':h})
    pg.errs=[];pg.on('pageerror',lambda e:pg.errs.append(str(e)))
    pg.route('**/*',lambda r:r.continue_() if r.request.url.startswith(('file:','data:','blob:')) else r.abort())
    pg.goto('file://'+H+'/'+file,wait_until='load');pg.wait_for_timeout(1500);pg.evaluate(BOT);return pg
def sheet(files,out,cols=3,w=640):
    from PIL import Image
    ims=[Image.open(f).convert('RGB') for f in files];h=round(w*ims[0].height/ims[0].width);rows=-(-len(ims)//cols)
    c=Image.new('RGB',(cols*w,rows*h))
    for i,im in enumerate(ims):c.paste(im.resize((w,h)),((i%cols)*w,(i//cols)*h))
    c.save(out,quality=88)
