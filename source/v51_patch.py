"""v5.1: the Dreadnought's reactor (stage 4) could not be damaged: every shot died on the edge of its shell.
usage: python3 v51_patch.py <v4.9 test.html> <out>"""
import sys
s=open(sys.argv[1]).read()
def rep(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:80]);s=s.replace(a,b)
rep("const GAME_VERSION='4.9'","const GAME_VERSION='5.1'")
rep("if(e.type==='bs_core'&&!coreWeak(e,b)){b.dead=true;","""if(e.type==='bs_core'&&b.k==='drop'){b.dead=true;dropBoom(b.x,b.y);break;}   // bombs burst on the shell and shake the core
        if(e.type==='bs_core'&&!coreWeak(e,b)){
          const cx=e.x+(RC_CORE[0]-0.5)*RC_W,cy=e.y+(RC_CORE[1]-0.5)*RC_H,s=b.y+(b.vx>0?b.vy/b.vx*(cx-b.x):0);
          if(b.x<cx&&b.vx>0&&Math.abs(s-cy)<=RC_CORE[2]*RC_W+4+(b.size||0)*0.6)continue;   // heading for the open window: fly on until it gets there
          b.dead=true;""")
rep("bs_core:{hp:150,","bs_core:{hp:30,")   # it is only on screen for about 7 seconds
open(sys.argv[2],'w').write(s);print('OK',len(s))
