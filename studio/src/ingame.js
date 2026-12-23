// ===== the bridge: battles call fx.*, and Stagecraft plays the act over the whole screen
const palName=el=>arr(el).find(x=>x&&x!=="iron"&&(PAL[x]||PALOF[x]))||"steel",isImg=v=>typeof v==="string"&&/^data:image|\.(png|webp)$/.test(v);
// how long each sound waits for the hit itself: whooshes lead in, thuds land with it
const LEADS={riser:-.4,charge:-.4,heart:-.3,heal:-.35,whoosh:-.13,snap:-.1};
function makeFX(card,stage,wrap,spr,name,src){
 const th=THEME[name]||{c:"#ffd98a"},cv=document.createElement("canvas");cv.className="sfxc";const S=new Stagecraft(cv,{H:735,oy:60});S.rm=RM;loadGear();
 const mirr=spr?.classList.contains("mirr"),haunt=card.classList.contains("haunt"),boss=card.classList.contains("t-boss"),elite=card.classList.contains("t-elite");S.mir=mirr;if(haunt)S.base=.72;
 const aura=haunt?"#9fd8ff":boss?"#8a50e0":mirr?"#c9b8ff":elite||th.glow?"#ff3020":null;if(th.glow)wrap.classList.add("glow");
 // pictures: loaded once per fight, recolored here when the page would have done it with a filter
 const cache=new Map(),none=document.createElement("canvas");none.width=none.height=1;
 const tint=im=>{if(!mirr&&!haunt)return im;try{const c=document.createElement("canvas"),k=Math.min(1,420/im.naturalHeight);c.width=im.naturalWidth*k;c.height=im.naturalHeight*k;const g=c.getContext("2d");g.drawImage(im,0,0,c.width,c.height);const d=g.getImageData(0,0,c.width,c.height),a=d.data;let m=[1,0,0,0,1,0,0,0,1];
   const mul=(p,q)=>[0,1,2].flatMap(r=>[0,1,2].map(i=>p[r*3]*q[i]+p[r*3+1]*q[i+3]+p[r*3+2]*q[i+6])),sat=s=>[.213+.787*s,.715-.715*s,.072-.072*s,.213-.213*s,.715+.285*s,.072-.072*s,.213-.213*s,.715-.715*s,.072+.928*s];
   if(mirr){const h=165*Math.PI/180,C=Math.cos(h),N=Math.sin(h);m=mul(sat(1.2),[.213+C*.787-N*.213,.715-C*.715-N*.715,.072-C*.072+N*.928,.213-C*.213+N*.143,.715+C*.285+N*.14,.072-C*.072-N*.283,.213-C*.213-N*.787,.715-C*.715+N*.715,.072+C*.928+N*.072])}
   if(haunt)m=mul(sat(.35),m).map(v=>v*1.15);
   for(let i=0;i<a.length;i+=4){if(!a[i+3])continue;const r=a[i],q=a[i+1],b=a[i+2];a[i]=m[0]*r+m[1]*q+m[2]*b;a[i+1]=m[3]*r+m[4]*q+m[5]*b;a[i+2]=m[6]*r+m[7]*q+m[8]*b}g.putImageData(d,0,0);c.nat=im.naturalHeight;return c}catch{return im}};
 // the glow around bosses and elites is baked once per picture, not blurred again every frame
 const halo=im=>{if(!aura)return im;try{const w0=im.naturalWidth||im.width,h0=im.naturalHeight||im.height,k=Math.min(1,260/h0),w=w0*k,h=h0*k,p=.14,c=document.createElement("canvas");c.width=w+h*p*2;c.height=h*(1+p*2);const g=c.getContext("2d");g.shadowColor=aura;g.shadowBlur=h*.085;for(let i=0;i<2;i++)g.drawImage(im,h*p,h*p,w,h);c.pad=p;c.w0=w;im.glow=c}catch{}return im};
 const load=u=>{if(cache.has(u))return;const o={im:null,u};cache.set(u,o);const i=new Image();i.onload=()=>o.im=halo(tint(i));i.src=u};
 const pic=u=>{u=[].concat(u||[]).at(-1);if(!isImg(u))return null;load(u);return cache.get(u).im||(spr&&spr.complete&&spr.naturalWidth&&spr.getAttribute("src")===u&&!mirr?spr:null)};
 const all=(o,n=0)=>{if(isImg(o))load(o);else if(o&&typeof o==="object"&&n<4)for(const k in o)all(o[k],n+1)};all(src?.());
 const nat=im=>im.nat||im.naturalHeight||im.height,urlOf=im=>{for(const o of cache.values())if(o.im===im)return o.u;return im.getAttribute?.("src")||""};
 // where the enemy stands on this screen, measured in studio units
 let sc=1,ref=1,geo="";const fitted=()=>{const cw=card.clientWidth||390,ch=card.clientHeight||735;sc=cw/390;const cs=getComputedStyle(wrap),pb=parseFloat(cs.paddingBottom)||0,ih=wrap.clientHeight-pb,iw=wrap.clientWidth,I=pic(src?.().idle)||none,nh=nat(I),nw=I.width*nh/Math.max(1,I.height),z=spr?parseFloat(getComputedStyle(spr).scale)||1:1;ref=nh;
  S.H0=I===none?200:Math.min(nh,ih,iw*nh/nw)*z/sc;S.k=clamp(S.H0/200,.72,1.45);const oy=Math.round((stage.offsetTop+wrap.offsetTop+ih)/sc-372),H=Math.round(ch/sc),q=[cw,H,oy]+"";if(q!==geo){geo=q;S.size(H,oy)}cv.style.width=cw+"px";cv.style.height=ch+"px"};
 S.sizeOf=im=>S.H0*nat(im)/(/(black_knight|hollow)_(slash|staff|bow|overdrive|idle)/.test(urlOf(im))?314:ref);
 // under the menus while you attack, over them when it comes at you
 const host=over=>{const p=over?card:stage;if(cv.parentNode!==p)p.append(cv);cv.style.zIndex=over?5:2;cv.style.left=(over?0:-stage.offsetLeft)+"px";cv.style.top=(over?card.scrollTop:-stage.offsetTop)+"px"};
 let scn,cam="",half=null;S.dom=(x,y,z,ro)=>{scn=scn||stage.querySelector(".scn");const m=Math.max(Math.abs(x)*.0062,Math.abs(y)*.004),v=Math.abs(x)+Math.abs(y)+Math.abs(z-1)*99+Math.abs(ro)*99<.12?"":`translate(${(x*sc).toFixed(1)}px,${(y*sc).toFixed(1)}px) rotate(${(ro*.6).toFixed(4)}rad) scale(${(Math.max(z,1)+m+Math.abs(ro)*.5).toFixed(4)})`;if(v!==cam){cam=v;stage.style.setProperty("--cam",v||"none")}};
 // the split: the world itself slides apart along the cut
 S.onCut=c=>{if(!c){if(half){half.remove();half=null;scn.style.clipPath=scn.style.translate=""}return}if(!scn)return;if(!half){half=scn.cloneNode(true);half.classList.add("half");scn.after(half)}
  const d=[Math.cos(c.A),Math.sin(c.A)],n=[-d[1],d[0]],x=c.x*sc-stage.offsetLeft-scn.offsetLeft,y=(c.y+S.oy)*sc-stage.offsetTop-scn.offsetTop,R=2400;for(const[e,q]of[[scn,-1],[half,1]]){const P=[[-1,0],[1,0],[1,1],[-1,1]].map(([a,b])=>`${(x+d[0]*R*a+n[0]*R*b*q).toFixed(1)}px ${(y+d[1]*R*a+n[1]*R*b*q).toFixed(1)}px`);e.style.clipPath=`polygon(${P})`;e.style.translate=`${((d[0]*c.o+n[0]*c.gap)*q*sc).toFixed(1)}px ${((d[1]*c.o+n[1]*c.gap)*q*sc).toFixed(1)}px`}};
 // ---- the clock. It only runs while there's something to see
 let on=false,last=0,held=0,wants=[],lastHit=-9e9,lastFoe=-9e9,gone=false;
 const showSpr=v=>{const s=v?"":"hidden";if(wrap.style.visibility!==s)wrap.style.visibility=s};
 const until=f=>new Promise(r=>{wants.push([f,r]);run()});
 let slow=0;const pace=ms=>{slow=slow*.85+(ms>26?ms:0)*.15;if(slow>17&&S.q>1){S.q=S.q>1.5?1.4:1;slow=0;S.size(S.H,S.oy)}};
 const step=now=>{if(!cv.isConnected){on=false;for(const w of wants)w[1]();wants=[];return}const real=clamp(now-last,4,400);last=now;pace(real);for(let left=real;left>0;left-=20){const dt=Math.min(20,left);S.tick(dt);if(S.act&&S.gate&&S.t>=S.h-2){held+=dt;if(held>420){S.miss=true;S.gate=false}break}}
  if(S.act&&S.t>=Math.max(S.act.ms,S.h+300)&&!S.gate&&!S.cues.some(c=>c.re)){const fell=S.act===ACTS.fall;S.act=null;S.vig=0;S.cam={x:0,y:0,z:1,r:0};S.cut=null;S.actor.a=1;if(fell&&spr)spr.style.opacity=0;showSpr(true)}
  S.draw();wants=wants.filter(w=>!w[0]()||(w[1](),false));if(S.act||S.cues.length||S.P.length||S.ghosts.length||wants.length||S.sh>.3)requestAnimationFrame(step);else{on=false;S.dom(0,0,1,0);S.draw();S.dom(0,0,1,0)}};
 const run=()=>{if(on)return;on=true;last=performance.now();if(!cv.isConnected)host(false);requestAnimationFrame(step)};
 const start=(n,o={},over=false)=>{fitted();host(over);held=0;const s=src?.()||{},idle=pic(s.rest)||pic(s.idle)||none,im={idle,ready:pic(o.ready)||pic(s.ready),strike:pic(o.strike),hurt:pic(s.hurt),howl:pic(s.howl)};S.play(ACTS[n],im,o);if(idle!==none)showSpr(false);run()};
 const live=()=>S.act&&S.gate,sounds=(k,miss,dir)=>{const wait=Math.max(0,S.h-S.t)/1000;for(const[n,v,at=0]of HITSFX[k]||[["whoosh",.3],["slash",.6]]){const l=LEADS[n];if(miss&&l==null)continue;sfx(n,{vol:v,at:Math.max(0,wait+(l??at*.5)),pan:(dir||0)*.4})}};
 const number=(text,col,at,big)=>{const n=document.createElement("div");n.className="dmg"+(big?" big":"");n.textContent=text;n.style.color=col;const cr=box(card),r=box(at);n.style.left=(r.left-cr.left+r.width*(.5+(Math.random()-.5)*.3))+"px";n.style.top=(r.top-cr.top+card.scrollTop+r.height*.25)+"px";card.append(n);setTimeout(()=>n.remove(),950)};
 const shake=(amp,ms=260)=>{if(!RM)tween(ms,k=>{const a=amp*(1-k);card.style.translate=`${Math.round(Math.sin(k*40)*a)}px ${Math.round((Math.random()-.5)*a)}px`}).then(()=>card.style.translate="")};
 const addCue=(c,p,foe)=>{const C=CUES[c];if(!C)return;fitted();foe=foe||ONFOE.test(c);host(!foe||cv.parentNode===card&&!!S.act);S.cues.push({...C,t:0,pal:palOf(p),foe});if(C.re&&!S.act)start("stand");run()};
 let look=null;
 // plays an attack of yours up to the moment it lands, then waits there for the verdict
 const act=async(k,dir,big,miss,pal,auto)=>{const quick=performance.now()-lastHit<800;start(ACTS[k]?k:"blade",{d:dir||1,big:!!big,miss:!!miss,gate:!miss&&!auto,pal:palOf(pal),quick,flip:(dir||1)<0});sounds(k,miss,dir);if(auto)lastHit=performance.now();await until(miss?()=>!S.act||S.t>=S.h+170:()=>!S.act||S.t>=S.h-2)};
 return{color:th.c,get look(){return look},set look(v){look=v},stage:S,
  draw:(k,dir,big,miss,pal)=>act(k,dir,big,miss,pal),
  slash(dir,big,miss,el){const held=swingOf();let k=look?.a?heldAs(look.a,held):held;if(k==="fists"){k=dir<0?"fists":"punch";dir=-(dir||1)}return act(k,dir,big,miss,look?.al&&!(k==="arrow"&&el)?look.al:palName(el))},
  orb(miss,el,big){const s=look?.a,k=s&&SPELLY.test(s)?s:ELFX[arr(el).find(e=>ELFX[e])]||"arcane",p=palName(el);return act(k,Math.random()<.5?-1:1,big,miss,s===k&&look.al?look.al:p!=="steel"?p:"arcane")},
  pet:dir=>void act("claw",dir,false,false,"steel",1),slip(){if(live()){S.miss=true;S.gate=false}},
  cue(c,cl){addCue(c,cl||"gold")},foeCue(c,cl){addCue(c,cl||"dark",true)},
  dot(k){const a=DOTACT[k],c=DOTCUE[k]||["bubble","violet"];if(a)act(a[0],1,false,false,a[1],1);else addCue(c[0],c[1],true)},
  async enemyHit(dmg,{kind="sword",weak=false,crit=false,big=false,dir=1}={}){const spell=kind==="spell";
   if(live()){S.big=S.big||big||crit||weak;S.gate=false;await until(()=>!S.act||S.t>=S.h)}else start("jolt",{d:dir,pal:palOf(spell?"arcane":"steel"),big});
   lastHit=performance.now();sfx("thud",{vol:.5});if(spell||weak)sfx("boom",{vol:.35});if(weak){sfx("glass",{vol:.5});sfx("brass",{at:.06})}if(crit)sfx("ping");
   number(weak?`${dmg}  ×2`:String(dmg),"#ffcf4a",stage,false);
   if(weak){const w=document.createElement("div");w.className="weakfx";w.textContent=spell?"WEAK!  ×2 DAMAGE":"WEAK!";stage.append(w);setTimeout(()=>w.remove(),800)}
   await wait(Math.min(170,S.act?.stop||60)+170)},
  // ---- it attacks you
  async windup(kind,imgs,o={}){kind=HIT[kind]?kind:HIT[th.sig]?th.sig:"slash";imgs=[].concat(imgs||[]);const quick=!o.heavy&&performance.now()-lastFoe<1100,n=moveOf(name,kind,o.as,o.heavy,boss);
   start(ACTS[n]?n:"f_lunge",{kind,heavy:!!o.heavy,big:!!o.big,gate:true,quick,flip:Math.random()<.35,pal:o.violet&&!/ice|splash|arrow/.test(kind)?PAL.violet:palOf(HIT[kind].pal),strike:imgs.at(-1),ready:imgs.length>1?imgs[0]:null},true);
   sfx("growl",{vol:.35});if(n==="f_breath")for(const[a,v]of[["whoosh",.6],["rumble",.5]])sfx(a,{vol:v,at:Math.max(0,(S.h-S.t-290)/1000)});if(kind==="bolt"||kind==="dark"||kind==="fire")sfx("riser",{vol:.3,at:Math.max(0,(S.h-S.t)/1000-.5)});await until(()=>!S.act||S.t>=S.h-200)},
  async lunge(){sfx("whoosh");await until(()=>!S.act||S.t>=S.h-2)},
  async contact(dmg,big){if(live()){S.miss=false;S.gate=false}lastFoe=performance.now();
   for(const[n,v,at=0]of{slash:[["slash",.6],["thud",.6,.02]],stab:[["slash",.6],["thud",.6,.02]],fangs:[["snap",.8],["crunch",.6,.04]],claws:[["slash",.45],["slash",.45,.06],["rip",.4,.05],["thud",.6,.08]],smash:[["thud",.8],["boom",.3]],arrow:[["snap",.5],["thud",.6,.05]],splash:[["thud",.5],["crunch",.3,.05]],magma:[["thud",.5],["whoosh",.4]],fire:[["whoosh",.6],["rumble",.4]],boom:[["boom",.6]],ice:[["glass",.6]],bolt:[["thunder",.6]],dark:[["riser",.3],["thud",.7]]}[S.kind]||[["thud",.6]])sfx(n,{vol:v,at});
   shake(big?12:7);const pb=card.querySelector("#pb");number("-"+dmg,"#ff5a4a",pb);pb.classList.remove("shake");void pb.offsetWidth;pb.classList.add("shake");await wait(big?200:120)},
  async whiff(block){if(live()){S.miss=true;S.block=!!block;S.gate=false}lastFoe=performance.now();sfx("whoosh",{vol:.3})},
  async recoil(){await until(()=>!S.act||S.t>=S.h+300)},
  settle:()=>until(()=>!S.act||!S.act.foe&&S.t>=S.h+900||gone),
  async defeat(){gone=true;start("fall",{pal:PAL.steel});S.sparks(40,195,240,{v:14,c:PAL.gold,l:700});sfx("boom",{vol:.35});await wait(200)},
  resize(){geo="";if(S.act)fitted()}}}
