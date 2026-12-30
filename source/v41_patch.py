# v4.1: Stage 2 rebuilt (running order, crystal walls, the Kaleidoscope, new crystal graphics), stage results with ranks,
# continues, boss rush, longer stage 5, stage 1 gaps filled, 13 new sounds, the pixel font built in.
import sys,json,os,re,base64
P=sys.argv[1] if len(sys.argv)>1 else 'test.html'
D=os.path.dirname(os.path.abspath(__file__))
s=open(P).read()
def rep(a,b,n=1):
    global s
    c=s.count(a)
    if c!=n: raise SystemExit(f'expected {n} got {c}: {a[:110]}')
    s=s.replace(a,b)
js=open(D+'/stage2-build/v41.js').read().replace('%ART%',open(D+'/stage2-build/crystal_art.json').read())
i=s.rindex('try{initAudio();}catch(e){}');s=s[:i]+js+'\n'+s[i:]
# font: built in, so the text never depends on the internet
s,n=re.subn(r'<link rel="preconnect"[^\n]*\n<link rel="preconnect"[^\n]*\n<link href="https://fonts[^\n]*\n','',s);assert n==1
rep('<style>\n','<style>\n@font-face{font-family:"Press Start 2P";src:url(data:font/woff2;base64,'+base64.b64encode(open(D+'/stage2-build/press-start-2p.woff2','rb').read()).decode()+') format("woff2");font-display:block}\n')
# sounds
rep("Object.assign(SFX_SRC,SFX2);","Object.assign(SFX_SRC,SFX2);\nObject.assign(SFX_SRC,"+open(D+'/sound-effects/made-in-code/sounds3.json').read()+");   // v4.1 (source/sound-effects/made-in-code/synth3.py)")
rep('const SV={','const SV={"crystal-chip":0.26,"crystal-shatter":0.6,"mirror-ping":0.4,"prism-charge":0.55,"prism-fire":0.75,"kal-break":0.95,"tally-tick":0.3,"tally-line":0.4,"rank-stamp":0.85,"rank-top":0.6,"continue-tick":0.55,"continue-go":0.65,"rush-next":0.6,')
rep("const SFXB={},SFX_CAP={","const SFXB={},SFX_CAP={'crystal-chip':4,'crystal-shatter':4,'kal-break':1,'tally-tick':2,'prism-charge':1,'prism-fire':1,")
# stage 2: clock, reset, director, seeking
rep("  if(cfg===HV)c=miniHold(","  if(cfg===S2)c=miniHold(c,{A:S2.MINI,B:S2.WALLS,track:'stage2',DROP:S2.DROP});\n  if(cfg===HV)c=miniHold(")
rep("function sxReset(){G.sxc=0;","function sxReset(){G.sxc=0;s2Reset();")
rep("function sxCur(){return G.stage===3","function sxCur(){return s2On()?S2:G.stage===3")
rep("  if(s1On()&&s1Tick(dt))return;\n","  if(s1On()&&s1Tick(dt))return;\n  if(s2On()&&s2Tick(dt))return;\n")
rep("else if(G.stage===3&&MUSIC.stage3h)sxSeek(HV,HV.END-1);","else if(s2On())sxSeek(S2,S2.END-1);else if(G.stage===3&&MUSIC.stage3h)sxSeek(HV,HV.END-1);",2)
rep("function carryClock(){","function carryClock(){if(s2On())return sxClock(S2);")
rep("2:[[16,'W'],[32,'D'],[48,'W'],[60,'W']]","2:[[13,'W'],[34,'D'],[57,'W'],[97,'S'],[108,'W'],[118,'W']]")
# stage 2 hooks: shots, drawing, kills, bombs
rep("    if(HV.walls&&!b.dead&&hvWallHit(b.x,b.y)){","    if(CW.list.length&&!b.dead&&cwShot(b))b.dead=true;\n    if(HV.walls&&!b.dead&&hvWallHit(b.x,b.y)){")
rep("  drawTunnel();drawGates();","  drawTunnel();drawCW();drawGates();")
rep("  drawFrags();\n  drawDrone();","  drawFrags();drawKal();\n  drawDrone();")
rep("  if(e.type==='ring')ringDie(e);","  if(e.type==='ring')ringDie(e);\n  if(e.type==='kal')kalDie(e);\n  if(e.type==='kmir')sx('crystal-shatter',1,0.9);\n  if(G.st&&!e.isBoss&&e.score>=60&&e.fx!=='rock'&&e.fx!=='crys')G.st.kill++;")
rep("  pl.inv=Math.max(pl.inv,1.5);\n}","  for(const c of CW.list)if(c.X-G.scroll<W+10)c.bl.forEach((q,i)=>{if(!q.dead)later(rnd(0,0.3),()=>cwBreak(c,i));});\n  pl.inv=Math.max(pl.inv,1.5);\n}")
# stage 2 scenery and all three tunnel walls
rep("tileAt(BGT[1].spires,0.35,0);","drawSpires('floor',0.35);")
rep("tileAt(BGT[1].ceil,1,0);}","drawSpires('ceil',0.7);}")
rep("wallPat[th]=ctx.createPattern(WALLTEX[th],'repeat');","wallPat[th]=wallPattern(th);")
rep("const fill=['#150b26','#180830','#061408'][th],rim=","const fill=['#150b26','#180830','#061408'][th],rim=")
# results
rep("  banner('Stage 1',2);\n  if(noMusic)return;","  stInit();banner('Stage 1',2);\n  if(noMusic)return;")
rep("G.stage++;G.stageT=0;G.spawnT=0.8;","G.stage++;G.stageT=0;G.spawnT=0.8;stInit();")
rep("const RUNUP=14.2,BRIEF=11;","const RUNUP=19.0,BRIEF=11;   // after a boss: results for 8 s, then the next stage's briefing")
rep("later(3.5,()=>{if(G.clearT>0)briefPad(true);});banner('Stage clear',3.4);","later(8.3,()=>{if(G.clearT>0)briefPad(true);});banner('Stage clear',3.4);resMake();")
rep("function practiceDone(){G.ending=true;","function practiceDone(){if(G.rush){rushNext();return;}resMake();G.ending=true;")
rep("  drawStageCard();\n","  drawStageCard();if(G.state==='play'&&G.clearT>BRIEF)drawResults(H/2-16);\n")
rep("G.hp=Math.max(0,(G.hp===undefined?HP_MAX:G.hp)-amount*k);G.hurtT=0;","G.hp=Math.max(0,(G.hp===undefined?HP_MAX:G.hp)-amount*k);G.hurtT=0;if(G.st)G.st.hits++;")
rep("  G.lives--;G.power=Math.max(1,G.power-1);","  if(G.st)G.st.deaths++;\n  G.lives--;G.power=Math.max(1,G.power-1);")
rep("||e.y<-60||e.y>H+60))e.dead=true;","||e.y<-60||e.y>H+60)){e.dead=true;if(e.x<0&&G.st&&e.score>=60&&!e.rear&&e.fx!=='rock'&&e.fx!=='crys'&&e.type!=='kmir')G.st.esc++;}")
rep("  if(G.state==='play'){updatePlayer(dt);director(dt);","  v41Tick(dt);\n  if(G.state==='play'){updatePlayer(dt);director(dt);")
rep("    centerText('Score '+String(G.score).padStart(7,'0')+' (not saved)',H/2-6,8,C.white);\n    if(G.overT>1&&((G.t*2)|0)%2===0)centerText(GP.active?'A: go again   B: extras':touchUI?'Tap to go again':'Space: go again   Esc: extras',H/2+40,8,C.white);",
"""    const rs=G.practiceWin&&G.res&&!G.rush;
    if(G.rush){centerText(G.practiceWin?'All '+RUSH.length+' destroyed':'Destroyed '+G.rush.i+' of '+RUSH.length,H/2-8,8,C.white);centerText('Time '+rushTime(G.rush.t),H/2+10,16,C.gold);if(G.rush.best)centerText('Best time!',H/2+30,8,'#6dffa8');}
    else if(rs)drawResults(H/2-24,true);else centerText('Score '+String(G.score).padStart(7,'0')+' (not saved)',H/2-6,8,C.white);
    if(G.overT>1&&((G.t*2)|0)%2===0)centerText(GP.active?'A: go again   B: extras':touchUI?'Tap to go again':'Space: go again   Esc: extras',rs?H/2+96:H/2+50,8,C.white);""")
# continues
rep("bossDropT:undefined,nextLife:100000,","bossDropT:undefined,rush:null,contT:0,conts:3,nextLife:100000,")
rep("  G.state='over';G.overT=0;musicOff(2.5);\n","  G.state='over';G.overT=0;musicOff(2.5);if(!G.practice&&G.conts>0)G.contT=10.9;\n")
rep("  else if(G.state==='over'){G.overT+=dt;if(G.overT>2","  else if(G.state==='over'){G.overT+=dt;if(G.contT>0)contTick(dt);else if(G.overT>2")
rep("  if(G.state==='over'&&G.overT>1&&G.practice){startPractice(G.practiceStage);return;}","  if(G.state==='over'&&G.contT>0){if(G.overT>0.7)doContinue();return;}\n  if(G.state==='over'&&G.overT>1&&G.practice){if(G.rush)startRush();else startPractice(G.practiceStage);return;}")
rep("  if(G.state==='over'&&hit(1)&&G.overT>1","  if(G.state==='over'&&hit(1)&&G.contT>0){contDecline();}\n  else if(G.state==='over'&&hit(1)&&G.overT>1")
rep("  if(G.state==='over'&&(e.code==='Escape'||e.code==='Backspace')){if(G.overT>1","  if(G.state==='over'&&(e.code==='Escape'||e.code==='Backspace')){if(G.contT>0){contDecline();return;}if(G.overT>1")
rep("  if(G.state==='over'&&p.y<16&&p.x<70&&G.overT>1","  if(G.state==='over'&&p.y<16&&p.x<90&&G.contT>0){contDecline();return;}\n  if(G.state==='over'&&p.y<16&&p.x<70&&G.overT>1")
rep("  if(G.victory){centerText('Mission complete'","  if(G.contT>0){drawContinue();return;}\n  if(G.victory){centerText('Mission complete'")
# boss rush
rep("centerText(G.practiceWin?'Practice complete':'Practice over',H/2-40,","centerText((G.rush?'Boss rush ':'Practice ')+(G.practiceWin?'complete':'over'),H/2-40,")
rep("  if(G.cheated){ctx.textAlign='center';txt('CHEAT',W/2,8,'#6dffa8');}","  if(G.cheated){ctx.textAlign='center';txt(G.rush?'CHEAT '+rushTime(G.rush.t):'CHEAT',W/2,8,'#6dffa8');}")
rep("  if(G.ending)return;   // the game (or a practice run) has been won: no more waves or bosses\n  G.stageT+=dt;carryTick();","  if(G.ending)return;   // the game (or a practice run) has been won: no more waves or bosses\n  G.stageT+=dt;if(G.rush){if(rushTick(dt))return;}else carryTick();")
rep("  G.mini=null;if(e.mag)e.mag.dead=true;shake(0.5);","  G.mini=null;if(G.rush)rushNext();if(e.mag)e.mag.dead=true;shake(0.5);")
rep("ctx.textAlign='center';txt('PRACTICE',W/2,8,'#6dffa8');","ctx.textAlign='center';txt(G.rush?'BOSS RUSH '+rushTime(G.rush.t):'PRACTICE',W/2,8,'#6dffa8');")
rep("    const has=PROG.done>0,n=has?3:1;\n","    const rows=extrasRows(),n=rows.length;MENU.sel=Math.min(MENU.sel,n-1);const rk=rows[MENU.sel][0];\n")
rep("      if(has&&MENU.sel===0&&a!=='ok'){","      if(rk==='stage'&&a!=='ok'){")
rep("      else if(has&&MENU.sel<=1&&a==='ok')startPractice(practicePick);\n","      else if((rk==='stage'||rk==='go')&&a==='ok')startPractice(practicePick);\n      else if(rk==='rush'&&a==='ok')startRush();\n")
i=s.index("    if(PROG.done>0){const rows=['< Stage '");j=s.index("  else if(scr==='cheats'){panel",i)
s=s[:i]+"""    extrasRows().forEach((r,i)=>{const on=i===MENU.sel;centerText((on?'> ':'')+r[1],OPT_Y+20+i*20,8,on?C.white:'#b9a8e8');});
    ctx.globalAlpha=0.6;if(PROG.done>0){centerText('Practise any stage you have completed.',167,8,'#d9c8ff');centerText('Your best rank on this difficulty is shown.',180,8,'#d9c8ff');}
    else centerText('Complete a stage to practise it here.',167,8,'#d9c8ff');
    centerText(rushOpen()?'Boss rush: all nine, against the clock.':'Finish the game to unlock Boss rush.',200,8,rushOpen()?'#d9c8ff':C.gold);ctx.globalAlpha=1;}
"""+s[j:]
rep("const n=PROG.done>0?3:1;for(let i=0;i<n;i++){const y=OPT_Y+20+i*20;if(Math.abs(p.y-y)<9){MENU.sel=i;\n      if(PROG.done>0&&i===0)","const er=extrasRows(),n=er.length;for(let i=0;i<n;i++){const y=OPT_Y+20+i*20;if(Math.abs(p.y-y)<9){MENU.sel=i;\n      if(er[i][0]==='stage')")
# stage 5: longer acts
rep("  if(G.stageT>=BOSS_AT&&!(G.mini&&!G.mini.dead)){","  if(G.stageT>=(G.stage===5?100:BOSS_AT)&&!(G.mini&&!G.mini.dead)){")
rep("else G.stageT=BOSS_AT;}return;}","else G.stageT=100;}return;}",2)
rep("if(FL.act===2&&G.stageT-FL.actT>=11&&G.stageT>=42)flAct3();","if(FL.act===2&&G.stageT-FL.actT>=24&&G.stageT>=60)flAct3();")
rep("5:[[14,'W'],[34,'S'],[50,'W'],[58,'W']]","5:[[14,'W'],[34,'S'],[50,'W'],[68,'B'],[82,'W'],[94,'W']]")
# stage 1: something to do after the ring breaks and as the tunnel opens out
rep("    [78,()=>sw(4)],[81.5,()=>gun([100])],[87,()=>hop(2)],\n","    [78,()=>sw(4)],[81.5,()=>gun([100])],[84.5,()=>spin(3,120,true)],[87,()=>hop(2)],\n    [98,()=>spin(4,110),2],[101,()=>chg(140),2],[104,()=>vee(110),2],[107,()=>hop(3),2],   // 2: only if the ring is already destroyed\n    [134.5,()=>vee(120)],[137,()=>hop(2)],\n")
rep("if(T-w[0]>1.5)continue;if(w[2]&&G.mini&&!G.mini.dead)continue;if(G.state==='play')w[1]();}}\nfunction s1Waves","if(T-w[0]>1.5)continue;if(w[2]===1&&G.mini&&!G.mini.dead)continue;if(w[2]===2&&RING.e&&!RING.e.dead)continue;if(G.state==='play')w[1]();}}\nfunction s1Waves")
rep("if(!RING.e&&!G.s1Ring){G.s1Ring=true;ringSpawn();}return true;}","if(!RING.e&&!G.s1Ring){G.s1Ring=true;ringSpawn();}s1Script(T);return true;}")
# stage 5 rank (its results go straight into the ending)
rep("      if(e.type==='titan'&&!G.practice)finalVictory(e);","      if(e.type==='titan'&&!G.practice){resMake();if(G.res)showToast('Stage 5 rank: '+G.res.r+'  bonus +'+G.res.bonus);finalVictory(e);}")
# words
rep(" [2,'mb_prism','The Prism',"," [2,'kal','Kaleidoscope','Bounces a beam off its mirrors. The thin line shows the path before it fires. Break the mirrors to hurt it, or shoot its pink heart.',['beam','shot'],'Set piece'],\n [2,'mb_prism','The Prism',")
rep("Health gone: lose a life, weapon and speed drop.","No lives left? Three continues per game.")
rep("const GAME_VERSION='3.9';","const GAME_VERSION='4.1';")
open(P,'w').write(s);print('OK')
