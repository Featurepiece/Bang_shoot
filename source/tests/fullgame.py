"""whole game with a controllable music clock.  args: harness lag rate mortal(0/1) diff"""
from lib import *
import sys,json
f,lag,rate,mortal,diff=sys.argv[1],float(sys.argv[2]),float(sys.argv[3]),int(sys.argv[4]),sys.argv[5]
seed=int(sys.argv[6]) if len(sys.argv)>6 else 1
src=open('audit.py').read();AIM=src[src.index('AIM="""')+7:src.index('""")',0) if '""")' in src else src.index('"""\nwith')]
FAKE="""window.__clk=0;(()=>{const par=()=>({value:1,setValueAtTime(v){this.value=v},linearRampToValueAtTime(v){this.value=v},exponentialRampToValueAtTime(v){this.value=v},setTargetAtTime(v){this.value=v},cancelScheduledValues(){},setValueCurveAtTime(){}});
const PN=new Set(['gain','frequency','Q','pan','delayTime','detune','playbackRate','threshold','ratio','knee','attack','release']);
const node=()=>{const ps={};return new Proxy(function(){},{get(t,k){if(PN.has(k))return ps[k]||(ps[k]=par());if(k in ps)return ps[k];if(k===Symbol.toPrimitive)return ()=>0;if(k==='connect')return x=>x;if(['start','stop','disconnect','addEventListener'].includes(k))return ()=>{};return undefined;},set(t,k,v){ps[k]=v;return true;}});};
const buf=(c,n,r)=>({duration:(n||44100)/(r||44100),length:n||44100,numberOfChannels:c||1,sampleRate:r||44100,getChannelData:()=>new Float32Array(Math.min(n||8,64))});
class AC{constructor(){this.state='running';this.sampleRate=44100;this.destination=node();this.baseLatency=.01;this.outputLatency=0;}get currentTime(){return window.__clk}
resume(){this.state='running';return Promise.resolve()}suspend(){this.state='suspended';return Promise.resolve()}close(){return Promise.resolve()}createBuffer(c,n,r){return buf(c,n,r)}decodeAudioData(a,ok){const b=buf(1,44100,44100);if(ok)ok(b);return Promise.resolve(b)}addEventListener(){}}
for(const k of ['createGain','createBufferSource','createBiquadFilter','createDynamicsCompressor','createStereoPanner','createOscillator','createConvolver','createDelay','createChannelMerger','createChannelSplitter','createAnalyser','createWaveShaper','createConstantSource','createMediaElementSource'])AC.prototype[k]=node;
window.AudioContext=window.webkitAudioContext=AC;})();"""
with sync_playwright() as p:
    b=p.chromium.launch();pg=b.new_page(viewport={'width':480,'height':270});errs=[];pg.on('pageerror',lambda e:errs.append(str(e)[:200]))
    pg.add_init_script(FAKE);pg.add_init_script(f'window.__lag={lag};window.__rate={rate};')
    pg.route('**/*',lambda r:r.continue_() if r.request.url.startswith(('file:','data:','blob:')) else r.abort())
    pg.goto('file://'+H+'/'+f,wait_until='load');pg.wait_for_timeout(1500);ev=pg.evaluate
    ev("(d)=>{const T=__T;T.OPT.diff=d;T.initAudio();for(const k in T.MUSIC){const t=T.MUSIC[k];if(!t.buf)t.buf={duration:t.le||240};if(!t.le)t.le=t.buf.duration;if(t.ls===undefined)t.ls=0;}}",diff)
    ev(AIM,['mix',3])
    r=ev("""()=>{const T=__T,G=T.G;T.newGame(true);T.G.state='play';T.playMusic('stage1',28.30,0.05);return [G.state,Object.keys(T.MUSIC).length,T.A.ctx.state]}""");print(f,'lag',lag,'rate',rate,'mortal',mortal,diff,r,flush=True)
    last=None;t=0;emp=0;cont=0;since=0;deaths=0
    while t<1900:
        r=ev("""([m,t])=>{const T=__T,G=T.G;if(G.conts<3)G.conts=3;if(G.state==='play'){if(m&&t%23===0&&T.pl.alive&&!G.clearing){G.lives=1;G.hp=1;T.pl.inv=0;const c=G.cheated;G.cheated=false;T.playerDamage(500);G.cheated=c;window.__dead=1;}else{T.pl.inv=1;if(!m||t%23>3)G.lives=9;}}
          if(G.state==='over'&&G.contT>0&&G.overT>1){T.startIfReady();window.__dead=0;}
          if(window.__dead||G.state!=='play'){for(let i=0;i<60;i++){T.update(1/60);T.updateFx(1/60);}}else aud(60);
          return [G.stage,G.state,G.pre?'pre':'',G.boss?G.boss.type:'',G.mini&&!G.mini.dead?G.mini.type:'',G.clearing?'clearing':'',T.DN.esc?'chase':'',T.M.name||'-',Math.round(G.stageT),T.enemies.filter(e=>!e.dead&&e.x<T.W&&e.x>0).length,!!G.victory,+T.trackPos().toFixed(1)]}""",[mortal,t]);t+=1
        key=r[:8]
        if key!=last:print(t,r,flush=True) if not mortal or r[0]!=(last or [0])[0] or r[1]=='ending' else None;last=key;since=t
        idle=r[1]=='play' and not r[5] and r[9]==0 and not r[6]
        emp=emp+1 if idle else 0
        if emp in(4,9,14,18):print('   gap',emp,ev("()=>{const T=__T,G=T.G,TR=T.TR,F=T.FL;return JSON.stringify({sxc:G.sxc,sT:G.stageT,tr:[TR.on,TR.done,TR.leave,TR.x,TR.list.map(e=>e.type+(e.dead?'x':'@'+Math.round(e.x)))],door:F.door&&[F.door.dead,F.door.dying,F.door.hp,F.door.x],opened:F.opened,act:F.act,wi:T.S5.wi,idle:T.S5.idle,mini:G.mini&&[G.mini.type,G.mini.dead,G.mini.leaving],hold:T.M.hold,emptyT:G.emptyT,mus:[T.M.name,T.trackPos()],en:T.enemies.filter(e=>!e.dead).map(e=>e.type+'@'+Math.round(e.x)+','+Math.round(e.y)).slice(0,14)})}"),flush=True)
        if emp==14:print('  !! nothing on screen for 14 s',t,r,flush=True)
        if r[5] and t-since>40:print('  !! STUCK clearing',t,r);break
        if t-since>240:print('  !! no change for 240 s',t,r);break
        if r[1] in('name','title') or (r[1]=='over' and r[10]):break
    print('END',t,r,'errors',errs[:3])
