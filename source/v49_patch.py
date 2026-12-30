"""v4.9: stage 4 never handed over to stage 5 when the music ran a moment behind the countdown.
usage: python3 v49_patch.py <v4.7 test.html> <out>"""
import sys
s=open(sys.argv[1]).read()
def rep(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:80]);s=s.replace(a,b)
rep("const GAME_VERSION='4.7'","const GAME_VERSION='4.9'")
# the countdown can reach zero up to 1.5 s before the next track's drop; G.clearing stays true until the new stage really starts
rep("if(isBattle()&&!(G.clearT>0)){if(MUSIC.stage4d)","if(isBattle()&&!(G.clearT>0||G.clearing)){if(MUSIC.stage4d)")
rep("if(G.state!=='play'||G.pre||G.boss||G.clearT>0||G.ending)return;const L=CARRY","if(G.state!=='play'||G.pre||G.boss||G.clearT>0||G.clearing||G.ending)return;const L=CARRY")
open(sys.argv[2],'w').write(s);print('OK',len(s))
