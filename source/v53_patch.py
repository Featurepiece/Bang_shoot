"""v5.3: results of the full check. Missile hatches are a bomb target, and no empty wait between the armoured train and the Titan.
usage: python3 v53_patch.py <v5.1 test.html> <out>"""
import sys
s=open(sys.argv[1]).read()
def rep(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:80]);s=s.replace(a,b)
rep("const GAME_VERSION='5.1'","const GAME_VERSION='5.3'")
# hatches sit below the deck line, where shots cannot reach: one bomb on an open hatch destroys it
rep("if(dx*dx+dy*dy<18*18)hitEnemy(e,5,x,y);}","if(e.type==='bs_hatch'){if(Math.abs(e.x-x)<28&&Math.abs(e.y-y)<34)hitEnemy(e,99,x,y);}else if(dx*dx+dy*dy<18*18)hitEnemy(e,5,x,y);}")
rep("||e.x<x-40||e.type==='mb_magnet')continue;","||e.x<x-40||e.type==='mb_magnet'||e.type==='bs_hatch')continue;")   # homing shots just hit the deck
rep("e.hst='open';e.ht=1.3;e.fired=false;","e.hst='open';e.ht=2;e.fired=false;if((G.seen.hatchTip||0)<2&&e.x<W*0.8){G.seen.hatchTip=(G.seen.hatchTip||0)+1;popups.push({x:e.x,y:e.y-44,txt:'Bomb it: '+(GP.active?'RB':'F'),col:C.gold,t:1.8});}")
rep("Opens, fires a missile that climbs then homes in, and closes. Can only be hit while open.","Opens, fires a missile that climbs then homes in, and closes. Guns cannot reach it: drop a bomb on it while it is open.")
rep("else{const v=clamp(Math.log10(Math.max(1,hp.n))","else if(g.k==='bs_hatch')txt('1 bomb while open',124,Y,C.white);\n  else{const v=clamp(Math.log10(Math.max(1,hp.n))")
# train beaten early: keep small waves coming until just before the Titan's music
rep("  s5Script(T);return true;}\nfunction s5Skip","""  s5Script(T);
  if(TR.done&&T<S5.END-6){const busy=enemies.some(e=>!e.dead&&!e.dying&&e.x>-10&&e.x<W+40);S5.idle=busy?0:(S5.idle||0)+dt;
    if(S5.idle>0.8&&G.state==='play'){S5.idle=0;const L=S5.W.filter(w=>w[0]===87.6||w[0]===93.6||w[0]===99.6);S5.fill=((S5.fill||0)+1)%L.length;L[S5.fill][1]();}}
  return true;}\nfunction s5Skip""")
rep("function s5Reset(){S5.W=null;S5.wi=0;","function s5Reset(){S5.W=null;S5.wi=0;S5.idle=0;S5.fill=0;")
# the stage timer is also moved along with the music, so nothing stalls when the boss track takes over.
# stage clocks: a track that loops must not send the clock back (it froze just before the boss when the music ran ahead of the game)
rep("function trackPos(){","function trackTime(){return M.node&&!(M.hold&&!M.hold.rel)?M.offset+(A.ctx.currentTime-M.startedAt):trackPos();}   // like trackPos, but keeps counting past the loop\nfunction trackPos(){")
rep("const p=trackPos();if(p>=(G.sxc||0)-2)c=Math.max(p,g-1.0);","const p=trackTime();if(p>=(G.sxc||0)-2){c=Math.max(p,g-1.0);if(c>g)G.stageT+=c-g;}")
rep("const p=trackPos();if(p>=(G.s1c||0)-2)c=Math.max(p,g-1.0);","const p=trackTime();if(p>=(G.s1c||0)-2){c=Math.max(p,g-1.0);if(c>g)G.stageT+=c-g;}")
open(sys.argv[2],'w').write(s);print('OK',len(s))
