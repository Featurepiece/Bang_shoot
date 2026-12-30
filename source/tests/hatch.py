from lib import *
JS="""([hint,diff,LEAD])=>{const T=__T,G=T.G;T.OPT.diff=diff;T.startPractice(4);let kills=0,seen=new Set(),drops=0,shot=false,x0=0;
 while(G.state==='play'&&G.stageT<150&&!G.boss){T.pl.inv=1;G.lives=9;const p=T.pl;p.x=60;
  const L=T.enemies.filter(e=>e.type==='bs_hatch'&&e.x<T.W);L.forEach(e=>seen.add(e));
  // fly 60 px above the deck, a little behind the nearest hatch, and bomb when it opens
  const e=L.filter(e=>!e.dead&&e.x>30).sort((a,b)=>a.x-b.x)[0];if(e){p.x=Math.max(25,e.x-LEAD);p.y=e.y-85;const open=!e.prot;T.keys.KeyF=open;if(open&&hint&&!shot){shot=true;for(let i=0;i<12;i++){T.update(1/60);T.updateFx(1/60);}T.render();return 'hint';}}else{p.y=120;T.keys.KeyF=false;}
  T.hitstop=0;T.update(1/60);T.updateFx(1/60);}
 for(const e of seen)if(e.dead&&e.hp<=0)kills++;return {diff,seen:seen.size,kills};}"""
with sync_playwright() as p:
    pg=page(p,'hm56.html');print(pg.evaluate(JS,[True,'medium',60]));pg.screenshot(path='shots/hatch.png');pg.close()
    for d,l in (('medium',40),('medium',60),('medium',80),('medium',95),('hard',65),('easy',65)):
        pg=page(p,'hm56.html');print(l,pg.evaluate(JS,[False,d,l]),pg.errs[:1],flush=True);pg.close()
