from lib import *
with sync_playwright() as p:
    pg=page(p);ev=pg.evaluate;fs=[]
    ev("()=>{const T=window.__T;T.PROG.beat=true;T.startRush();T.CHEAT.god=true;T.G.cheated=true;}")
    t=0;last=None
    while t<700:
        r=ev("()=>{step(60);const G=window.__T.G;return [G.rush&&G.rush.i,G.stage,G.mini&&G.mini.type,G.boss&&G.boss.type,G.state,G.rush&&Math.round(G.rush.t)]}");t+=1
        if r[:4]!=last:print(t,r,flush=True);last=r[:4]
        if t%25==0:f=f'shots/r_{t:03d}.jpg';pg.screenshot(path=f,type='jpeg');fs.append(f)
        if r[4]!='play':break
    ev("()=>step(90)");f='shots/r_end.jpg';pg.screenshot(path=f,type='jpeg');fs.append(f);print(pg.errs)
sheet(fs[-24:],'shots/rush.jpg',4,480)
