/* ================= v4.1: Stage 2 rebuilt, stage results, continues, boss rush ================= */
/* ---------- crystal art (made in code: source/stage2-build/crystal_art.py) ---------- */
const CA={};{const S=%ART%;
  for(const k in S){const o=S[k],im=new Image();CA[k]={img:im,w:o.w,h:o.h};im.onload=()=>{CA[k].ok=true;caReady(k);};im.src=o.uri;}}
const SPIRE={floor:null,ceil:null};
function caReady(k){const a=CA[k];
  if(k==='kal'||k==='mirror'){const t=ART[k==='kal'?'kal':'kmir'],c=mk(a.img.width,a.img.height);c.getContext('2d').drawImage(a.img,0,0);t.n=c;t.w=whiteOf(c);}
  if(k.startsWith('tex')){const th=+k[3];WALLTEX[th]=a.img;wallPat[th]=null;}
  if(!SPIRE.floor&&['far0','far1','far2','far3','near0','near1','near2'].every(q=>CA[q]&&CA[q].ok))buildSpires();}
// crystal clusters standing on the far ridge and hanging from the roof, one 960 px strip each, at double resolution
function buildSpires(){const mkS=fn=>{const c=mk(1920,540),g=c.getContext('2d');for(const dx of [-960,0,960]){seed=4242;g.save();g.scale(2,2);g.translate(dx,0);fn(g);g.restore();}return c;};
  SPIRE.floor=mkS(g=>{for(let x=0;x<960;x+=13+srnd()*20){const near=srnd()<0.22,a=CA[near?'near'+((srnd()*3)|0):'far'+((srnd()*4)|0)],s=0.6+srnd()*0.55,b=H-hAt(FAR,x)+9;
    g.drawImage(a.img,x-a.w*s/2,b-a.h*s,a.w*s,a.h*s);}});
  SPIRE.ceil=mkS(g=>{for(let x=0;x<960;x+=15+srnd()*26){const a=CA['far'+((srnd()*4)|0)],s=0.55+srnd()*0.7;g.save();g.translate(x,-5);g.scale(1,-1);g.drawImage(a.img,-a.w*s/2,-a.h*s,a.w*s,a.h*s);g.restore();}});}
function drawSpires(which,f){const im=SPIRE[which];if(!im){if(which==='floor')tileAt(BGT[1].spires,f,0);else tileAt(BGT[1].ceil,f,0);return;}
  const x=-mod(G.scroll*f,960);ctx.drawImage(im,x,0,960,H);ctx.drawImage(im,x+960,0,960,H);}
function wallPattern(th){const im=WALLTEX[th],p=ctx.createPattern(im,'repeat'),w=im.naturalWidth||im.width;if(p&&w!==128&&p.setTransform)p.setTransform(new DOMMatrix([128/w,0,0,128/w,0,0]));return p;}

/* ---------- Stage 2 running order, locked to Arcade Rush ----------
   opening waves -> The Prism -> crystal walls you shoot a way through -> tunnel -> breakdown: the Kaleidoscope
   -> full power: falling crystals and the hardest waves -> Warning, Crystal Queen */
const S2={track:'stage2',DROP:5.04,MINI:24.0,WALLS:42.95,TUNNEL:60.4,MIRROR:87.2,FULL:106.1,END:125.1,W:null,wi:0,wall:false,tun:false,haz:false,kal:null,kalDone:false};
function s2On(){return G.stage===2&&!!MUSIC.stage2;}
function s2Reset(){Object.assign(S2,{W:null,wi:0,wall:false,tun:false,haz:false,kal:null,kalDone:false});CW.list.length=0;CW.bits.length=0;}
const S2W_=()=>{const d=diff(),
    split=(n,y,dy,spd)=>{for(let i=0;i<n;i++){const yy=y+(i%2?dy:-dy);E('splitter',W+20+i*40,yy,{baseY:yy,phase:i,spd:spd||(50+10*d)});}},
    vee=()=>{for(let i=0;i<4;i++){const y=50+i*((H-130)/3);E('splitter',W+20+i*18,y,{baseY:y,phase:i*0.8,spd:55+10*d});}},
    lance=ys=>ys.forEach((y,i)=>E('lancer',W+40,y,{stopX:W-45-i*75})),
    layer=top=>E('minelayer',W+50,top?44:H-80,{baseY:top?44:H-80,spd:45+5*d,fireT:0.8}),
    crabs=n=>{for(let i=0;i<n;i++)E('walker2',W+20+i*42,H-40,{walk:20+i*4,anim:i,st:'walk',frame:0,fireT:1.1+i*0.5});},
    prism=top=>E('nf_prism',W+30,top?20:H-40,{fx:'nprism',top,flipY:top,fireT:1.5}),
    core=ys=>ys.forEach((y,k)=>{const c=E('nf_core',W+40+k*46,y,{fx:'ncore',baseY:y,fireT:2});for(let i=0;i<4;i++)E('nf_shard',c.x,c.y,{fx:'nshard',host:c,idx:i});}),
    snake=(n,y)=>{for(let i=0;i<n;i++)fxE('snake',1,'small',1.5,120,W+8+i*16,y,{baseY:y,ph:-i*0.45,fac:1});},
    swoop=top=>{for(let i=0;i<4;i++)fxE('swoop',1,'swoop',2,150,W+10+i*26,top?30:H-70,{st:0,top,fac:1});};
  return [
    [8.2,()=>split(3,120,22)],[11.8,()=>crabs(2)],[14.6,()=>snake(7,90)],[17.8,()=>lance([110])],[20.6,()=>vee()],
    [30,()=>snake(6,150),1],[32.4,()=>layer(true),1],[36,()=>split(4,115,26),1],[39.4,()=>core([110]),1],
    [48.6,()=>crabs(2)],[52,()=>prism(false)],[55.6,()=>crabs(2)],
    [80.6,()=>snake(7,110)],[83.2,()=>swoop(false)],
    [98,()=>swoop(true),2],[101,()=>split(3,120,24),2],
    [106.3,()=>lance([80,165])],[109.4,()=>swoop(true)],[111.4,()=>vee()],[114.4,()=>layer(false)],[116.4,()=>core([80,160])],[119.6,()=>swoop(false)],[121.4,()=>lance([125])]];};
// flags: 1 = skipped while the mini-boss is alive, 2 = only if the set piece has already been destroyed; more than 1.5 s late = dropped
function s2Script(T){if(!S2.W)S2.W=S2W_();
  while(S2.wi<S2.W.length&&T>=S2.W[S2.wi][0]){const w=S2.W[S2.wi++];if(T-w[0]>1.5)continue;if(w[2]===1&&G.mini&&!G.mini.dead)continue;if(w[2]===2&&S2.kal)continue;if(G.state==='play')w[1]();}}
function s2Tick(dt){const T=sxClock(S2);
  if(T>=S2.END){if(G.mini&&!G.mini.dead)G.mini.leaving=true;if(S2.kal)S2.kal.st='out';
    G.pre=true;G.preT=0;G.preClock=0;G.warned=false;playMusic(bossTrack(),0,1.2,2.5);return true;}
  hazardTick(dt);
  if(T<S2.WALLS){if(sxMini(dt,T,S2.MINI))return true;s2Script(T);return true;}
  if(G.mini&&!G.mini.dead&&!G.mini.leaving)G.mini.leaving=true;
  if(T<S2.TUNNEL){if(!S2.wall){S2.wall=true;cwStart();}s2Script(T);return true;}
  if(!S2.tun){S2.tun=true;if(T<S2.MIRROR-20)tunStart();}
  if(TUN.on&&G.scroll+W>TUN.X0-60&&G.scroll+W<TUN.X1+30)return true;   // the tunnel runs its own waves
  if(TUN.on&&!TUN.exitSeen&&G.scroll+W>=TUN.X1+30)TUN.exitSeen=true;
  if(T<S2.MIRROR){s2Script(T);return true;}
  if(T<S2.FULL){if(!S2.kal&&!S2.kalDone&&T<S2.FULL-6)kalSpawn();s2Script(T);return true;}
  if(S2.kal&&S2.kal.st!=='out'){S2.kal.st='out';S2.kal.path=null;}
  if(!S2.haz&&T>=S2.FULL+1.5){S2.haz=true;startHazard();}
  s2Script(T);return true;}

/* ---------- crystal walls: columns of crystal from roof to floor. One part of each glows: it's cracked and breaks fast ---------- */
const CW={list:[],bits:[]},CW_W=29,CW_H=27;
// [distance behind the first wall, blocks that glow (counted from the top)]
const CW_PLAN=[[0,[4,5]],[215,[2]],[430,[6]],[640,[1,7]],[830,[3]]];
function cwStart(){CW_PLAN.forEach(([dx,weak],k)=>{const X=G.scroll+W+30+dx,fl=groundAt(X)+8,n=Math.ceil((fl+6)/CW_H),bl=[];
    for(let i=0;i<n;i++){const wk=weak.includes(i);bl.push({hp:(wk?3:12)*hpScale()*DF.hp,max:(wk?3:12)*hpScale()*DF.hp,weak:wk,v:(i*7+k*3)%3,fl:0,jx:((i*37+k*11)%5)-2,flip:(i+k)%2,dead:false});}
    CW.list.push({X,bl,first:k===0});});
  banner('Break through!',2.4);}
function cwY(i){return -4+i*CW_H+CW_H/2;}
function cwBreak(c,i,quiet){const b=c.bl[i];if(!b||b.dead)return;b.dead=true;const x=c.X-G.scroll,y=cwY(i);
  if(!quiet){G.score+=(b.weak?200:100)*G.mult;}
  if(!sx('crystal-shatter',quiet?0.5:1,rnd(0.9,1.12)))noiseHit(0.2,0.1,5000,900);shake(0.12);rumble(0.3,0.3,90,true);
  P(3,x,y,0,0,0.3,6,34,b.weak?'#ff8fe4':'#c9a4ff');P(0,x,y,0,0,0.18,22,4,C.white);
  for(let k=0;k<10;k++)CW.bits.push({x:x+rnd(-10,10),y:y+rnd(-10,10),vx:rnd(-150,40),vy:rnd(-130,60),r:rnd(0,TAU),vr:rnd(-9,9),s:rnd(0.12,0.34),v:b.weak?'weak':'blk'+b.v,t:0});
  if(b.weak)for(const j of [i-1,i+1]){const q=c.bl[j];if(q&&!q.dead)cwDmg(c,j,5,x,cwY(j));}}   // a cracked block weakens its neighbours
function cwDmg(c,i,d){const b=c.bl[i];if(!b||b.dead)return;b.hp-=d;b.fl=0.07;if(b.hp<=0)cwBreak(c,i);}
// a player shot against the walls: true if it was stopped
function cwShot(b){for(const c of CW.list){const x=c.X-G.scroll;if(Math.abs(b.x-x)>CW_W/2+3)continue;
    if(b.k==='beam'){let hit=false;c.bl.forEach((q,i)=>{if(!q.dead&&Math.abs(cwY(i)-b.y)<CW_H/2+(b.size||6)){hit=true;cwBreak(c,i);}});if(hit)FB.kick=0.6;continue;}
    const i=Math.floor((b.y+4)/CW_H),q=c.bl[i];if(!q||q.dead)continue;
    if(b.k==='drop'){dropBoom(b.x,b.y);for(const j of [i-1,i,i+1])cwDmg(c,j,10);return true;}
    if(!sx('crystal-chip',1,rnd(0.92,1.12)))sfx.tick();for(let k=0;k<3;k++)P(1,b.x,b.y,rnd(-190,-50),rnd(-120,120),0.18,1.5,0,q.weak?'#ff8fe4':'#d596ff',5);
    cwDmg(c,i,b.dmg);return true;}
  return false;}
function cwUpdate(dt){
  for(let i=CW.bits.length-1;i>=0;i--){const q=CW.bits[i];q.t+=dt;q.vy+=330*dt;q.x+=q.vx*dt;q.y+=q.vy*dt;q.r+=q.vr*dt;if(q.t>1.4||q.y>H+20)CW.bits.splice(i,1);}
  if(!CW.list.length)return;
  for(let k=CW.list.length-1;k>=0;k--){const c=CW.list[k],x=c.X-G.scroll;if(x<-40){CW.list.splice(k,1);continue;}
    for(const b of c.bl)if(b.fl>0)b.fl-=dt;
    if(x>W+40)continue;
    for(const b of eb){if(b.dead||Math.abs(b.x-x)>CW_W/2)continue;const q=c.bl[Math.floor((b.y+4)/CW_H)];if(q&&!q.dead){b.dead=true;P(0,b.x,b.y,0,0,0.12,5,1,'#d596ff');}}   // the walls stop enemy shots too
    if(pl.alive&&G.state==='play'&&Math.abs(pl.x-x)<CW_W/2+13){const a=Math.floor((pl.y-5+4)/CW_H),z=Math.floor((pl.y+5+4)/CW_H);let hit=false;
      for(let i=a;i<=z;i++)if(c.bl[i]&&!c.bl[i].dead){hit=true;cwBreak(c,i,true);}
      if(hit)playerDamage(25);}}}   // fly into one and you smash through, at a cost
function drawCW(){if(!CW.list.length&&!CW.bits.length)return;ctx.save();ctx.imageSmoothingEnabled=true;
  for(const c of CW.list){const x=c.X-G.scroll;if(x<-30||x>W+30)continue;
    c.bl.forEach((b,i)=>{if(b.dead)return;const a=CA[b.weak?'weak':'blk'+b.v];if(!a||!a.ok)return;const y=cwY(i),w=CW_W+7,h=CW_H+13;
      ctx.save();ctx.translate(x+b.jx,y);if(b.flip)ctx.scale(-1,1);ctx.drawImage(a.img,-w/2,-h/2,w,h);
      const f=b.hp/b.max;if(f<0.75||b.weak){ctx.strokeStyle='rgba(18,5,31,.9)';ctx.lineWidth=1.2;ctx.beginPath();ctx.moveTo(-9,-6);ctx.lineTo(-2,-1);ctx.lineTo(-4,6);if(f<0.45||b.weak){ctx.moveTo(-2,-1);ctx.lineTo(6,-4);ctx.lineTo(10,2);ctx.moveTo(2,-2);ctx.lineTo(5,8);}ctx.stroke();}
      if(b.fl>0||b.weak){ctx.globalCompositeOperation='lighter';ctx.globalAlpha=b.fl>0?0.7:0.22+0.2*Math.sin(G.t*6)+0.2*BEAT.pulse;ctx.drawImage(glow(b.fl>0?C.white:'#ff3dd5'),-20,-20,40,40);}
      ctx.restore();});}
  for(const q of CW.bits){const a=CA[q.v];if(!a||!a.ok)continue;ctx.save();ctx.translate(q.x,q.y);ctx.rotate(q.r);ctx.globalAlpha=Math.min(1,(1.4-q.t)*2);ctx.drawImage(a.img,-a.w*q.s/2,-a.h*q.s/2,a.w*q.s,a.h*q.s);ctx.restore();}
  ctx.restore();}

/* ---------- the Kaleidoscope: a great crystal that bounces its light off floating mirrors. The path shows as a thin line first.
   Break the mirrors to shorten the path and hurt it; its pink heart is the weak point ---------- */
ART.kal={dw:88,dh:88,cr:16,core:[0,0],gc:'#ff3dd5',pal:PAL_CRY};ART.kmir={dw:29,dh:53,cr:10,core:[0,0],gc:'#7ff3ff',pal:PAL_CRY};
Object.assign(DEF,{kal:{hp:230,score:8000,pw:4,drop:1},kmir:{hp:13,score:500,pw:1.7,drop:0}});
INTRO.kal='Kaleidoscope';
const KAL_AT=[[372,34],[330,204],[262,34],[196,204],[132,36]];
function kalSpawn(){const e=E('kal',W+70,H/2-14,{fx:'kal',st:'in',tt:2.4,hw:30,hh:30,weak:[0,0,13],path:null,shT:3,first:!G.seen.kalTip,tipT:G.seen.kalTip?0:4.5});G.seen.kalTip=1;
  e.mir=KAL_AT.map(([hx,hy],i)=>E('kmir',W+90+i*34,hy<H/2?-40:H+30,{fx:'kmir',hx,hy,host:e,ang:0,idx:i}));S2.kal=e;banner('The Kaleidoscope',2.4);if(!sx('miniboss-arrive',1,1.1))tone('triangle',440,880,0.4,0.05);}
function kalAim(e){   // the light's route: heart -> live mirrors in turn -> through where you were
  const pts=[[e.x-6,e.y]];for(const m of e.use)if(!m.dead)pts.push([m.x,m.y]);
  const l=pts[pts.length-1],a=Math.atan2(e.ly-l[1],e.lx-l[0]);pts.push([l[0]+Math.cos(a)*640,l[1]+Math.sin(a)*640]);e.path=pts;
  for(let i=1;i<pts.length-1;i++){const a0=Math.atan2(pts[i-1][1]-pts[i][1],pts[i-1][0]-pts[i][0]),a1=Math.atan2(pts[i+1][1]-pts[i][1],pts[i+1][0]-pts[i][0]),m=e.use.filter(q=>!q.dead)[i-1];if(m)m.ang=Math.atan2(Math.sin(a0)+Math.sin(a1),Math.cos(a0)+Math.cos(a1));}}
NEB.kmir=function(e,dt){const h=e.host;if(!h||h.dead){e.dead=true;explode(e.x,e.y,1.4,PAL_CRY,true);return;}
  if(h.st==='out'){e.x+=170*dt;if(e.x>W+60)e.dead=true;return;}
  const k=Math.min(1,dt*2.2);e.x+=(e.hx+Math.sin(e.t*0.7+e.idx)*7-e.x)*k;e.y+=(e.hy+Math.cos(e.t*0.9+e.idx*2)*5-e.y)*k;
  let d=e.ang-e.rot;d=Math.atan2(Math.sin(d*2),Math.cos(d*2))/2;e.rot+=d*Math.min(1,dt*6);};
NEB.kal=function(e,dt,d){if(S2.kal!==e){e.dead=true;return;}e.rot+=dt*(e.st==='charge'?0.9:0.25);if(e.tipT>0)e.tipT-=dt;
  if(e.st==='out'){e.path=null;e.x+=150*dt;if(e.x>W+90){e.dead=true;S2.kal=null;S2.kalDone=true;}return;}
  e.x+=(W-62-e.x)*Math.min(1,dt*1.5);e.y=H/2-14+Math.sin(e.t*0.8)*16;
  const live=e.mir.filter(m=>!m.dead).length;if(e.live===undefined)e.live=live;
  if(live<e.live){e.hp-=e.max*0.09*(e.live-live);e.flash=0.2;e.live=live;if(e.hp<=0){kill(e);return;}}   // every broken mirror hurts it
  const ph=e.hp>e.max*0.6?0:e.hp>e.max*0.3?1:2;if(ph!==(e.ph||0)){e.ph=ph;P(3,e.x,e.y,0,0,0.5,6,70,'#ff3dd5');popup(e.x-10,e.y-50,ph===1?'Enraged!':'Berserk!','#ff8fe4');shake(0.3);sx('miniboss-rage',1,1.15);}
  if(G.state!=='play')return;e.tt-=dt*(e.st==='idle'||e.st==='in'?DF.fire:1);
  if((e.st==='in'||e.st==='idle')&&e.tt<=0){const L=e.mir.filter(m=>!m.dead);   // choose mirrors, far right to left
    e.use=inStream('kal',()=>{const n=Math.min(L.length,2+ph+(Math.random()<0.5?1:0)),p=L.slice();while(p.length>n)p.splice((Math.random()*p.length)|0,1);return p;}).sort((a,b)=>b.hx-a.hx);
    e.st='charge';e.dur=e.tt=[1.35,1.2,1.05][ph];e.lx=pl.x;e.ly=pl.y;e.hitDone=false;if(!sx('prism-charge',1,1.05/e.dur))tone('sine',330,900,e.dur,0.05);e.use.forEach((m,i)=>later(0.12+i*0.13,()=>{if(!m.dead)sx('mirror-ping',0.8,1+i*0.12);}));}
  if(e.st==='charge'){if(e.tt>0.5&&pl.alive){e.lx+=(pl.x-e.lx)*Math.min(1,dt*7);e.ly+=(pl.y-e.ly)*Math.min(1,dt*7);}kalAim(e);
    if(e.tt<=0){e.st='fire';e.tt=[0.7,0.8,0.9][ph];if(!sx('prism-fire',1,1))noiseHit(0.6,0.25,2500,400);shake(0.25);rumble(0.5,0.4,400,true);}}
  else if(e.st==='fire'){kalAim(e);
    if(pl.alive&&!e.hitDone)for(let i=1;i<e.path.length;i++)if(segDist(pl.x,pl.y,e.path[i-1][0],e.path[i-1][1],e.path[i][0],e.path[i][1])<6.5){e.hitDone=true;playerDamage(25);break;}
    if(e.tt<=0){e.st='idle';e.path=null;e.tt=[1.5,1.2,0.9][ph];}}
  else{e.shT-=dt*DF.fire;if(e.shT<=0&&e.st==='idle'&&(ph>0||e.live<=2)){e.shT=1.7;radial(e.x,e.y,ph===2?14:10,78,e.t,CRYB);}}};
function kalDie(e){S2.kal=null;S2.kalDone=true;FB.kick=1.4;shake(0.7);whiteFlash=Math.max(whiteFlash,0.45);flashCol='255,200,250';if(!sx('kal-break',1,1))noiseHit(0.8,0.3,3000,200);
  for(const m of e.mir)if(!m.dead){m.host=null;later(0.12*(1+m.idx),()=>{if(!m.dead){m.dead=true;explode(m.x,m.y,1.6,PAL_CRY);}});m.fx='kmirIdle';}
  for(let i=0;i<26;i++)CW.bits.push({x:e.x+rnd(-26,26),y:e.y+rnd(-26,26),vx:rnd(-190,130),vy:rnd(-190,90),r:rnd(0,TAU),vr:rnd(-9,9),s:rnd(0.2,0.7),v:i%4?'blk'+(i%3):'weak',t:-0.4});
  const x=e.x,y=e.y;for(let i=0;i<6;i++)later(i*0.09,()=>explode(x+rnd(-34,34),y+rnd(-34,34),2,PAL_CRY,i%2));
  G.score+=10000;popup(x-20,y-40,'+10000',C.gold);pups.push({x,y,type:'W',t:0,wi:2});if(G.bombs<3)pups.push({x:x+16,y:y+24,type:'B',t:0});}
NEB.kmirIdle=function(){};
function drawKal(){const e=S2.kal;if(!e||e.dead)return;const p=e.path;
  if(p){ctx.save();ctx.globalCompositeOperation='lighter';ctx.lineCap='round';ctx.lineJoin='round';
    const line=(w,c,a)=>{ctx.globalAlpha=a;ctx.strokeStyle=c;ctx.lineWidth=w;ctx.beginPath();ctx.moveTo(p[0][0],p[0][1]);for(const q of p)ctx.lineTo(q[0],q[1]);ctx.stroke();};
    if(e.st==='charge'){const lock=e.tt<0.5,k=1-e.tt/e.dur;ctx.setLineDash(lock?[]:[5,5]);ctx.lineDashOffset=-G.t*60;line(lock?1.6:1,lock?'#ff3d6e':'#ffb0f0',lock?0.6+0.35*Math.sin(G.t*40):0.55);ctx.setLineDash([]);
      const r=10+26*k;ctx.globalAlpha=0.4+0.5*k;ctx.drawImage(glow('#ff8fe4'),e.x-r,e.y-r,r*2,r*2);}
    else{const f=0.8+0.2*Math.random(),hue=(G.t*500)%360;line(15*f,'hsl('+hue+',90%,55%)',0.32);line(8*f,'hsl('+(hue+70)+',95%,65%)',0.6);line(2.6,C.white,0.95);
      for(let i=0;i<p.length-1;i++){const r=(i?13:22)*f;ctx.globalAlpha=0.9;ctx.drawImage(glow(C.white),p[i][0]-r,p[i][1]-r,r*2,r*2);if(i&&Math.random()<0.7)P(1,p[i][0],p[i][1],rnd(-150,150),rnd(-150,150),0.2,1.5,0,pick(['#ff8fe4','#7ff3ff',C.white]),4);}}
    ctx.restore();}
  if(e.tipT>0&&e.x<W-20)drawTip(e.x,e.y-34,e.tipT);}

/* ---------- stage results: how you did, a rank, and a bonus ---------- */
const RANKS=['S','A','B','C'],RANKC={S:C.gold,A:'#6dffa8',B:'#7ff3ff',C:'#d9c8ff'},RANKB={S:50000,A:25000,B:10000,C:0};
function stInit(){G.st={kill:0,esc:0,hits:0,deaths:0,t:0};G.res=null;}
function resMake(){const s=G.st;if(!s)return;const n=s.kill+s.esc,pc=n?Math.round(s.kill/n*100):100;
  const r=s.deaths===0&&s.hits<=2&&pc>=90?'S':s.deaths===0&&s.hits<=7&&pc>=75?'A':s.deaths<=1&&pc>=55?'B':'C';
  const kb=pc*100,cb=s.hits===0&&s.deaths===0?20000:0,rb=RANKB[r],k=stageIndex(G.stage)+'|'+OPT.diff;
  let best=false;if(!G.cheated){PROG.rank=PROG.rank||{};const o=PROG.rank[k];if(!o||RANKS.indexOf(r)<RANKS.indexOf(o)){PROG.rank[k]=r;best=!!o||r==='S';saveProg();}}
  G.score+=kb+cb+rb;G.res={t:-1.5,r,best,bonus:kb+cb+rb,snd:0,rows:[['Enemies destroyed',pc,'%'],['Hits taken',s.hits,cb?'  clean +20000':''],['Ships lost',s.deaths,''],['Rank bonus',rb,'']]};}
function resTick(dt){const R=G.res;if(!R)return;R.t+=dt;const line=Math.floor(R.t/0.6);
  if(R.t>=0&&line<4&&line>=R.snd){R.snd=line+1;sx('tally-line',1,1+line*0.06);}
  if(R.t>=0&&R.t<0.5&&Math.floor(R.t*18)!==Math.floor((R.t-dt)*18))sx('tally-tick',1,1);
  if(R.t>=2.7&&R.snd<9){R.snd=9;sx('rank-stamp',1,1);shake(0.35);rumble(0.7,0.5,160,true);if(R.r==='S')later(0.35,()=>sx('rank-top',1,1));}}
function rankOf(st){const v=(PROG.rank||{})[st+'|'+OPT.diff];return v||null;}
function drawResults(cy,solid){const R=G.res;if(!R||R.t<0)return;const a=Math.min(1,R.t/0.25);ctx.save();ctx.globalAlpha=a;const x=74,w=332,y=cy;
  ctx.fillStyle=solid?'rgba(8,4,24,.86)':'rgba(8,4,24,.72)';ctx.fillRect(x,y,w,104);ctx.strokeStyle='rgba(180,140,255,.55)';ctx.lineWidth=1;ctx.strokeRect(x+0.5,y+0.5,w-1,103);ctx.fillStyle=C.gold;ctx.fillRect(x,y,w,2);
  ctx.font=F8;ctx.textBaseline='middle';
  R.rows.forEach(([n,v,u],i)=>{const t=R.t-i*0.6;if(t<0)return;const k=Math.min(1,t/0.45),yy=y+18+i*17;ctx.textAlign='left';txt(n,x+12,yy,'#d9c8ff');ctx.textAlign='right';txt(Math.round(v*k)+(u.trim()==='%'?'%':''),x+226,yy,C.white);
    if(u.includes('clean')&&k>=1){ctx.textAlign='left';txt('Clean!',x+w-94,yy,C.gold);}});
  if(R.t>2.4){ctx.textAlign='left';txt('Total bonus',x+12,y+90,C.gold);ctx.textAlign='right';txt('+'+R.bonus,x+226,y+90,C.gold);}
  if(R.t>2.55){const k=clamp((R.t-2.55)/0.16,0,1),s=3-2*k,cx=x+w-48,yy=y+48+(R.rows[1][2]?12:0);ctx.translate(cx,yy);ctx.rotate(-0.12);ctx.scale(s,s);ctx.globalAlpha=a*k;
    ctx.globalCompositeOperation='lighter';ctx.drawImage(glow(RANKC[R.r]),-38,-38,76,76);ctx.globalCompositeOperation='source-over';ctx.font=F(32);ctx.textAlign='center';ctx.textBaseline='middle';txt(R.r,1,2,RANKC[R.r]);}
  ctx.restore();if(R.t>3.1&&R.best){ctx.font=F8;ctx.textAlign='center';ctx.textBaseline='middle';txt('Best yet!',x+w-48,y+90,RANKC[R.r]);}}

/* ---------- continues: three per game, back to the start of the stage you reached, for half your score ---------- */
function contTick(dt){const a=Math.ceil(G.contT);G.contT-=dt;if(G.contT<=0){contDecline();return;}if(Math.ceil(G.contT)!==a&&a<=10)sx('continue-tick',1,1+(10-a)*0.03);}
function contDecline(){G.contT=0;G.conts=0;G.overT=0;}
function doContinue(){const k={stage:G.stage,score:Math.floor(G.score/200)*100,conts:G.conts-1,wpow:Object.assign({},G.wpow),weapon:G.weapon,cheated:G.cheated,seen:G.seen};
  newGame(true);G.stage=k.stage;G.score=k.score;G.conts=k.conts;G.cheated=k.cheated;G.seen=k.seen||{};G.nextLife=(Math.floor(k.score/100000)+1)*100000;
  for(const w in k.wpow)G.wpow[w]=k.wpow[w];G.weapon=k.weapon;G.wpow[G.weapon]=Math.max(2,G.wpow[G.weapon]||1);G.power=G.wpow[G.weapon];G.stash=wNextStash();
  if(G.cheated&&CHEAT.full){G.power=5;G.speed=4;G.wpow={pulse:5,laser:5,wave:5,homing:5};G.stash=wNextStash();}
  banner('Stage '+G.stage,2);const t=stageTrack(G.stage);if(A.ctx)stopMusic(0.3);M.pos={};playMusic(t,Math.max(0,MUSIC[t].drop-0.05),0.05);
  Object.assign(pl,{x:-30,y:H/2,lx:-30,ly:H/2,enterT:0.7,inv:2.5});whiteFlash=1;flashCol='220,240,255';sx('continue-go',1,1);}
function drawContinue(){const n=Math.max(0,Math.ceil(G.contT)-1),f=1-(G.contT%1),s=1+0.5*Math.pow(1-Math.min(1,f*3),2);
  centerText('Continue?',62,16,C.gold);ctx.save();ctx.translate(W/2,H/2-12);ctx.scale(s,s);ctx.font=F(48);ctx.textAlign='center';ctx.textBaseline='middle';txt(String(n),2,3,n<=3?C.hot:C.white);ctx.restore();
  centerText('Stage '+G.stage+': '+STAGE_NAMES[stageIndex(G.stage)-1],H/2+38,8,'#d9c8ff');centerText('Keep half your score: '+String(Math.floor(G.score/200)*100).padStart(7,'0'),H/2+54,8,C.white);
  centerText('Continues left: '+G.conts,H/2+70,8,C.violet);
  if(((G.t*2)|0)%2===0)centerText(GP.active?'A: continue   B: give up':touchUI?'Tap to continue':'Space: continue   Esc: give up',H/2+92,8,C.gold);
  if(touchUI){ctx.font=F8;ctx.textAlign='left';ctx.textBaseline='middle';txt('< Give up',8,9,'#d9c8ff');}}

/* ---------- boss rush: every mini-boss and boss, one after another, against the clock ---------- */
const RUSH=[[1,'m'],[1,'b'],[2,'m'],[2,'b'],[3,'m'],[3,'b'],[4,'b'],[5,'m'],[5,'b']];
function rushOpen(){return !!(PROG.beat||CHEAT.on);}
function rushTime(t){return Math.floor(t/60)+':'+(t%60).toFixed(1).padStart(4,'0');}
function startRush(){newGame(true);G.practice=true;G.practiceStage=1;G.rush={i:0,t:0,wait:2.4,done:false};if(A.ctx)stopMusic(0.3);
  G.power=3;G.speed=2;G.wpow={pulse:3,laser:2,wave:2,homing:2};G.stash=wNextStash();if(CHEAT.on)G.cheated=true;banner('Boss rush!',2.2);sx('rush-next',1,1);
  Object.assign(pl,{x:-30,y:H/2,lx:-30,ly:H/2,enterT:0.7,inv:2.5});whiteFlash=1;flashCol='220,240,255';}
function rushGo(){const R=G.rush,[s,k]=RUSH[R.i],mv=G.stage!==s||R.i===0;
  if(mv){enemies.length=0;eb.length=0;tunReset();BS.on=false;BS.done=false;whiteFlash=1;flashCol='220,240,255';RINGS.push({r:0,col:'#3dfcff'},{r:40,col:'#ff3dd5'},{r:80,col:'#b6ff3d'});G.stage=s;G.stageT=0;G.haz=null;}
  G.pre=false;G.s1Pre=false;G.boss=null;G.mini=null;G.ending=false;G.miniDone=true;G.escT=4;G.bossDropT=8;pl.inv=Math.max(pl.inv,1.2);
  if(k==='m'){const t=stageTrack(s);playMusic(t,MUSIC[t].drop,0.2,0.6);spawnMini();}
  else if(s===4){G.stageT=1;bsSkip();}
  else{G.pre=true;G.preT=4;G.preClock=4;G.warned=false;playMusic(bossTrack(),4,0.3,0.8);}}
function rushTick(dt){const R=G.rush;if(R.done)return true;
  if(R.wait>0){R.wait-=dt;if(R.wait<=0)rushGo();return true;}
  R.t+=dt;if(G.stage===4)return false;   // the Dreadnought runs its own show
  if(G.pre){bossApproach(dt);return true;}
  if(G.boss&&!G.boss.entering&&!G.boss.dying){G.bossDropT-=dt;if(G.bossDropT<=0){G.bossDropT=rnd(24,27);let y=rnd(30,H-60);for(let k=0;k<6&&Math.abs(y-G.boss.y)<55;k++)y=rnd(30,H-60);bossDrop(W+10,y);}}
  return true;}
function rushNext(){const R=G.rush;if(!R||R.done)return;R.i++;eb.length=0;G.boss=null;G.pre=false;
  if(R.i<RUSH.length){R.wait=3.4;G.hp=Math.min(HP_MAX,G.hp+40);later(1.6,()=>{if(G.rush!==R||G.state!=='play')return;banner(R.i+' of '+RUSH.length+' down',1.6);sx('rush-next',1,1+R.i*0.03);});return;}
  R.done=true;G.ending=true;musicOff(3);banner('Boss rush complete!',3.4);sx('rank-top',1,1);
  if(!G.cheated){PROG.rush=PROG.rush||{};const o=PROG.rush[OPT.diff];if(!o||R.t<o){PROG.rush[OPT.diff]=Math.round(R.t*10)/10;R.best=true;saveProg();}}
  later(3.6,()=>{if(G.rush!==R)return;G.state='over';G.overT=0;G.practiceWin=true;});}
function extrasRows(){const L=[];if(PROG.done>0){const r=rankOf(practicePick);L.push(['stage','< Stage '+practicePick+': '+STAGE_NAMES[practicePick-1]+(r?' ['+r+']':'')+' >'],['go','Start practice']);}
  if(rushOpen()){const b=(PROG.rush||{})[OPT.diff];L.push(['rush','Boss rush'+(b?'  best '+rushTime(b):'')]);}L.push(['back','Back']);return L;}
function v41Tick(dt){cwUpdate(dt);if(G.st&&G.state==='play'&&!G.boss)G.st.t+=dt;resTick(dt);}
