"""v4.5: music drop-outs. Lighter echo and panning, a bigger sound buffer, and a drop-out counter in Options.
usage: python3 v45_patch.py <v4.3 test.html> <out>"""
import sys,re
s=open(sys.argv[1]).read()
def rep(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:80]);s=s.replace(a,b)
m=re.search(r"GAME_VERSION\s*=\s*'?([\d.]+)'?",s);assert m.group(1)=='4.3',m.group(0)
rep(m.group(0),m.group(0).replace('4.3','4.5'))
rep("const ac=new (window.AudioContext||window.webkitAudioContext)();A.ctx=ac;",
    "const AC=window.AudioContext||window.webkitAudioContext;let ac;try{ac=new AC({latencyHint:0.045});}catch(e){ac=new AC();}A.ctx=ac;   // the default keeps only 10 ms of sound in hand, so any hiccup is a gap in the music")
a=s.index("function roomTick(){");b=s.index("function panNode(){");c=s.index("\n",b)
s=s[:a]+r"""// echo made from four short repeating delays: a fraction of the work of a recorded room (convolver), which starved the music
const ECHO_D=[0.0531,0.0677,0.0797,0.0971];
function roomBuild(){const ac=A.ctx;A.send=ac.createGain();A.send.gain.value=0;A.echoLp=ac.createBiquadFilter();A.echoLp.type='lowpass';A.echoLp.Q.value=0.3;const mg=ac.createChannelMerger(2);
  A.master.connect(A.send);A.send.channelCount=1;A.send.channelCountMode='explicit';A.send.connect(A.echoLp);
  A.echoFb=ECHO_D.map((d,i)=>{const dl=ac.createDelay(0.2),g=ac.createGain();dl.delayTime.value=d;g.gain.value=0;A.echoLp.connect(dl);dl.connect(g);g.connect(dl);dl.connect(mg,0,i%2);return g;});mg.connect(ac.destination);}
function roomTick(){const ac=A.ctx;if(!ac||!A.master)return;if(!A.send)roomBuild();const st=G.state==='play'?stageIndex(G.stage):1;
  if(st===roomOn)return;roomOn=st;const [len,wet,cut]=ROOM[st]||ROOM[1],t=ac.currentTime;
  A.echoLp.frequency.setTargetAtTime(cut,t,0.1);ECHO_D.forEach((d,i)=>A.echoFb[i].gain.setTargetAtTime(Math.pow(10,-3*d/len),t,0.1));A.send.gain.setTargetAtTime(wet*ECHO_K,t,0.1);}
const ECHO_K=0.26;   // matches the loudness of the 4.3 echo
// seven fixed positions from left to right, shared by every sound, instead of a new one for each
function panNode(){const ac=A.ctx,x=SNDX!==null?SNDX:CUR_E&&!CUR_E.dead?CUR_E.x:null;if(x===null||!(x===x)||!ac.createStereoPanner)return A.master;
  const i=Math.round((clamp((x-W/2)/(W/2),-1,1)+1)*3);if(i===3)return A.master;const P=A.pans||(A.pans=[]);if(!P[i]){P[i]=ac.createStereoPanner();P[i].pan.value=(i-3)/3*0.6;P[i].connect(A.master);}return P[i];}
function soundGaps(){const p=A.ctx&&(A.ctx.playbackStats||A.ctx.playoutStats);if(!p)return null;const n=p.underrunEvents!==undefined?p.underrunEvents:p.fallbackFramesEvents;return n===undefined?null:n;}"""+s[c:]
# if the browser itself stops the sound, start it again
rep("const ac=A.ctx;if(!ac||ac.state!=='running'||!A.duck)return;","const ac=A.ctx;if(ac&&ac.state!=='running'&&ac.state!=='closed'&&!G.paused&&!document.hidden){try{ac.resume().catch(()=>{});}catch(e){}}if(!ac||ac.state!=='running'||!A.duck)return;")
rep("txt('Ver. '+GAME_VERSION,404,219,'#b9a8e8');","{const g=soundGaps();txt((g===null?'':'Sound gaps '+g+'   ')+'Ver. '+GAME_VERSION,404,219,'#b9a8e8');}")
# explosions and voices only lean on the music now, instead of snapping it down to a third or a half
rep("duck(0.5,b.duration+0.3);return true;","duck(0.72,b.duration+0.2);return true;")
rep("if(pw>=4)duck(0.45,0.9);","if(pw>=4)duck(0.75,0.5);")
rep("bomb(){duck(0.35,1.2);","bomb(){duck(0.6,0.8);")
rep("g.cancelScheduledValues(t);g.setTargetAtTime(level,t,0.012);","g.cancelScheduledValues(t);g.setTargetAtTime(level,t,0.03);")
open(sys.argv[2],'w').write(s);print('OK',len(s))
