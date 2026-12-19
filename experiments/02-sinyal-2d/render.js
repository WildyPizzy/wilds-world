const output = document.querySelector('#output');
const stage = document.createElement('canvas');
stage.width = 960; stage.height = 540;
const ctx = stage.getContext('2d');
const out = output.getContext('2d');
const TAU = Math.PI * 2;
const ease = t => t * t * (3 - 2 * t);
const clamp = x => Math.max(0, Math.min(1, x));
const mix = (a,b,t) => a + (b-a)*t;
let seed = 8129;
function random() {
  seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0;
  return seed / 4294967296;
}
function path(points, color, stroke, width=1) {
  ctx.beginPath(); ctx.moveTo(...points[0]);
  points.slice(1).forEach(p=>ctx.lineTo(...p));
  ctx.closePath(); ctx.fillStyle=color; ctx.fill();
  if (stroke) { ctx.strokeStyle=stroke; ctx.lineWidth=width; ctx.stroke(); }
}
function line(points,color,width=1) {
  ctx.beginPath(); ctx.moveTo(...points[0]); points.slice(1).forEach(p=>ctx.lineTo(...p));
  ctx.strokeStyle=color;ctx.lineWidth=width;ctx.lineJoin='round';ctx.lineCap='round';ctx.stroke();
}
function ellipse(x,y,rx,ry,color) {
  ctx.beginPath();ctx.ellipse(x,y,rx,ry,0,0,TAU);ctx.fillStyle=color;ctx.fill();
}
function rect(x,y,w,h,color) { ctx.fillStyle=color; ctx.fillRect(x,y,w,h); }
function gradient(x0,y0,x1,y1,stops) {
  const g=ctx.createLinearGradient(x0,y0,x1,y1); stops.forEach(([a,b])=>g.addColorStop(a,b));return g;
}
function glow(x,y,r,color) {
  const g=ctx.createRadialGradient(x,y,0,x,y,r);
  g.addColorStop(0,color);g.addColorStop(1,'rgba(0,0,0,0)');
  ellipse(x,y,r,r,g);
}
const rain = Array.from({length:135},()=>[random()*530,random()*300,7+random()*12,.09+random()*.22,1+random()*3]);
const windows = [];
for(let b=0;b<6;b++) {
  const x=b*90-18, y=30+random()*65, w=40+random()*45;
  const lamps=[];
  for(let yy=y+10;yy<185;yy+=17) for(let xx=x+8;xx<x+w-5;xx+=12) if(random()<.24) lamps.push([xx,yy,random()]);
  windows.push([x,y,w,lamps]);
}
const puddles = Array.from({length:30},()=>[random()*480,200+random()*100,10+random()*60,random()]);
const grain = document.createElement('canvas');grain.width=480;grain.height=270;
const gg=grain.getContext('2d'), noise=gg.createImageData(480,270);
for(let i=0;i<noise.data.length;i+=4){const n=random()>.5?220:8;noise.data[i]=noise.data[i+1]=noise.data[i+2]=n;noise.data[i+3]=random()*18;}
gg.putImageData(noise,0,0);
function background(frame,activation) {
  rect(-40,-20,560,320,gradient(0,0,0,280,[[0,'#0a142b'],[.62,'#28465a'],[1,'#0d2334']]));
  glow(385,58,130,'rgba(108,151,173,.16)');
  windows.forEach(([x,y,w,lamps],i)=>{
    rect(x,y,w,185-y,i%2?'#101c2c':'#142537');
    rect(x+3,y+3,2,175-y,'#203647');
    lamps.forEach(([xx,yy,v])=>rect(xx,yy,3,5,v>.7?'#927b6d':'#314b58'));
  });
  line([[0,148],[480,148]],'#53707b',.7);
  rect(-20,184,520,120,gradient(0,185,0,270,[[0,'#263d4b'],[1,'#0d1825']]));
  puddles.forEach(([x,y,w,v])=>ellipse(x,y,w,1+v*1.8,'rgba(119,175,187,.10)'));
  path([[46,199],[381,195],[451,243],[7,246]],'#4a6873','#83a1a8',1);
  path([[7,246],[451,243],[445,251],[13,254]],'#253842');
  line([[10,245],[449,242]],'#d1b48b',1.1);
  line([[25,249],[446,246]],'#101f2d',1);
  for(let n=0;n<11;n++)line([[29+n*36,244],[47+n*36,244]],'#dcb16c',1.5);
  path([[90,210],[340,207],[385,238],[36,241]],'rgba(10,22,31,.38)');
  glow(233,213,91,'rgba(247,178,105,.07)');
  if(activation>0) {
    ellipse(312,232,73,8,'rgba(65,216,188,'+(.10*activation)+')');
    for(let i=0;i<8;i++) line([[285+i*3,231+i*1.5],[331+i*2,231+i*1.5]],'rgba(95,238,215,'+(.03+i*.002)*activation+')',.55);
  }
}
function shelter(){
  // Long, shallow diorama perspective and metal enamel surfaces.
  path([[78,73],[373,65],[391,189],[76,205]],gradient(0,67,0,205,[[0,'#365e68'],[1,'#182d3c']]),'#5b8287',1);
  path([[85,86],[369,79],[380,147],[84,160]],gradient(0,85,0,160,[[0,'#20394b'],[1,'#2d5662']]),'#4c6972',.8);
  line([[87,144],[376,132]],'#4d6d74',.8);
  for(let i=0;i<12;i++) {
    const x=91+i*25;line([[x,157-i*1],[x,200-i*1]],'#101e27',2.3);
    line([[x+3,157-i*1],[x+3,199-i*1]],'#44636c',.8);
  }
  path([[101,173],[205,170],[218,181],[111,186]],'#886b57','#372f33',1);
  path([[111,186],[218,181],[218,186],[111,190]],'#463a3b');
  line([[119,190],[116,207]],'#1b2830',5);
  line([[207,187],[207,202]],'#1b2830',5);
  line([[84,82],[75,222]],'#111b29',6);
  line([[85,83],[77,222]],'#52727a',2);
  line([[374,73],[392,215]],'#111b29',6);
  line([[373,75],[390,214]],'#52727a',2);
  path([[50,54],[371,38],[402,62],[65,83]],'#102939','#0b1927',1.6);
  path([[50,54],[371,38],[402,62],[68,73]],gradient(0,38,0,75,[[0,'#577783'],[1,'#244b60']]),'#8ba2ab',.7);
  line([[69,79],[399,61]],'#f2b77d',2);
  line([[70,81],[398,63]],'#855d54',1);
  ctx.save();ctx.globalCompositeOperation='screen'; glow(235,80,125,'rgba(232,154,87,.075)');ctx.restore();
}
function terminal(active,frame){
  ellipse(314,217,32,8,'rgba(4,14,19,.50)');
  path([[301,124],[335,122],[339,211],[299,216]],gradient(300,125,339,210,[[0,'#37616a'],[1,'#1a3443']]),'#102631',1.5);
  line([[302,133],[303,210]],'#60868a',1);
  path([[296,104],[338,102],[349,111],[347,150],[295,151]],'#152934','#678185',1.35);
  path([[297,113],[341,110],[342,140],[297,143]],active?'#1d7479':'#142f3e','#7f9ca0',.8);
  if(active){
    glow(319,127,37,'rgba(100,243,205,'+(.19*active)+')');
    for(let i=0;i<7;i++){
      const h=3+Math.sin(i*1.7+frame*.28)**2*13;
      rect(301+i*5.1,128-h/2,2.9,h,'#a9e6cf');
    }
  } else {
    for(let i=0;i<7;i++)rect(301+i*5.1,129,2.5,1,'#436977');
  }
  ellipse(300,147,2.7,2.1,active?'#d1f4bb':'#b06e53');
  line([[337,115],[339,137]],'#386272',.55);
}
function character(frame,active){
  const t=(frame-1)/24;
  const reach=t<1.5?ease(clamp((t-.64)/.86)):1-ease(clamp((t-1.7)/.91));
  const lean=reach*5;
  const breathe=Math.sin(t*2.1)*.85;
  const hip=[220,170], shoulder=[220+lean,124+breathe];
  const hand=[mix(230,282,reach),mix(174,146,reach)];
  const elbow=[mix(242,254,reach),mix(155,139,reach)];
  ellipse(217,217,28,5,'rgba(8,19,26,.46)');
  // Planted boots and angled trousers.
  path([[208,164],[221,164],[218,202],[215,211],[202,210],[204,190]],'#29495b','#152b3a',1.1);
  path([[220,165],[231,164],[240,204],[230,211],[219,191]],'#223a4e','#142a37',1.1);
  path([[202,205],[216,205],[216,214],[201,217],[194,215],[196,210]],'#132737','#0d1b2a',1);
  path([[230,204],[240,203],[245,212],[243,215],[227,216],[226,211]],'#152634','#0d1b2a',1);
  line([[198,214],[216,212]],'#80908b',.7);line([[229,214],[243,213]],'#768987',.7);
  line([[207,171],[209,198]],'#537384',.8);
  // Far arm, silhouette of rain jacket and layered quilting.
  line([[207+lean,127+breathe],[197+lean,147],[201,167]],'#402e37',13);
  line([[207+lean,127+breathe],[197+lean,147],[201,167]],'#995747',9);
  ellipse(201,168,4.1,5,'#bd8470');
  path([[207+lean,119+breathe],[230+lean,119+breathe],[242+lean,134],[236,162],[231,174],[208,175],[198,164],[200+lean,136]],gradient(200,125,242,170,[[0,'#d89865'],[.52,'#b26850'],[1,'#723e3d']]),'#4d3640',1.4);
  path([[207+lean,120+breathe],[216+lean,128+breathe],[231+lean,119+breathe],[231+lean,113+breathe],[215+lean,112+breathe]],'#714644','#4a3038',.8);
  line([[212+lean,130],[215,159],[216,171]],'#633e3d',1.2);
  line([[202,150],[233,152]],'#905849',.8);
  line([[205,158],[230,159]],'#965d4a',.8);
  line([[205,166],[231,168]],'#73504b',.9);
  path([[204,151],[211,152],[212,161],[204,160]],'#8a4e41','#603d3d',.7);
  path([[222,153],[233,154],[231,164],[222,163]],'#a56149','#6e4440',.7);
  // Face aimed at beacon: cheek, nose, layered fringe and blinking eye.
  ctx.save();ctx.translate(219+lean,109+breathe);ctx.rotate(-.025-.09*reach);
  path([[-6,6],[3,6],[5,15],[-2,21],[-8,15]],'#a97065','#553d41',.9);
  path([[-13,-11],[-12,-23],[-1,-29],[9,-25],[14,-15],[12,-8],[17,-4],[11,0],[8,7],[1,9],[-9,2]],'#c39279','#554550',1);
  path([[1,-26],[11,-22],[13,-10],[10,-4],[7,4],[1,6],[-1,0]],'#d4aa88');
  path([[-13,-11],[-16,-20],[-9,-29],[3,-32],[14,-25],[14,-17],[8,-19],[2,-25],[-3,-13],[-8,-17],[-9,-4]],'#192a3a','#111e2c',1);
  line([[-12,-22],[-4,-29],[7,-28],[13,-22]],'#526071',1.2);
  ellipse(-7,-9,3,4.5,'#b27e68');line([[-8,-11],[-6,-9],[-8,-7]],'#79594f',.65);
  const blink=1-Math.exp(-(((t-.64)/.065)**2));
  line([[5,-12],[10,-13]],'#664e4a',1);
  ellipse(8.4,-10,1.2,1.6*Math.max(.12,blink),'#1a3740');
  line([[8,2],[11,1]],'#805a56',.7);
  ctx.restore();
  // Near arm articulated in shoulder/elbow/wrist segments and practical glove.
  line([[230+lean,129+breathe],elbow,hand],'#513741',14);
  line([[230+lean,129+breathe],elbow,hand],gradient(230,130,265,165,[[0,'#d99866'],[1,'#965745']]),10.4);
  line([[231+lean,125+breathe],[elbow[0]-1,elbow[1]-3]],'#edb17a',1.2);
  line([[elbow[0]+2,elbow[1]+3],[hand[0]-1,hand[1]+2]],'#6f4843',1.1);
  ellipse(hand[0],hand[1],4.4,4.2,'#be8c71');
  line([[hand[0]+1,hand[1]-2],[hand[0]+5,hand[1]-1]],'#d9a887',1.8);
  if(active>0){
    glow(hand[0],hand[1],12,'rgba(106,255,204,'+(.08*active)+')');
    line([[231+lean,136],[236+lean,144]],'rgba(107,214,179,'+(.58*active)+')',.8);
  }
}
function draw(frame){
  const t=(frame-1)/24;
  const active=frame<37?0: Math.min(1,(frame-36)/3)*(.80+.20*Math.sin((frame-37)*.13)**2);
  ctx.setTransform(2,0,0,2,0,0);ctx.clearRect(0,0,480,270);
  const zoom=1+.065*ease(clamp(t/3));
  ctx.save();ctx.translate(240,136);ctx.scale(zoom,zoom);ctx.translate(-240,-136);
  background(frame,active);
  rain.filter((_,i)=>i%3===0).forEach(([x,y,len,opacity,speed])=>{
    const yy=((y+frame*speed*2)%320)-20;
    line([[x,yy],[x-3.4,yy+len]],'rgba(145,191,208,'+opacity*.55+')',.65);
  });
  shelter();terminal(active,frame);ctx.save();ctx.translate(17,0);character(frame,active);ctx.restore();
  rain.filter((_,i)=>i%3!==0).forEach(([x,y,len,opacity,speed])=>{
    const yy=((y+frame*speed*2.5)%320)-15;
    if(x>68&&x<399&&yy>77&&yy<207 && opacity<.22)return;
    line([[x,yy],[x-3.8,yy+len]],'rgba(171,213,224,'+opacity+')',.65);
  });
  // Surface rings change deterministically as drops contact the wet platform.
  for(let i=0;i<14;i++){
    const p=((frame*1.8+i*19)%17)/17;const x=31+(i*71)%412,y=225+(i*13)%21;
    ctx.beginPath();ctx.ellipse(x,y,2+p*8,.3+p*1.6,0,0,TAU);
    ctx.strokeStyle='rgba(172,210,210,'+(.32*(1-p))+')';ctx.lineWidth=.45;ctx.stroke();
  }
  ctx.restore();
  ctx.setTransform(1,0,0,1,0,0);
  const shade=ctx.createRadialGradient(480,260,190,480,260,570);
  shade.addColorStop(0,'rgba(0,0,0,0)');shade.addColorStop(1,'rgba(4,9,23,.55)');rect(0,0,960,540,shade);
  ctx.globalAlpha=.65;ctx.drawImage(grain,0,0,960,540);ctx.globalAlpha=1;
  out.drawImage(stage,0,0,480,270);
}
async function run(){
  const start=performance.now();
  for(let frame=1;frame<=72;frame++){
    draw(frame);
    const blob=await new Promise(resolve=>output.toBlob(resolve,'image/png'));
    const res=await fetch('/frame/'+frame,{method:'POST',body:blob});
    if(!res.ok)throw new Error('Frame upload failed: '+frame);
  }
  await fetch('/complete',{method:'POST',body:JSON.stringify({engine:'Canvas 2D',width:480,height:270,fps:24,frameLoopSeconds:(performance.now()-start)/1000})});
}
run().catch(error=>fetch('/error',{method:'POST',body:JSON.stringify({message:error.message})}));
