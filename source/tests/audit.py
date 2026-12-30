from lib import *
import sys,json
mode=sys.argv[1];w=sys.argv[2];pw=int(sys.argv[3]);diff=sys.argv[4] if len(sys.argv)>4 else 'medium'
AIM="""([w,pw])=>{const T=__T,G=T.G,A=T.AUD;window.tr=new Map();window.aud=(n)=>{for(let k=0;k<n;k++){const p=T.pl;
 let best=null,bs=1e9;for(const e of T.enemies){if(e.hidden||e.x>T.W-4||e.x<10)continue;const r=A[e.type]||(A[e.type]={gun:0,ram:0,seen:0,on:0,kg:0,kr:0,lost:0,hp:0});
   if(!tr.has(e)){tr.set(e,{t:0,op:0});r.seen++;r.hp=Math.max(r.hp,e.max||e.hp);}const q=tr.get(e);if(e.dead||e.dying){if(!q.k){q.k=1;(e.gunD||0)>=(e.max||1)*0.5?r.kg++:r.kr++;}continue;}q.t+=1/60;r.on+=1/60;if(!e.prot&&!e.entering&&!(e.shUp>0))r.op=(r.op||0)+1/60;
   if(e.x<p.x+24||e.dead||e.dying||e.hp>1e8)continue;const s=(r.gun/Math.max(5,e.max||e.hp))*60+Math.abs(e.y-p.y)*0.35+(e.prot?80:0)-(e.isBoss||e.mb?30:0)+(e===window.cur?-25:0);if(s<bs){bs=s;best=e;}}
 window.cur=best;let ty=T.H/2;if(best){ty=best.y+(best.weak?best.weak[1]:0);}
 // dodge bodies: never overlap a big one
 for(const e of T.enemies){if(e.dead||e.dying||e.hidden)continue;if(e.x<p.x+70&&e.x>p.x-40&&Math.abs(e.y-p.y)<e.hh+16){ty=e.y>p.y?p.y-60:p.y+60;break;}}
 if(p.alive){p.x+=(60-p.x)*0.1;p.y+=Math.max(-2.4,Math.min(2.4,Math.max(22,Math.min(T.H-40,ty))-p.y));}
 if(w==='mix')G.weapon=['pulse','laser','wave','homing'][Math.floor(G.t/7)%4];else if(w!=='charge')G.weapon=w;for(const q in G.wpow)G.wpow[q]=pw;G.power=pw;
 if(w==='charge')T.keys.KeyV=Math.floor(G.t*60)%80<74;else T.keys.Space=Math.floor(G.t*60)%8<4;
 T.hitstop=0;if(G.state==='play'){G.hp=100;G.lives=9;}T.update(1/60);T.updateFx(1/60);}
 return [G.state,G.stage,G.boss&&G.boss.type,G.mini&&!G.mini.dead&&G.mini.type,!!G.ending,Math.round(G.stageT),T.enemies.filter(e=>!e.dead&&e.x<T.W&&e.x>0).length,G.clearing];}}"""
with sync_playwright() as p:
    pg=page(p,'ha.html');ev=pg.evaluate
    ev("(d)=>{__T.OPT.diff=d}",diff)
    if mode=='rush':ev("()=>{const T=__T;T.PROG.beat=true;T.startRush();T.CHEAT.god=true;T.G.cheated=true;}")
    else:ev("(s)=>{const T=__T;T.startPractice(s);T.CHEAT.god=true;T.G.cheated=true;}",int(mode))
    ev(AIM,[w,pw]);empty=0;mx=0;bt={};t=0
    while t<700:
        r=ev("()=>aud(60)");t+=1
        empty=empty+1 if r[6]==0 and not r[7] else 0;mx=max(mx,empty)
        for x in r[2:4]:
            if x:bt[x]=bt.get(x,0)+1
        if r[0]!='play':break
    A=ev("()=>{for(const [e,q] of tr)if(!q.k&&!e.dead){__T.AUD[e.type].lost++;}return __T.AUD}")
    print('##',mode,w,pw,diff,'end',t,r,'longest empty',mx,'fights',bt,'err',pg.errs[:2])
    for k,v in sorted(A.items(),key=lambda q:q[1]['gun']/max(1,q[1]['hp'])):
        print('  %-12s hp %-6g seen %-4d onscreen %-6.0fs open %-5.0fs gunDmg %-7.0f killedGun %-3d otherKill %-3d ram %d'%(k,v['hp'],v['seen'],v['on'],v.get('op',0),v['gun'],v['kg'],v['kr'],v['ram']))
