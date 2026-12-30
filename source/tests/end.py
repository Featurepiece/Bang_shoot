from lib import *
with sync_playwright() as p:
    pg=page(p);ev=pg.evaluate
    # finish the game properly
    ev("()=>{const T=window.__T;T.newGame(true);T.G.stage=5;T.G.stageT=99;T.FL.act=3;T.G.miniDone=true;T.G.lives=99;T.G.power=5;T.G.wpow.pulse=5;}")
    last=None
    for t in range(420):
        r=ev("()=>{step(60);const G=window.__T.G;if(G.state==='play'){G.lives=9;G.hp=100;}return [G.state,G.boss&&G.boss.type,!!G.victory,G.res&&G.res.r]}")
        if r!=last:print(t,r);last=r
        if r[0]=='name' or (r[0]=='over' and t>300):break
    print(ev("()=>JSON.stringify(window.__T.PROG)"))
    # give up on a continue: must reach the initials screen with the score intact
    ev("()=>{const T=window.__T;T.newGame(true);T.G.score=999000;T.G.lives=0;T.gameOver();step(30,{bot:false});}")
    pg.keyboard.press('Escape');print(ev("()=>{step(170,{bot:false});const G=window.__T.G;return [G.state,G.score,G.contT,G.conts]}"))
    # let the countdown run out
    ev("()=>{const T=window.__T;T.newGame(true);T.G.score=998000;T.G.lives=0;T.gameOver();}");print(ev("()=>{step(700,{bot:false});const a=window.__T.G.state;step(200,{bot:false});return [a,window.__T.G.state]}"))
    # extras by keyboard: every row
    for n,done,beat in((1,0,False),(3,2,False),(4,5,True)):
        ev("([d,b])=>{const T=window.__T;T.PROG.done=d;T.PROG.beat=b;T.goTitle('extras');T.MENU.sel=0;}",[done,beat]);seq=[]
        for i in range(n+1):seq.append(ev("()=>window.__T.MENU.sel"));pg.keyboard.press('ArrowDown')
        print('rows',n,seq)
    ev("()=>{window.__T.MENU.sel=2}");pg.keyboard.press('Enter');print('rush from menu',ev("()=>!!window.__T.G.rush"))
    print(pg.errs)
