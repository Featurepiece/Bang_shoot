from lib import *
import sys
f=sys.argv[1]
JS="""([mode,pw])=>{const T=__T,G=T.G;T.startPractice(4);T.CHEAT.god=true;G.cheated=true;G.power=pw;for(const k in G.wpow)G.wpow[k]=pw;if(mode!=='charge'&&mode!=='drop')G.weapon=mode;
 let e=null,t=0;const go=n=>{T.hitstop=0;for(let i=0;i<n;i++){T.update(1/60);T.updateFx(1/60);}};
 T.keys.Space=false;while(t<9000&&!(e=T.enemies.find(q=>q.type==='bs_core'&&q.x<T.W-20))){go(1);t++;}
 if(!e)return 'no core '+t; const start=t/60,h0=e.hp;let vis=0,first=null,dead=null,hw=e.hw,hh=e.hh;
 while(!e.dead&&!e.dying&&e.x>T.pl.x+30&&vis<3000){for(const q of T.enemies)if(q!==e&&q.x<T.W){q.dead=true;}T.eb.length=0;
   T.pl.x=60;T.pl.y=mode==='drop'?e.y-50:e.y;if(mode==='drop'){T.pl.x=e.x-45;T.keys.KeyF=true;}else if(mode==='charge')T.keys.KeyV=vis%80<74;else T.keys.Space=vis%10<5;
   go(1);vis++;if(first===null&&e.hp<h0)first=vis/60;}
 T.keys.KeyF=T.keys.KeyV=T.keys.Space=false;
 return {mode,pw,at:+start.toFixed(1),hw,hh,secs:+(vis/60).toFixed(1),hp0:h0,left:+e.hp.toFixed(1),first,killed:!!(e.dead||e.dying)};}"""
with sync_playwright() as p:
    Z=pg=None
    for m in ('pulse','laser','wave','homing','charge'):
        for pw in (1,3):
            pg=page(p,f)
            if m=='pulse' and pw==1:print('weapons',pg.evaluate("()=>[Object.keys(__T.G.wpow||{}),__T.G.weapon]"))
            try:print(pg.evaluate(JS,[m,pw]),pg.errs[:1],flush=True)
            except Exception as x:print(m,pw,str(x)[:200])
            if m=='pulse' and pw==3:pg.evaluate('()=>__T.render()');pg.screenshot(path='shots/core.png')
            pg.close()
