/* ================= v4.3: the makeover - painted worlds, stage 5 set to its music, the Iron Express, 3D sound ================= */
const WA={};{const S=%WORLD%;
  for(const k in S){const o=S[k],im=new Image();im.lw=o.w;im.lh=o.h;WA[k]=im;im.onload=()=>{im.ok=true;waReady(k,im);};im.src=o.uri;}}
function waReady(k,im){
  if(/^pl\d$/.test(k))PLANETS[+k[2]]=im;
  if(/^rock\d$/.test(k))FGS[0][+k[4]]=im;
  if(ART[k]&&k.startsWith('tr_')){const c=toCanvas(im);ART[k].n=c;ART[k].w=whiteOf(c);}}
function waTile(k,f,y,a){const im=WA[k];if(!im||!im.ok)return false;const w=im.lw,x=-mod(G.scroll*f,w);ctx.globalAlpha=a===undefined?1:a;ctx.imageSmoothingEnabled=true;for(let i=x;i<W+10;i+=w)ctx.drawImage(im,i,y,w+0.4,im.lh);ctx.globalAlpha=1;return true;}
// the ground: textured rock, crystal, hive or plating instead of one flat colour, darker towards the bottom so the health bar stays clear
const GPAT={};
function ridgeFill(ly,f){if(Q<0.6&&ly===FAR)return;const th=bgTheme(),src=th===4||th===3?WA.gtex4:WALLTEX[th];if(!src||(src.naturalWidth===0))return;if(src===WA.gtex4&&!src.ok)return;
  const near=ly===NEAR,key=th;let p=GPAT[key];if(!p||p.src!==src){const pt=ctx.createPattern(src,'repeat');if(!pt)return;const w=src.naturalWidth||src.width;GPAT[key]=p={src,pt,s:128/w};}
  const ox=mod(G.scroll*f,128);p.pt.setTransform(new DOMMatrix([p.s,0,0,p.s,-ox,0]));ctx.globalAlpha=near?0.95:0.6;ctx.fillStyle=p.pt;ctx.fill();ctx.globalAlpha=1;
  const g=ctx.createLinearGradient(0,near?H-52:H-105,0,near?H:H-20);const c=['8,3,18','10,3,22','2,8,3','6,4,6','8,5,4'][th];g.addColorStop(0,'rgba('+c+',0)');g.addColorStop(1,'rgba('+c+','+(near?0.86:0.8)+')');ctx.fillStyle=g;ctx.fill();}
// drifting specks close to the camera: embers, crystal dust, spores, ice, ash
const DUST=[];for(let i=0;i<26;i++)DUST.push({x:Math.random()*W,y:Math.random()*H,z:0.4+Math.random()*0.9,p:Math.random()*TAU});
function drawDust(){const th=bgTheme(),c=[['#ffb07a','#ff6a5a'],['#ffd0ff','#a08cff'],['#c8ff70','#58a030'],['#cfe8ff','#7f9fd0'],['#ffb35a','#8a7a70']][th],n=Math.round(DUST.length*Q);ctx.save();ctx.globalCompositeOperation='lighter';
  for(let i=0;i<n;i++){const d=DUST[i],x=mod(d.x-G.scroll*(0.5+d.z*0.9),W+20)-10,y=mod(d.y+(th===1?0:th===2?-6:7)*G.t*d.z+Math.sin(G.t*0.9+d.p)*7,H);ctx.globalAlpha=(0.22+0.2*Math.sin(G.t*2.4+d.p*3))*d.z;ctx.fillStyle=c[i&1];const s=d.z*1.3;ctx.fillRect(x,y,s*(1+d.z*0.8),s);}ctx.restore();}

/* ---------- 3D sound: sounds come from where they happen, and each stage has its own echo ---------- */
let SNDX=null;
const ROOM={1:[0.7,0.07,2600],2:[2.3,0.30,6500],3:[1.1,0.20,1500],4:[0.5,0.05,3000],5:[1.7,0.24,4200]};let roomOn=0;
function roomTick(){const ac=A.ctx;if(!ac||!A.master)return;const st=G.state==='play'?stageIndex(G.stage):1;if(!A.send){A.send=ac.createGain();A.rev=ac.createConvolver();A.master.connect(A.send);A.send.connect(A.rev);A.rev.connect(ac.destination);A.send.gain.value=0;}
  if(st===roomOn)return;roomOn=st;const [len,wet,cut]=ROOM[st]||ROOM[1],n=Math.floor(ac.sampleRate*len),b=ac.createBuffer(2,n,ac.sampleRate);
  for(let c=0;c<2;c++){const d=b.getChannelData(c);let lp=0;const k=1-Math.exp(-TAU*cut/ac.sampleRate),pre=Math.floor(ac.sampleRate*(st===2?0.035:0.015));for(let i=pre;i<n;i++){const t=(i-pre)/(n-pre);lp+=((nativeRng()*2-1)-lp)*k;d[i]=lp*Math.pow(1-t,3.2);}
    if(st===2||st===5)for(let e=1;e<5;e++){const i=Math.floor(ac.sampleRate*(0.045*e+0.011*c*e));if(i<n)d[i]+=0.5/e;}}
  const t=ac.currentTime;A.send.gain.setTargetAtTime(0,t,0.03);setTimeout(()=>{try{A.rev.buffer=b;A.send.gain.setTargetAtTime(wet,ac.currentTime,0.1);}catch(e){}},160);}
function panNode(){const ac=A.ctx,x=SNDX!==null?SNDX:CUR_E&&!CUR_E.dead?CUR_E.x:null;if(x===null||!ac.createStereoPanner)return A.master;const p=ac.createStereoPanner();p.pan.value=clamp((x-W/2)/(W/2),-1,1)*0.6;p.connect(A.master);return p;}

/* ---------- Stage 5 running order, locked to Final Battle (the full track) ----------
   factory waves -> The Crane -> blast door -> assembly hall with stamping presses -> the foundry -> the Iron Express -> Titan Prime */
const S5={track:'stage5',DROP:14.662,MINI:29.3,DOOR:46.8,FOUNDRY:76.1,TRAIN:105.0,END:134.6,W:null,wi:0};
MUSIC.stage5.src='music/full/stage5.mp3';MUSIC.stage5.ls=111.2;MUSIC.stage5.le=134.6;
function s5On(){return G.stage===5&&!!MUSIC.stage5;}
function s5Reset(){S5.W=null;S5.wi=0;Object.assign(TR,{on:false,x:0,list:[],wr:[],leave:false,done:false,v:0,horn:0});}
const S5W_=()=>{const d=diff(),
    line=(n,y,amp)=>{for(let i=0;i<n;i++)E('drone',W+20+i*26,y,{baseY:y,amp,freq:2.6,phase:i*0.6,spd:80+8*d});},
    vee=y=>{for(let i=0;i<5;i++){const o=i-2;E('drone',W+20+Math.abs(o)*20,y+o*18,{baseY:y+o*18,amp:6,freq:2,phase:0,spd:85+8*d});}},
    sw=(n,y)=>{for(let i=0;i<n;i++)E('swarm',W+10+i*16,y,{baseY:y,amp:10,freq:3,phase:-i*0.35,spd:112});},
    gun=ys=>ys.forEach((y,i)=>E('gunner',W+20+i*30,y,{stopX:390-i*42,spd:90,hold:4.2,leaving:false})),
    hulk=y=>E('heavy',W+30,y,{spd:24,baseY:y}),
    shield=ys=>ys.forEach((y,i)=>E('shield',W+40+i*55,y,{baseY:y,spd:26})),
    layer=top=>E('minelayer',W+50,top?48:H-86,{baseY:top?48:H-86,spd:52,fireT:0.8}),
    snake=(n,y)=>{for(let i=0;i<n;i++)fxE('snake',0,'small',1.5,120,W+8+i*16,y,{baseY:y,ph:-i*0.45,fac:0});},
    swoop=top=>{for(let i=0;i<4;i++)fxE('swoop',0,'swoop',2,150,W+10+i*26,top?30:H-70,{st:0,top,fac:0});};
  return [
    [17,()=>line(5,95,16)],[20,()=>sw(5,150)],[22.6,()=>gun([80,165])],[26.4,()=>swoop(true)],
    [36.5,()=>vee(120),1],[40.5,()=>shield([110]),1],[43.6,()=>sw(6,95),1],
    [55,()=>line(5,130,22)],[58.2,()=>gun([90])],[61.6,()=>layer(true)],[64.6,()=>sw(6,150)],[67.6,()=>shield([85,165])],[71.6,()=>snake(7,110)],
    [77.6,()=>gun([70,150])],[81.4,()=>swoop(false)],[83.8,()=>hulk(115)],[87.6,()=>sw(6,80)],[90.4,()=>layer(false)],[93.6,()=>vee(110)],[96.4,()=>gun([80,130])],[99.6,()=>swoop(true)],
    [109.5,()=>line(4,70,12)],[117,()=>sw(5,75)],[124,()=>swoop(true)]];};
function s5Script(T){if(!S5.W)S5.W=S5W_();while(S5.wi<S5.W.length&&T>=S5.W[S5.wi][0]){const w=S5.W[S5.wi++];if(T-w[0]>1.5||(w[2]===1&&G.mini&&!G.mini.dead))continue;if(G.state==='play')w[1]();}}
function s5Tick(dt){const T=sxClock(S5);
  if(T>=S5.END){if(G.mini&&!G.mini.dead)G.mini.leaving=true;if(TR.on)TR.leave=true;G.pre=true;G.preT=0;G.preClock=0;G.warned=false;playMusic(bossTrack(),0,1.2,2.5);return true;}
  hazardTick(dt);
  if(T<S5.DOOR){if(sxMini(dt,T,S5.MINI))return true;s5Script(T);return true;}
  if(G.mini&&!G.mini.dead&&!G.mini.leaving)G.mini.leaving=true;
  if(!FL.door&&FL.act===1){FL.door=E('r_door',W+190,H/2-10,{fx:'door'});banner('Breach the blast door!',2.6);sx('door-alarm',1,1);}
  if(FL.door&&!FL.opened&&(FL.door.dead||FL.door.dying||FL.door.hp<=0))flOpenDoor();
  if(FL.door&&!FL.opened){if(T>S5.FOUNDRY-8&&!FL.door.dead)kill(FL.door);S5.wi=Math.max(S5.wi,0);s5Skip(T);return true;}
  if(T>=S5.FOUNDRY)flAct3();
  if(T>=S5.TRAIN&&!TR.on&&!TR.done&&T<S5.END-14)trStart();
  s5Script(T);return true;}
function s5Skip(T){if(!S5.W)S5.W=S5W_();while(S5.wi<S5.W.length&&T>=S5.W[S5.wi][0])S5.wi++;}

/* ---------- the Iron Express: an armoured train you overhaul from behind. Break it wagon by wagon; fuel tanks take their neighbours with them ---------- */
const TR={on:false,x:0,list:[],wr:[],leave:false,done:false,v:0,horn:0},TR_GAP=86,TR_Y=H-76,TR_RAIL=H-48;
const TR_SET=['gun','tank','pod','gun','crew','tank','pod','gun','loco'];
for(const k of ['gun','tank','pod','crew','loco']){ART['tr_'+k]={dw:85,dh:53,cr:0,core:[0,0],gc:'#ff9a3d',pal:[C.white,'#ffb35a','#ff5a2a']};}
Object.assign(DEF,{tr_gun:{hp:36,score:1500,pw:2.6,drop:0},tr_tank:{hp:20,score:1000,pw:3.6,drop:0},tr_pod:{hp:36,score:1500,pw:2.6,drop:0},tr_crew:{hp:42,score:2000,pw:2.8,drop:0},tr_loco:{hp:140,score:10000,pw:4.5,drop:0}});
function trStart(){TR.on=true;TR.leave=false;TR.x=W+60;TR.v=0;TR.wr.length=0;TR.list=TR_SET.map((k,i)=>E('tr_'+k,W+100+i*TR_GAP,TR_Y,{fx:'tr',i,k,hw:36,hh:k==='tank'?18:20,ang:Math.PI,ft:1.6+i*0.37,rec:0,smoke:0,rot:0}));
  banner('The Iron Express',2.6);sx('train-horn',1,1);later(1.2,()=>{if(TR.on)showToast('Shoot the fuel tanks!');});}
NEB.tr=function(e,dt,d){if(!TR.on){e.dead=true;return;}
  e.x=TR.x+e.i*TR_GAP+TR_GAP/2;e.y=TR_Y+Math.sin(G.t*23+e.i*1.7)*0.5;if(e.rec>0)e.rec-=dt*5;
  if(e.x<-80){e.dead=true;return;}const f=e.hp/e.max;if(f<0.6&&Math.random()<(1-f)*0.5*Q)P(2,e.x+rnd(-26,26),e.y-14,-90,-22,1.1,2,8,null,0.4);
  if(e.k==='loco'){e.smoke-=dt;if(e.smoke<=0&&e.x<W+60){e.smoke=0.09;P(2,e.x+24,e.y-26,-130,-30,1.3,3,11,null,0.5);}}
  if(G.state!=='play'||e.x>W-6||e.x<60||TR.leave)return;
  if(e.k==='gun'||e.k==='loco'){const px=e.x-7,py=e.y-11,t=Math.atan2(pl.y-py,pl.x-px);let q=t-e.ang;q=Math.atan2(Math.sin(q),Math.cos(q));e.ang+=clamp(q,-1.6*dt,1.6*dt);}
  e.ft-=dt*DF.fire;
  if(e.k==='gun'&&e.ft<=0){e.ft=2.1;const m=[e.x-7+Math.cos(e.ang)*32,e.y-11+Math.sin(e.ang)*32];for(let k=0;k<3;k++)later(k*0.11,()=>{if(e.dead||!TR.on)return;e.rec=1;shootE(m[0],m[1],Math.cos(e.ang)*140,Math.sin(e.ang)*140,'#ffb43d');P(0,m[0],m[1],0,0,0.1,9,3,'#ffe08a');SNDX=e.x;sx('train-gun',0.8,rnd(0.95,1.05));SNDX=null;});}
  if(e.k==='pod'&&e.ft<=0){e.ft=3.2;for(let k=0;k<2;k++)later(k*0.25,()=>{if(e.dead||!TR.on)return;const x=e.x-24+k*20,y=e.y-20,a=-1.9;eb.push({x,y,vx:Math.cos(a)*120,vy:Math.sin(a)*120,r:3,dead:false,col:'#ff7a3d',m:true,s:'rocket',ho:1.1,dk:0.7});P(2,x,y,-20,-30,0.8,2,8,null,0.5);SNDX=e.x;sx('enemy-missile',0.9,1);SNDX=null;});}
  if(e.k==='crew'&&e.ft<=0){e.ft=3.4;const y=70+((e.t*37)%60);for(let k=0;k<3;k++)later(k*0.2,()=>{if(!e.dead&&TR.on)E('swarm',e.x-10,e.y-20,{baseY:y+k*16,amp:14,freq:3,phase:-k*0.4,spd:95});});sx('carrier-launch',0.8,0.9);}
  if(e.k==='loco'&&e.ft<=0){e.ft=1.7;for(let k=-1;k<=1;k++){const a=e.ang+k*0.24;shootE(e.x+20+Math.cos(a)*20,e.y-6,Math.cos(a)*125,Math.sin(a)*125,'#ff9a3d');}SNDX=e.x;sx('train-gun',1,0.8);SNDX=null;}};
function trTick(dt){
  for(let i=TR.wr.length-1;i>=0;i--){const w=TR.wr[i];w.t+=dt;w.x-=(60+w.t*190)*dt;w.y+=w.t*26*dt;w.r-=w.vr*dt;if(Math.random()<0.6*Q)P(w.t%0.2<0.1?0:2,w.x+rnd(-20,20),w.y-8,-60,-40,0.7,4,9,C.ember,0.5);if(w.x<-90)TR.wr.splice(i,1);}
  if(!TR.on)return;const live=TR.list.filter(e=>!e.dead);
  if(!live.length){TR.on=false;TR.done=true;return;}
  if(TR.leave){TR.v+=210*dt;TR.x+=TR.v*dt;if(TR.x+live[0].i*TR_GAP>W+120){for(const e of live)e.dead=true;TR.on=false;TR.done=true;}}
  else{const want=(live.length===1&&live[0].k==='loco'?300:262)-live[0].i*TR_GAP,dx=want-TR.x;TR.x+=clamp(dx*1.6,-190,190)*dt;}
  if(G.state==='play'&&Math.random()<0.4*Q)P(1,TR.x+rnd(0,8)+live[0].i*TR_GAP+20,TR_RAIL-2,-rnd(120,240),-rnd(10,60),0.25,1.2,0,C.gold,3);}
function trDie(e){SNDX=e.x;TR.wr.push({x:e.x,y:e.y,k:e.k,t:0,r:0,vr:rnd(0.12,0.3)});shake(e.k==='tank'?0.5:0.3);spawnFragsAt(e);
  if(e.k==='tank'){FB.kick=1.2;whiteFlash=Math.max(whiteFlash,0.3);flashCol='255,190,110';sx('train-tank',1,1);for(let i=0;i<7;i++)later(i*0.05,()=>explode(e.x+rnd(-45,45),e.y+rnd(-26,8),rnd(1.6,3),e.pal,i%2));
    for(const q of TR.list)if(!q.dead&&Math.abs(q.i-e.i)===1)later(0.22,()=>{if(q.dead||!TR.on)return;q.hp-=q.k==='loco'?20*hpScale():60*hpScale();q.flash=0.2;if(q.hp<=0)kill(q);});popup(e.x-26,e.y-40,'Chain blast!',C.gold);
    if(pl.alive&&Math.hypot(pl.x-e.x,pl.y-e.y)<46)playerDamage(20);}
  if(e.k==='loco'){FB.kick=1.6;whiteFlash=Math.max(whiteFlash,0.5);flashCol='255,210,150';shake(0.8);sx('train-tank',1,0.7);for(let i=0;i<12;i++)later(i*0.09,()=>explode(e.x+rnd(-50,50),e.y+rnd(-34,12),rnd(1.5,3.2),e.pal,i%3));G.score+=15000;banner('Iron Express destroyed!',2.6);popup(e.x-20,e.y-46,'+15000',C.gold);pups.push({x:e.x-30,y:e.y-50,type:'W',t:0,wi:0},{x:e.x,y:e.y-60,type:'L',t:0});}
  else if(e.k==='crew')pups.push({x:e.x,y:e.y-30,type:'W',t:0,wi:1});SNDX=null;}
function spawnFragsAt(e){for(let i=0;i<7;i++){const p=P(4,e.x+rnd(-30,30),e.y+rnd(-16,8),rnd(-220,60),rnd(-230,-60),rnd(0.8,1.5),rnd(3,6),0,pick(['#3b3a46','#868690','#b05c20','#e08c30']),0.6);if(p){p.vr=rnd(-12,12);p.trail=1;p.g=320;}}}
function drawRail(){if(!TR.on&&!TR.wr.length)return;const a=1,s=G.t*330;ctx.save();ctx.globalAlpha=a;   // a viaduct racing past underneath
  ctx.fillStyle='#07060a';ctx.fillRect(-20,TR_RAIL,W+40,5);ctx.fillStyle='#868690';ctx.fillRect(-20,TR_RAIL,W+40,1);ctx.fillStyle='#25242e';ctx.fillRect(-20,TR_RAIL+5,W+40,3);
  for(let x=-mod(s,14);x<W+20;x+=14){ctx.fillStyle='#14131a';ctx.fillRect(x,TR_RAIL+1,6,3);}
  for(let x=-mod(s*0.98,120);x<W+60;x+=120){ctx.fillStyle='#0b0a0f';ctx.fillRect(x,TR_RAIL+8,20,90);ctx.fillStyle='#25242e';ctx.fillRect(x,TR_RAIL+8,3,90);ctx.fillRect(x-8,TR_RAIL+7,36,4);}
  ctx.restore();}
function drawTrain(){if(!TR.on&&!TR.wr.length)return;drawRail();ctx.save();ctx.imageSmoothingEnabled=true;
  for(const w of TR.wr){const a=ART['tr_'+w.k];if(!a.n)continue;ctx.save();ctx.translate(w.x,w.y);ctx.rotate(w.r);ctx.drawImage(a.n,-42.5,-26.5,85,53);ctx.globalAlpha=0.62;ctx.drawImage(tintOf(a.n,'#120604'),-42.5,-26.5,85,53);ctx.restore();}
  if(TR.on){const L=TR.list.filter(e=>!e.dead);for(let i=0;i<L.length;i++){const e=L[i];if(e.x>W+60)continue;if(L[i+1]&&L[i+1].i===e.i+1){ctx.fillStyle='#25242e';ctx.fillRect(e.x+38,e.y+12,12,3);}
    const a=ART['tr_'+e.k];if(!a.n)continue;ctx.drawImage(a.n,e.x-42.5,e.y-26.5,85,53);
    if((e.k==='gun')&&WA.tr_barrel.ok){ctx.save();ctx.translate(e.x-7,e.y-11);ctx.rotate(e.ang+Math.PI);ctx.drawImage(WA.tr_barrel,-34+e.rec*4,-4,36,8);ctx.restore();}
    const dm=1-e.hp/e.max;if(dm>0.35){ctx.globalAlpha=(dm-0.35)*0.9;ctx.drawImage(tintOf(a.n,'#1a0503'),e.x-42.5,e.y-26.5,85,53);ctx.globalAlpha=1;}
    if(e.flash>0){ctx.globalAlpha=0.5;ctx.drawImage(a.w,e.x-42.5,e.y-26.5,85,53);ctx.globalAlpha=1;}
    ctx.globalCompositeOperation='lighter';
    if(e.k==='tank'){const r=26+5*Math.sin(G.t*7);ctx.globalAlpha=0.25+0.12*Math.sin(G.t*7);ctx.drawImage(glow('#ff7a3d'),e.x-r,e.y-4-r*0.7,r*2,r*1.4);}
    if(e.k==='loco'){ctx.globalAlpha=0.8;ctx.drawImage(glow('#ffe08a'),e.x+18,e.y-16,38,38);}
    ctx.globalAlpha=1;ctx.globalCompositeOperation='source-over';}}
  ctx.restore();}
Object.assign(INTRO,{tr_gun:'Iron Express'});
for(const k of ['tank','pod','crew','loco'])INTRO['tr_'+k]=undefined;
try{document.fonts.load('8px "Press Start 2P"');}catch(e){}
