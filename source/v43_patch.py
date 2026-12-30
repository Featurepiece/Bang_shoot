# v4.3: the makeover. Apply to v4.1 AFTER hd_art.py has rebuilt the pictures.
import sys,json,os,re
P=sys.argv[1];OUT=sys.argv[2];D=os.path.dirname(os.path.abspath(__file__))
s=open(P).read()
def rep(a,b,n=1):
    global s
    c=s.count(a)
    if c!=n: raise SystemExit(f'expected {n} got {c}: {a[:110]}')
    s=s.replace(a,b)
js=open(D+'/worlds/v43.js').read().replace('%WORLD%',open(D+'/worlds/world_art.json').read())
i=s.rindex('try{initAudio();}catch(e){}');s=s[:i]+js+'\n'+s[i:]
# sounds: the v4.1 set at full quality plus the train
j=json.load(open(D+'/sound-effects/made-in-code/sounds3.json'))
s,n=re.subn(r'Object\.assign\(SFX_SRC,\{"crystal-chip".*?\}\);   // v4\.1',lambda m:'Object.assign(SFX_SRC,'+json.dumps(j)+');   // v4.1',s,flags=re.S);assert n==1
rep('const SV={"crystal-chip":','const SV={"train-horn":0.8,"train-gun":0.5,"train-tank":0.95,"crystal-chip":')
rep("const SFXB={},SFX_CAP={","const SFXB={},SFX_CAP={'train-gun':3,'train-tank':2,'train-horn':1,")
rep("src.connect(g);g.connect(A.master);src.start();\n  const v={s:src,g};","src.connect(g);g.connect(panNode());src.start();\n  const v={s:src,g};")
rep("function explode(x,y,pw,pal,quiet){","function explode(x,y,pw,pal,quiet){const o=SNDX;SNDX=x;explode_(x,y,pw,pal,quiet);SNDX=o;}\nfunction explode_(x,y,pw,pal,quiet){")
rep("function v41Tick(dt){cwUpdate(dt);","function v41Tick(dt){trTick(dt);roomTick();cwUpdate(dt);")
# backgrounds at three times the old resolution
rep("function mkTile(w,h,fn){const c=mk(w,h),g=c.getContext('2d');for(const dx of [-w,0,w]){seed=7+w+h;g.save();g.translate(dx,0);","function mkTile(w,h,fn){const R=3,c=mk(w*R,h*R),g=c.getContext('2d');c.lw=w;c.lh=h;for(const dx of [-w,0,w]){seed=7+w+h;g.save();g.scale(R,R);g.translate(dx,0);")
rep("function tileAt(img,f,y,alpha){const x=-mod(G.scroll*f,img.width);ctx.globalAlpha=alpha==null?1:alpha;ctx.drawImage(img,x,y);ctx.drawImage(img,x+img.width,y);",
    "function tileAt(img,f,y,alpha){const w=img.lw||img.width,h=img.lh||img.height,x=-mod(G.scroll*f,w);ctx.globalAlpha=alpha==null?1:alpha;ctx.imageSmoothingEnabled=true;ctx.drawImage(img,x,y,w,h);ctx.drawImage(img,x+w,y,w,h);")
rep("y:top?-img.height*s*0.35:H-img.height*s*0.62,","y:top?-(img.lh||img.height)*s*0.35:H-(img.lh||img.height)*s*0.62,")
rep("ctx.translate(o.x,o.y+(o.flip?o.img.height*o.s:0));ctx.scale(o.s,o.flip?-o.s:o.s);ctx.globalAlpha=0.8;ctx.drawImage(o.img,0,0);",
    "ctx.translate(o.x,o.y+(o.flip?(o.img.lh||o.img.height)*o.s:0));ctx.scale(o.s,o.flip?-o.s:o.s);ctx.globalAlpha=0.85;ctx.imageSmoothingEnabled=true;ctx.drawImage(o.img,0,0,o.img.lw||o.img.width,o.img.lh||o.img.height);")
rep("mod(W*0.15-G.scroll*0.07,W+400)-200,62);","mod(W*0.15-G.scroll*0.07,W+400)-200,62,170,44);")
# painted skies, planets, mountains, city, hive
rep("  const bgw=th===0?s1Backdrop():0;\n","  if(th<4)waTile('sky'+th,[0.05,0.06,0.05,0.04][th],0,[0.9,0.7,0.85,1][th]*(0.9+0.1*bp));\n  const bgw=th===0?s1Backdrop():0;\n")
rep("ctx.drawImage(PLANET,mod(W*0.6-G.scroll*0.03,W+240)-120,18,130,130);","ctx.drawImage(PLANETS[0],mod(W*0.6-G.scroll*0.03,W+240)-120,18,130,130);")
rep("tileAt(BGT[2].membrane,0.12,0,0.75+0.35*bp);","if(!waTile('memb2',0.12,0,0.62+0.2*bp))tileAt(BGT[2].membrane,0.12,0,0.75+0.35*bp);")
rep("if(th===0){if(bgw<0.99)tileAt(BGT[0].city,0.35,0,(0.9+0.1*bp)*(1-bgw));","if(th===0){if(bgw<0.99){waTile('mtn0',0.16,H-150,0.95*(1-bgw));if(!waTile('city0',0.35,0,1-bgw))tileAt(BGT[0].city,0.35,0,1-bgw);}")
rep("else if(th===2){tileAt(BGT[2].ribs,0.35,0);","else if(th===2){if(!waTile('ribs2',0.35,0,1))tileAt(BGT[2].ribs,0.35,0);")
rep("ctx.lineTo(W+20,H+20);ctx.closePath();ctx.fillStyle=fill;ctx.fill();\n  ctx.beginPath();for(let x=-20;x<=W+20;x+=4){const y=H-hAt(ly,x+G.scroll*f);","ctx.lineTo(W+20,H+20);ctx.closePath();ctx.fillStyle=fill;ctx.fill();ridgeFill(ly,f);\n  ctx.beginPath();for(let x=-20;x<=W+20;x+=4){const y=H-hAt(ly,x+G.scroll*f);")
rep("  drawTunnel();drawCW();drawGates();","  drawTunnel();drawTrain();drawCW();drawGates();")
rep("  drawForeground();\n  feedbackPass();","  drawDust();drawForeground();\n  feedbackPass();")
# the train is drawn as a whole, behind its explosions
rep("  if(e.type==='bs_gun'){drawGun(e);return;}\n","  if(e.type.startsWith('tr_'))return;\n  if(e.type==='bs_gun'){drawGun(e);return;}\n")
rep("  if(e.type==='kal')kalDie(e);","  if(e.type==='kal')kalDie(e);\n  if(e.type.startsWith('tr_'))trDie(e);")
# stage 5 running order
rep("  if(s2On()&&s2Tick(dt))return;\n","  if(s2On()&&s2Tick(dt))return;\n  if(s5On()&&s5Tick(dt))return;\n")
rep("function sxCur(){return s2On()?S2:","function sxCur(){return s5On()?S5:s2On()?S2:")
rep("function sxReset(){G.sxc=0;s2Reset();","function sxReset(){G.sxc=0;s2Reset();s5Reset();")
rep("  if(cfg===S2)c=miniHold(","  if(cfg===S5)c=miniHold(c,{A:S5.MINI,B:S5.DOOR,track:'stage5',DROP:S5.DROP});\n  if(cfg===S2)c=miniHold(")
rep("else if(s2On())sxSeek(S2,S2.END-1);","else if(s5On())sxSeek(S5,S5.END-1);else if(s2On())sxSeek(S2,S2.END-1);",2)
rep("function carryClock(){if(s2On())return sxClock(S2);","function carryClock(){if(s2On())return sxClock(S2);if(s5On())return sxClock(S5);")
rep("5:[[14,'W'],[34,'S'],[50,'W'],[68,'B'],[82,'W'],[94,'W']]","5:[[24,'W'],[42,'S'],[57,'W'],[70,'B'],[80,'W'],[92,'W'],[103,'W']]")
rep("if(FL.act===3&&!G.boss&&!G.pre&&G.state==='play'){FL.dripT-=dt;","if(FL.act===3&&!TR.on&&!G.boss&&!G.pre&&G.state==='play'){FL.dripT-=dt;")
# enemy guide
rep(" [5,'titan','Titan Prime',"," [5,'tr_gun','Iron Express','An armoured train. Overhaul it wagon by wagon: turrets, rocket racks and crew cars that launch swarmers. Shoot a fuel tank and the blast takes its neighbours. The engine is last.',['shot','msl'],'Set piece'],\n [5,'titan','Titan Prime',")
rep("const GAME_VERSION='4.1';","const GAME_VERSION='4.3';")
open(OUT,'w').write(s);print('OK',len(s))
