import re,sys
src=sys.argv[1] if len(sys.argv)>1 else '/home/claude/bang_shoot/test.html'
out=sys.argv[2] if len(sys.argv)>2 else 'h.html'
extra=sys.argv[3] if len(sys.argv)>3 else ''
s=open(src).read()
s=s.replace('requestAnimationFrame(frame)','0',9)
i=s.rindex('})();\n</script>')
names='G,pl,W,H,keys,enemies,eb,pb,pups,update,updateFx,render,startPractice,newGame,kill,E,CHEAT,OPT,MENU,FL,TUN,DN,BS,M,A,GP,PROG,MUSIC,startIfReady,menuInput'+(','+extra if extra else '')
s=s[:i]+'window.__T={'+names+',get hitstop(){return hitstop},set hitstop(v){hitstop=v}};\n'+s[i:]
open(out,'w').write(s)
