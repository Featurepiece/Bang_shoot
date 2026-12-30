/* ---------- The Brood Beetle: a jointed figure cut from the original picture ---------- */
const BT={P:null,B:__PARTS__,n:0};
{const B=BT.B,ks=Object.keys(B).filter(k=>k!=='box');for(const k of ks){const im=new Image();im.onload=()=>{const c=mk(im.width,im.height);c.getContext('2d').drawImage(im,0,0);B[k].c=c;
    if(/shin|foot|wing|shell/.test(k)){const f=mk(im.width,im.height),g=f.getContext('2d');g.drawImage(im,0,0);g.globalCompositeOperation='source-atop';g.fillStyle='rgba(6,14,4,.58)';g.fillRect(0,0,f.width,f.height);B[k].far=f;}
    B[k].src=null;if(++BT.n===ks.length)BT.P=B;};im.src=B[k].src;}}
// joints, in the original picture's pixels
const BTJ={head:[456,452],jaw:[404,522],shin1:[584,522],foot1:[438,652],shin2:[796,508],foot2:[848,646],shin3:[1018,508],foot3:[1122,650],wing:[872,418],shell:[706,300],sac:[1090,335]};
function beetlePose(e){   // eased towards where each part should be, so nothing snaps
  const t=G.t,o=e.bt||(e.bt={t:t-0.016,open:0.9,hd:0,jaw:0,sac:0,sv:0,grab:0,pit:0,hit:0,f1:e.f1,f2:e.f2,y:e.y,vy:0,ph:0}),dt=clamp(t-o.t,0,0.05);o.t=t;if(!dt)return o;
  const ez=(k,to,r)=>{o[k]+=(to-o[k])*Math.min(1,dt*r);},live=e.st==='fight',ph=e.ph||0;
  const tell=live&&!e.swp&&ph>=1&&e.sw!==undefined&&e.sw<0.55,u=e.swp?Math.min(1,e.swp.t/1.4):0;
  o.ph+=dt*(tell||e.swp?95:62);                                      // wing beat
  ez('open',e.swp||tell||e.st==='in'||e.leaving?1:0.42+0.1*Math.sin(t*1.7),tell?9:5);
  if(o.f1!==undefined&&e.f1>o.f1+0.3)o.hit=1;o.f1=e.f1;o.hit=Math.max(0,o.hit-dt*3.2);    // just spat
  if(o.f2!==undefined&&e.f2>o.f2+0.3)o.sv-=5;o.f2=e.f2;                                      // just released its young
  const wind=live&&e.f1<0.5?1-Math.max(0,e.f1)/0.5:0,look=clamp((pl.y-e.y)/160,-1,1);
  ez('hd',0.05*Math.sin(t*2.1)-look*0.13+wind*0.26-o.hit*0.3+(tell?0.2:0)-(e.swp?0.22:0),14);
  ez('jaw',Math.max(wind,o.hit,e.swp||tell?0.9:0,0.12+0.12*Math.sin(t*5.3)),18);
  const full=live&&e.f2<0.9?1-Math.max(0,e.f2)/0.9:0;o.sv+=((full*0.12-o.sac)*170-o.sv*9)*dt;o.sac=clamp(o.sac+o.sv*dt,-0.1,0.25);   // the sac is a wobbling bag on a spring
  const vy=(e.y-o.y)/dt;o.y=e.y;o.vy+=(clamp(vy,-160,160)-o.vy)*Math.min(1,dt*6);o.sv+=clamp(vy-o.vy,-60,60)*0.012*dt*60*0.2;
  ez('grab',e.swp?Math.sin(u*Math.PI):0,12);ez('pit',(e.swp?(u<0.5?-0.2:0.12):tell?0.1:0)-o.vy*0.0007,7);
  if(ph>=1&&Math.random()<dt*(ph===2?16:7)){const a=ART.mb_beetle;P(0,e.x-a.dw*0.24,e.y+a.dh*0.33,rnd(-6,2),rnd(40,90),0.5,rnd(1,1.8),0.5,'#b8ff2a');}   // drools acid once it's hurt
  return o;
}
function beetleRig(g,e,o){
  const B=BT.P,t=G.t,ph=e.ph||0;
  const part=(k,rot,sx,sy,far)=>{const p=B[k],j=BTJ[k];g.save();g.translate(j[0],j[1]);if(rot)g.rotate(rot);if(sx!==undefined)g.scale(sx,sy);g.drawImage(far?p.far:p.c,p.x-j[0],p.y-j[1],p.w,p.h);g.restore();};
  const leg=(i,far)=>{const s=t*(far?5.1:4.6)+i*2.1+(far?1.7:0),sj=BTJ['shin'+i],fj=BTJ['foot'+i],trail=e.swp?(1-o.grab)*-0.3:0;
    const a=0.11*Math.sin(s)+o.grab*(i===1?0.5:0.42)+trail-o.vy*0.0012,b=0.2*Math.sin(s-0.9)+(i===1?0.35:-0.35)*o.grab;
    g.save();g.translate(sj[0],sj[1]);g.rotate(a);g.translate(-sj[0],-sj[1]);part('foot'+i,b,undefined,0,far);part('shin'+i,0,undefined,0,far);g.restore();};
  const wing=(far)=>{const beat=k=>-0.42-0.3*o.open+(0.34+0.3*o.open)*Math.sin(o.ph-k*0.75+(far?0.9:0)),al=g.globalAlpha,sc=1.02+0.16*o.open;
    for(let k=3;k>=0;k--){g.globalAlpha=al*(k?0.26-0.05*k:far?0.6:0.78);part('wing',beat(k),sc,sc*(0.8+0.2*Math.cos(o.ph-k*0.75)),far);}g.globalAlpha=al;};
  // far side first
  g.save();g.translate(46,-14);wing(true);part('shell',-0.16-0.62*o.open,1,1,true);g.restore();
  g.save();g.translate(52,-16);leg(3,true);leg(2,true);leg(1,true);g.restore();
  // egg sac, with the young squirming inside it
  const sj=BTJ.sac,w1=1+o.sac+0.012*Math.sin(t*3.1),h1=1+o.sac*1.25-0.012*Math.sin(t*3.1);
  g.save();g.translate(sj[0],sj[1]);g.rotate(o.vy*0.0005);g.scale(Math.max(1,w1),Math.max(0.985,h1));g.translate(-sj[0],-sj[1]);const p=B.sac;g.drawImage(p.c,p.x,p.y,p.w,p.h);
  const al=g.globalAlpha,q=ph===2?2.4:ph===1?1.6:1;
  for(let i=0;i<5;i++){const a=t*(0.5+0.13*i)*q*(i%2?1:-1)+i*1.27,x=1105+Math.cos(a)*(62+i*11),y=208+Math.sin(a*1.3)*(34+i*7),r=a*1.6+Math.sin(t*7*q+i)*0.5,c=1+0.22*Math.sin(t*8*q+i*2);
    g.save();g.translate(x,y);g.rotate(r);g.scale(1.25,1.25);g.globalAlpha=al*0.72;g.fillStyle='#12400a';g.beginPath();g.ellipse(0,0,25*c,10,0,0,TAU);g.fill();g.beginPath();g.ellipse(-20*c,-7,12,9,0.5,0,TAU);g.fill();g.beginPath();g.moveTo(16*c,-4);g.lineTo(40*c,6*Math.sin(t*11+i));g.lineTo(16*c,5);g.fill();
    g.globalAlpha=al*0.9;g.fillStyle='#fbffb0';g.fillRect(-25*c,-10,5.5,5.5);g.restore();}
  if(ph===2){g.globalAlpha=al*(0.16+0.16*Math.sin(t*9));g.drawImage(tintOf(p.c,'#ff7a1a'),p.x,p.y,p.w,p.h);}
  g.globalAlpha=al;g.restore();
  // head and jaw, tucked under the collar
  g.fillStyle='#0b0d08';g.beginPath();g.ellipse(446,455,48,56,-0.5,0,TAU);g.fill();
  g.save();{const j=BTJ.head;g.translate(j[0],j[1]);g.rotate(o.hd);g.translate(-j[0]-o.hit*16,-j[1]);}
  part('jaw',-0.75*o.jaw);if(o.jaw>0.35){g.globalCompositeOperation='lighter';g.globalAlpha=al*Math.min(1,(o.jaw-0.35)*1.6);const r=44+24*o.jaw;g.drawImage(glow('#b8ff2a'),358-r,532-r,r*2,r*2);g.globalCompositeOperation='source-over';g.globalAlpha=al;}
  {const h=B.head;g.drawImage(h.c,h.x,h.y,h.w,h.h);}
  g.globalCompositeOperation='lighter';g.globalAlpha=al*(ph?0.5+0.3*Math.sin(t*8):0.22);{const r=ph?46:34;g.drawImage(glow(ph===2?'#ff5a1a':'#d8ff3d'),418-r,462-r,r*2,r*2);}g.globalCompositeOperation='source-over';g.globalAlpha=al;g.restore();
  {const b=B.body;g.drawImage(b.c,b.x,b.y,b.w,b.h);}
  leg(3);leg(2);leg(1);wing(false);part('shell',-0.04-0.62*o.open);
}
function drawBeetle(e,a){
  const img=a.n,dw=a.dw,dh=a.dh;if(!BT.P){ctx.imageSmoothingEnabled=true;ctx.drawImage(img,e.x-dw/2,e.y-dh/2,dw,dh);return;}
  const o=beetlePose(e),b=BT.P.box,s=dw/(b[2]-b[0]),mx=(b[0]+b[2])/2,my=(b[1]+b[3])/2;
  ctx.save();ctx.translate(e.x,e.y);ctx.rotate(Math.sin(G.t*2.3)*0.02+o.pit);ctx.scale(s,s);ctx.translate(-mx,-my);ctx.imageSmoothingEnabled=true;beetleRig(ctx,e,o);
  if(flick(e)){const k=0.4,M=160,w=Math.ceil((b[2]-b[0]+M*2)*k),h=Math.ceil((b[3]-b[1]+M*2+120)*k),c=BT.fx||(BT.fx=mk(w,h)),g=c.getContext('2d');   // hit flash in the exact shape of the pose
    g.setTransform(1,0,0,1,0,0);g.globalCompositeOperation='source-over';g.globalAlpha=1;g.clearRect(0,0,w,h);g.setTransform(k,0,0,k,(M-b[0])*k,(M+120-b[1])*k);beetleRig(g,e,o);
    g.setTransform(1,0,0,1,0,0);g.globalCompositeOperation='source-atop';g.fillStyle=HITCOL;g.fillRect(0,0,w,h);ctx.globalAlpha=0.55;ctx.drawImage(c,b[0]-M,b[1]-M-120,w/k,h/k);ctx.globalAlpha=1;}
  ctx.restore();
}
function beetleBurst(e){   // the sac bursts
  const m=ART.mb_beetle,x=e.x+m.core[0],y=e.y+m.core[1];
  for(let i=0;i<46;i++){const a=rnd(0,TAU),v=rnd(40,230);P(i%3?0:1,x+rnd(-8,8),y+rnd(-8,8),Math.cos(a)*v,Math.sin(a)*v-40,rnd(0.4,1.1),rnd(1.5,4),0.4,pick(['#b8ff2a','#eaff6a','#58d412']));}
  P(3,x,y,0,0,0.5,6,80,'#d8ff3d');sx('egg-burst',1.6,0.6);
}
