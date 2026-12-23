// The gallery: a few live stages are handed to whichever tiles are on screen
{const $=i=>document.getElementById(i),rm=matchMedia("(prefers-reduced-motion: reduce)").matches,imgs={};
const pic=p=>{if(!p)return null;if(!imgs[p]){imgs[p]=new Image();imgs[p].src="art/"+p+".webp"}const i=imgs[p];return i.complete&&i.naturalWidth?i:null};loadGear();
let speed=1,held=rm;const tiles=[];let marked=[];try{marked=JSON.parse(localStorage.marked||"[]")}catch{}
const keep=()=>{try{localStorage.marked=JSON.stringify(marked)}catch{}};
class Show{
 constructor(q){this.cv=document.createElement("canvas");this.S=new Stagecraft(this.cv);this.S.q=q;this.S.size(430,0);this.S.rm=rm;this.bg=null}
 put(box,e){this.box=box;this.e=e;this.S.reset();this.S.act=null;this.S.cues=[];this.bg=box.querySelector("img");box.append(this.cv);this.ready=false;this.wait=Math.random()*500;this.S.dom=(x,y,z,r)=>{const k=box.clientWidth/390;this.bg.style.transform=`translate(${x*k}px,${y*k}px) rotate(${r}rad) scale(${z+.03})`};return this}
 off(){this.cv.remove();if(this.bg)this.bg.style.transform="";this.box=this.e=null}
 start(){const{S,e}=this,w=CAST[e.who],i={};let ok=true;for(const k in w.p){i[k]=pic(w.p[k]);ok=ok&&!!i[k]}for(const k of["strike","ready"])if(e[k]){i[k]=pic(e[k]);ok=ok&&!!i[k]}if(!ok)return;
  const im={idle:i.idle,ready:i.ready||i.idle,hurt:i.hurt,strike:i.strike||i.idle,howl:i.howl};S.H0=w.h;S.k=clamp(w.h/200,.72,1.35);const ref=w.ref||i.idle.naturalHeight;S.sizeOf=m=>w.h*(m.naturalHeight||m.height)/(w.alt&&m!==i.idle?w.alt:ref);
  S.cues=[];if(e.cue){S.play(ACTS.stand,im);S.cues=[{...CUES[e.cue],t:0,pal:palOf(e.pal||"gold"),foe:e.foe??ONFOE.test(e.cue)}]}else S.play(ACTS[e.act],im,{...e.o,kind:e.kind||null,pal:palOf(e.pal||(e.kind?HIT[e.kind].pal:"steel"))});this.ready=true;this.wait=0;this.end=e.cue?S.cues[0].ms+450:S.act.ms+500;this.t=0}
 tick(ms){if(!this.e)return;if(this.wait>0&&(this.wait-=ms)>0&&!this.ready){return}if(!this.ready)return this.start();let left=ms*speed;this.t+=left;for(;left>0;left-=20)this.S.tick(Math.min(20,left));this.S.draw();if(this.t>this.end)this.start()}
}
const pool=[],live=new Map(),stageIn=(b,bg)=>{b.innerHTML="";const i=new Image();i.alt="";i.src="art/bg_"+bg+".webp";b.append(i)};
for(const[id,title,note,list]of CATALOG){const a=document.createElement("a");a.href="#"+id;a.textContent=title;$("jump").append(a);const s=document.createElement("section");s.id=id;const h=document.createElement("h2"),p=document.createElement("p"),g=document.createElement("div");h.textContent=title;p.textContent=note;g.className="g";s.append(h,p,g);$("all").append(s);
 for(const e of list){const t=document.createElement("button");t.className="t";const st=document.createElement("span"),b=document.createElement("b"),u=document.createElement("small");st.className="st";stageIn(st,CAST[e.who].bg);b.textContent=e.n;u.textContent=e.u||"";t.append(st,b,u);t.onclick=()=>open(tiles.indexOf(t));t.e=e;t.key=title+": "+e.n;t.st=st;g.append(t);tiles.push(t)}}
const see=new IntersectionObserver(es=>{for(const x of es){const t=x.target;if(x.isIntersecting){if(!live.has(t))live.set(t,(pool.pop()||new Show(1)).put(t.st,t.e))}else if(live.has(t)){const s=live.get(t);s.off();pool.push(s);live.delete(t)}}},{rootMargin:"0px",threshold:.12});for(const t of tiles)see.observe(t);
// ---- the big view
let at=0,show=null;const showMarks=()=>{for(const t of tiles)t.classList.toggle("bad",marked.includes(t.key));$("list").textContent=marked.length?marked.join(", "):'Nothing yet. Open an attack and tap "Needs work".';$("bad").setAttribute("aria-pressed",marked.includes(tiles[at].key))};
const open=i=>{at=(i+tiles.length)%tiles.length;const t=tiles[at];show=show||new Show(2);if(show.e)show.off();stageIn($("bs"),CAST[t.e.who].bg);show.put($("bs"),t.e).wait=0;$("bn").textContent=t.e.n;$("bu").textContent=t.e.u||"";showMarks();if(!$("big").open)$("big").showModal()};
$("prev").onclick=()=>open(at-1);$("next").onclick=()=>open(at+1);$("again").onclick=()=>show.start();$("bs").onclick=()=>show.start();$("shut").onclick=()=>$("big").close();$("big").onclose=()=>show?.off();
$("bad").onclick=()=>{const k=tiles[at].key;marked=marked.includes(k)?marked.filter(x=>x!==k):[...marked,k];keep();showMarks()};
$("copy").onclick=async()=>{const b=$("copy");try{await navigator.clipboard.writeText("Needs work: "+marked.join(", "));b.textContent="Copied"}catch{b.textContent="Couldn't copy. Select the text above."}setTimeout(()=>b.textContent="Copy the list",1800)};
const setSpeed=v=>{speed=+v;for(const b of document.querySelectorAll("[data-v]"))b.setAttribute("aria-pressed",+b.dataset.v===speed)};document.querySelectorAll("[data-v]").forEach(b=>b.onclick=()=>setSpeed(b.dataset.v));setSpeed(1);
const hold=v=>{held=v;$("hold").textContent=v?"Play":"Pause";$("hold").setAttribute("aria-pressed",v)};$("hold").onclick=()=>hold(!held);hold(held);
let last=performance.now(),odd=0,slow=0;const loop=now=>{const ms=clamp(now-last,0,100);last=now;if($("big").open)show.tick(ms);else{slow=slow*.95+(ms>24?.05:0);odd^=1;let i=0;for(const s of live.values()){i++;s.due=(s.due||0)+ms;if(held&&s.ready)s.due=0;else if(slow<.5||i%2===odd){s.tick(s.due);s.due=0}}}requestAnimationFrame(loop)};
showMarks();requestAnimationFrame(loop);window.__demo={show0:Show,tiles,live,open,get show(){return show}}}
