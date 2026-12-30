from playwright.sync_api import sync_playwright
import subprocess,time,sys
f=sys.argv[1];sts=[int(x) for x in sys.argv[2]];port=int(sys.argv[3])
sv=subprocess.Popen(['python3','-m','http.server',str(port),'-d','/home/claude/lab/relchk'],stdout=-3,stderr=-3);time.sleep(1)
try:
  with sync_playwright() as p:
    b=p.chromium.launch(args=['--autoplay-policy=no-user-gesture-required'])
    for st in sts:
      pg=b.new_page(viewport={'width':480,'height':270});errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
      pg.route('**/*',lambda r:r.continue_() if '127.0.0.1' in r.request.url or not r.request.url.startswith('http') else r.abort())
      pg.goto(f'http://127.0.0.1:{port}/{f}');pg.keyboard.press('Space');pg.wait_for_timeout(9000)
      pg.evaluate("""(st)=>{const T=__T;T.newGame(true);T.G.stage=st;T.CHEAT.god=true;setInterval(()=>{T.keys.Space=!T.keys.Space;},40);}""",st);pg.wait_for_timeout(2500)
      pg.evaluate("(st)=>{__T.enemies.length=0;__T.stageClearNow()}",st)
      out=[]
      for i in range(14):
        pg.wait_for_timeout(3000);out.append(pg.evaluate("()=>{const T=__T,G=T.G;return [G.stage,+G.clearT.toFixed(1),G.clearing?1:0,T.M.name+(T.M.node?'':'-'),+T.trackPos().toFixed(1),T.enemies.length,T.pb.length]}"))
      print(f,'from',st,'ctx',pg.evaluate("()=>__T.A.ctx.state"),errs);[print('   ',o) for o in out[5:]];sys.stdout.flush();pg.close()
finally:sv.terminate()
