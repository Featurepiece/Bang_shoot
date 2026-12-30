import subprocess,sys
subprocess.run(['python3','mkh.py',sys.argv[1],sys.argv[2],'S2,S5,TR,CW,DEF,later,AUD,HV,initAudio,trackPos,playerDamage,startRush,stageClearNow,FL,playMusic'],check=True)
s=open(sys.argv[2]).read()
def r(a,b):
    global s
    assert s.count(a)==1,a;s=s.replace(a,b)
a="function hitEnemy(e,dmg,x,y,k){";r(a,"const AUD={};\n"+a+"{const r=AUD[e.type]||(AUD[e.type]={gun:0,ram:0,seen:0,on:0,kg:0,kr:0,lost:0,hp:0});if(k===undefined&&dmg===20)r.ram+=dmg;else{r.gun+=dmg;e.gunD=(e.gunD||0)+dmg;}}")
r("M.startedAt=now0;M.offset=","M.startedAt=now0+(window.__lag||0);M.offset=");a="function update(dt){";r(a,a+"window.__clk+=dt*(window.__rate||1);")
open(sys.argv[2],'w').write(s)
