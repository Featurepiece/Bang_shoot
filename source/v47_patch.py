"""v4.7: the Brood Beetle rebuilt from separate moving parts.  usage: python3 v47_patch.py <v4.5 test.html> <out>"""
import sys,os
D=os.path.dirname(os.path.abspath(__file__));s=open(sys.argv[1]).read()
def rep(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:80]);s=s.replace(a,b)
rep("const GAME_VERSION='4.5'","const GAME_VERSION='4.7'")
a=s.index("function drawBeetle(e,a){");b=s.index("function drawMother(e,a){")
s=s[:a]+open(D+'/beetle/beetle.js').read().replace('__PARTS__',open(D+'/beetle/beetle_parts.json').read())+s[b:]
rep("G.mini=null;if(G.rush)rushNext();if(e.mag)e.mag.dead=true;shake(0.5);","G.mini=null;if(e.mb==='beetle')beetleBurst(e);if(G.rush)rushNext();if(e.mag)e.mag.dead=true;shake(0.5);")
rep("ctx.globalAlpha=0.5;ctx.drawImage(glow(m.gc),cx-r,cy-r,r*2,r*2);","ctx.globalAlpha=e.mb==='beetle'?0.14:0.5;ctx.drawImage(glow(m.gc),cx-r,cy-r,r*2,r*2);")
open(sys.argv[2],'w').write(s);print('OK',len(s))
