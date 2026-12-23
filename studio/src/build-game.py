# Done its job: the animations are in web/index.html now. Running this again would undo later changes to the game.
import re,sys
P="/home/user/ThePath/web/index.html";D="/tmp/claude-0/s/521463325850/scratchpad/studio/"
import subprocess
s=subprocess.check_output(["git","-C","/home/user/ThePath","show","948ed99:web/index.html"]).decode()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:110]);s=s.replace(a,b)
def cut(a,b,new):
    global s
    i=s.index(a);j=s.index(b,i);assert s.count(a)==1,a;s=s[:i]+new+s[j:]
# old drawings out
cut("function animKit({","// what an enemy's blow looks like when it reaches you","")
cut("function foeKit(overlay)","const SPELLY=","")
cut("function makeFX(card,stage","// a sprite drawn as a pure shade","const{makeFX,loadGear}=(()=>{\n"+"\n".join(open(D+f).read().strip() for f in["stage2.js","acts.js","foes.js","cues.js","ingame.js"])+"\nreturn{makeFX,loadGear}})();\n\n")
i=s.index(".whiteout{position");j=s.index("#over{position",i);s=s[:i]+""".bscreen>.sfxc,.bscreen>.dmg{position:absolute}.bscreen>.dmg{z-index:6}
.sfxc{position:absolute;pointer-events:none;max-width:none;max-height:none;z-index:2}
.bscreen .stage>.scn,.bscreen .stage::after{transform:var(--cam,none);transform-origin:50% 62%}
"""+s[j:]
r(".weakfx{position:absolute;top:30%",".weakfx{position:absolute;z-index:6;top:30%")
k=s.index("// Every attack: wind-up, lunge at the camera");k2=s.index("const RM=matchMedia",k)
s=s[:k]+"// How attacks look. The acts themselves are choreographed below, in Stagecraft\n"+s[k2:]
# battle wiring
r('const fx=makeFX(c,c.querySelector("#st"),c.querySelector("#sprw"),spr,name);','const fx=makeFX(c,c.querySelector("#st"),c.querySelector("#sprw"),spr,name,()=>({...E,rest:restSrc,ready:isBoss?null:arr(E.intro)[0],howl:isBoss&&(!E.kind||E.kind==="dragon")?E.intro:null}));')
r('const petHit=()=>{fx.draw("claw",Math.random()<.5?-1:1,false,false,HUE.null)};','const petHit=()=>fx.pet(Math.random()<.5?-1:1);')
r("function slipped(){const st=HS.step;","function slipped(){fx.slip();const st=HS.step;")
r("await fx.windup();\n  if(imgs)play(imgs,900);\n","await fx.windup(foeLook(name,text,B.hitAs),imgs,{heavy,big:bonus>0||heavy,as:B.hitAs,violet:!!F||/Wraith|Stalker|Squire|Warden|Sentinel|Dreadguard/.test(name)});\n")
r("B.block=null;fx.whiff();","B.block=null;fx.whiff(1);");r("B.parry=null;fx.whiff();","B.parry=null;fx.whiff(1);")
r("await fx.contact(dmg,bonus>0||heavy,foeLook(name,text,B.hitAs),!!F||/Wraith|Stalker|Squire|Warden|Sentinel|Dreadguard/.test(name));","await fx.contact(dmg,bonus>0||heavy);")
r("async function reveal(){lock(true);","async function reveal(){lock(true);await fx.settle();")
r("await shadowed();B.echo=false;await wait(700);if(over)return;bars();if(ehp<=0)return win();if(again()){await wait(400);return lock(false)}await wait(400);enemyTurn()","await shadowed();B.echo=false;await wait(500);if(over)return;bars();if(ehp<=0)return win();if(again()){await wait(400);return lock(false)}await wait(300);enemyTurn()")
r("let restSrc=E.idle;const setRest","const setRest");r("let F=null,HS=null;const items0","let F=null,HS=null,restSrc=E.idle;const items0")
r("if(l?.c)fx.cue(l.c,l.cl)","if(l?.c&&!(l.a===\"shield\"&&l.cl===\"guard\"))fx.cue(l.c,l.cl)")
i=s.index("const heldAs=");j=s.index("\n",i);s=s[:i]+'const heldAs=(a,held)=>held==="arrow"&&/^(blade|dagger|twin|cross|pierce|smash|whirl|shade)$/.test(a)?"arrow":held==="fists"&&/^(blade|dagger|twin|pierce|smash)$/.test(a)?"punch":a==="blade"?held:a==="smash"?held==="smash"||held==="bonk"?held:"chop":a;'+s[j:]
r('if(/arrow/i.test(t)&&!as)return"arrow";','if(/arrow/i.test(t)&&!as)return"arrow";if(/\\bcuts?\\b/i.test(t)&&!as)return"slash";')
r("reset();load();boot();","reset();load();boot();setTimeout(loadGear,1500);")
r('if(h)write(`The heat burns you, too (${h}).`,"weak")','if(h){fx.cue("singe","fire");write(`The heat burns you, too (${h}).`,"weak")}')
r('if(HS.pburn>0){HS.pburn--;','if(HS.pburn>0){HS.pburn--;fx.cue("singe","dark");')
r('her chest blazing… a fire breath is coming!",[E.breath],1200)','her chest blazing… a fire breath is coming!",[E.intro],1200)')
r('if(w.fist)return"punch"','if(w.fist)return"fists"')
r("Hunting Knife|Thief's Pair|Twin Fangs|Ember Twins|Echoes","Hunting Knife|Echoes")
r('Night Dirk)$/,"dagger"],','Night Dirk)$/,"dagger"],[/^(Thief\'s Pair|Twin Fangs|Ember Twins)$/,"twin"],')
r('A("dagger","Poison Flurry","poison")','A("twin","Poison Flurry","poison")')
r('BYWEAPON={dagger:"stab",','BYWEAPON={dagger:"stab",twin:"stab",fists:"smash",')
r('punch:[["thud",.6]],','punch:[["thud",.6]],fists:[["thud",.7]],')
# matched pairs: weapons that ask for two stats pay 2.75 for every point you have in both
r("by=Object.entries(w.sc||{}).reduce((a,[k,v])=>a+v*sv(k),0),","by=Object.entries(w.sc||{}).reduce((a,[k,v])=>a+v*sv(k),0)+arr(w.pair).filter(Boolean).reduce((a,q)=>a+PAIR*Math.min(...q.split(\"+\").map(sv)),0),")
r("const wDmg=","const PAIR=2.75;   // for each point you have in both of a two-stat weapon's stats\nconst wDmg=")
for n,q in [('"Yew Bow":{','str+dex'),('Spellblade:{','str+int'),('"Storm Spear":{','dex+int'),('"Quake Maul":{','str+def'),('"Night Dirk":{','dex+con'),('Moonhowl:{','str+dex'),('Nightfall:{','str+dex')]:
    m=re.findall(r'\n '+re.escape(n)+r'(?:bow:1,)?atk',s);assert len(m)==1,(n,m)
    r("\n "+n,"\n "+n+f'pair:"{q}",')
r('if(S&&!plain){add(S[1]);o.line=S[2]}o.notes=uni(A.made?A.notes:WNOTES(A)','{const v=uni(A.pair,Z.pair);if(v)o.pair=v}if(S&&!plain){add(S[1]);o.line=S[2]}o.notes=uni(A.made?A.notes:WNOTES(A)')
r(".bscreen>.sfxc,.bscreen>.dmg{position:absolute}.bscreen>.dmg{z-index:6}\n","");r(".bscreen>.bsky{position:absolute;inset:0;",".bscreen>.sfxc,.bscreen>.dmg{position:absolute}.bscreen>.dmg{z-index:6}.bscreen>.bsky{position:absolute;inset:0;");open(P,"w").write(s);print(len(s))
