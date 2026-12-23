import json,re,subprocess,os,shutil
from PIL import Image
R="/home/user/ThePath/";S="/tmp/claude-0/s/521463325850/scratchpad/";O=R+"studio/attack-demo/"
os.makedirs(O+"art",exist_ok=True);os.makedirs(O+"gear",exist_ok=True)
W=open(R+"web/index.html").read()
i=W.index("const SKFX={};");j=W.index("const KINDFX=",i)
sk=json.loads(subprocess.check_output(["node","-e",W[i:j]+";console.log(JSON.stringify(SKFX))"]))
eng="\n".join(open(S+"studio/"+f).read() for f in("stage2.js","acts.js","foes.js","cues.js"));open(O+"engine.js","w").write(eng)
for g in re.search(r'GEARS="([^"]+)"',eng)[1].split():shutil.copy(R+f"assets/gear/{g}.webp",O+"gear/")
def art(name,src,mx=440):
    f=O+"art/"+name+".webp"
    im=Image.open(R+"assets/"+src).convert("RGBA");k=min(1,mx/max(im.height,1));im=im.resize((round(im.width*k),round(im.height*k)),Image.LANCZOS) if k<1 else im;im.save(f,quality=84,method=6);return im.size
def group(names,spr,box=1):
    # one shared scale, so a pose that is drawn taller stays taller
    sz={n:Image.open(R+"assets/"+s).size for n,s in spr.items()};k=min(1,440/sz[next(iter(sz))][1]);out={}
    for n,s in spr.items():
        f=O+f"art/{names}_{n}.webp"
        if os.path.exists(f) and os.path.getmtime(f)>os.path.getmtime(R+"assets/"+s):out[n]=Image.open(f).size;continue
        im=Image.open(R+"assets/"+s).convert("RGBA");im=im.resize((max(1,round(im.width*k)),max(1,round(im.height*k))),Image.LANCZOS) if k<1 else im;im.save(O+f"art/{names}_{n}.webp",quality=84,method=4);out[n]=im.size
    return out,k
sp=lambda n:"sprites/"+n+".png";vo=lambda n:"volcano/"+n+".png";ca=lambda n:"castle/web/"+n+".webp";th=lambda n:"theater/web/"+n+".webp"
C={}
def cast(key,bg,h,spr,p,alt=None):
    sz,k=group(key,spr);w0,h0=sz["idle"];h=min(h,round(372*h0/w0));C[key]=dict(bg=bg,h=h,p={a:f"{key}_{b}" for a,b in p.items()})
    if alt:C[key]["alt"]=round(alt*k)
cast("goblin","forest",200,dict(idle=sp("goblin_idle"),alert=sp("goblin_alert"),stab=sp("goblin_stab"),hurt=sp("goblin_hurt"),bomb=sp("goblin_bombprep"),throw=sp("goblin_throw")),dict(idle="idle",ready="alert",hurt="hurt"))
cast("slime","forest",190,dict(idle=sp("slime_idle"),slither=sp("slime_slither"),spit=sp("slime_spit"),hurt=sp("slime_split")),dict(idle="idle",ready="slither",hurt="hurt"))
cast("thief","forest",215,dict(idle=sp("thief_idle"),sneak=sp("thief_sneak"),stab=sp("thief_stab"),steal=sp("thief_steal"),hurt=sp("thief_hurt")),dict(idle="idle",ready="sneak",hurt="hurt"))
cast("dog","forest",185,dict(idle=sp("dog_idle"),snarl=sp("dog_snarl"),leap=sp("dog_leap"),bite=sp("dog_bite1"),hurt=sp("dog_hurt")),dict(idle="idle",ready="snarl",hurt="hurt"))
cast("hound","forest",230,dict(idle=sp("hound_sheet_0"),a=sp("hound_sheet_1"),b=sp("hound_sheet_2"),c=sp("hound_sheet_4")),dict(idle="idle",ready="a"))
cast("wolf","forest",262,dict(idle=sp("werewolf_0"),howl=sp("werewolf_1"),slash=sp("werewolf_2")),dict(idle="idle",howl="howl"))
for k,f,h in(("imp","imp",205),("bat","bat",190),("magma","magma_slime",190),("lava","lava_hound",235)):cast(k,"volcano",h,dict(idle=vo(f)),dict(idle="idle"))
cast("cultist","volcano",225,dict(idle=vo("cultist_0"),a=vo("cultist_1"),b=vo("cultist_2")),dict(idle="idle",ready="a"))
cast("dragon","volcano",285,dict(idle=vo("dragon_idle"),roar=vo("dragon_roar"),breath=vo("dragon_breath")),dict(idle="idle",howl="roar"))
for k,f,h in(("squire","soldier",220),("archer","archer",220),("stalker","shade",220),("wraith","wraith",225),("dread","bulwark",245),("sentinel","twinshield",230),("warden","elite",262)):cast(k,"castle",h,dict(idle=ca(f)),dict(idle="idle"))
B="black_knight_"
cast("knight","castle",262,dict(idle=ca(B+"helmet"),slash=ca(B+"slash"),staff=ca(B+"staff"),bow=ca(B+"bow"),over=ca(B+"overdrive")),dict(idle="idle"),314)
cast("hollow","castle",262,dict(idle=ca(B+"smoke_a"),slash=ca("hollow_slash"),staff=ca("hollow_staff"),bow=ca("hollow_bow"),over=ca("hollow_overdrive")),dict(idle="idle"),314)
J="jester_";cast("jester","theater",262,dict(idle=ca(J+"idle"),slash=ca(J+"slash"),staff=ca(J+"staff"),bow=ca(J+"bow"),over=ca(J+"overdrive")),dict(idle="idle"))
cast("jack","theater",240,dict(idle=th("jack_in_box")),dict(idle="idle"))
for b in("forest","castle","volcano","theater"):
    f=S+f"studio/bg_{b}.png"
    if os.path.exists(f):
        im=Image.open(f).convert("RGB");im.resize((470,round(im.height*470/im.width)),Image.LANCZOS).save(O+f"art/bg_{b}.webp",quality=76,method=6)
    else:print("no bg",b)
def used(kind,a,pal=None):return [n for n,v in sk.items() if v.get(kind)==a and (pal is None or v.get(kind+"l")==pal)]
def say(l,pre="Used by "):
    l=list(l);return pre+", ".join(l[:6])+(f" and {len(l)-6} more" if len(l)>6 else "") if l else ""
P=lambda n,act,u="",pal=None,who="goblin",**o:dict(n=n,act=act,u=u,who=who,**({"pal":pal} if pal else {}),**({"o":o} if o else {}))
U=lambda n,a,l=None,who="goblin",x="":P(n,a,say(used("a",a,l),x+"Used by "),{"earth":"earth","lightning":"lightning",None:None}.get(l,l),who)
F=lambda who,n,act,kind,u="",strike=None,ready=None,heavy=False,pal=None:dict(n=n,act=act,kind=kind,u=u,who=who,o=dict(heavy=heavy),**({"strike":f"{who}_{strike}"} if strike else {}),**({"ready":f"{who}_{ready}"} if ready else {}),**({"pal":pal} if pal else {}))
CUES=dict(shield="Shield",wall="Wall",spark="Static",heal="Heal",bubbles="Big gulp",aura="Power up",smoke="Vanish",aim="Take aim",bind="Bind",curse="Curse",shout="Shout",stars="Dizzy",flash="Flash",dust="Sand throw",loot="Steal",card="Pick a card",friend="Call a friend",orbit="Orbit",lava="Lava floor",hail="Hail",volley="Arrow rain",call="Call it down")
PN=dict(guard="gold",arcane="magic",fire="fire",ice="ice",earth="earth",dark="shadow",poison="poison",lightning="lightning",heal="green",gold="gold",blood="blood",smoke="smoke",mind="mind",silver="silver")
seen=[]
for n,v in sk.items():
    if v.get("c") and (v["c"],v.get("cl")) not in seen:seen.append((v["c"],v.get("cl")))
order=list(CUES);seen.sort(key=lambda q:order.index(q[0]))
cues=[]
for c,l in seen:
    many=sum(1 for q in seen if q[0]==c)>1
    if c=="stars" or c not in CUES:pass
    cues.append(dict(n=CUES[c]+(f", {PN.get(l,l)}" if many and l else ""),cue=c,who="goblin",u=say(used("c",c,l)),**({"pal":l} if l else {})))
AN=dict(uppercut="Uppercut",punch="Punch",palm="Palm strike",kick="Kick",slam="Body slam",shield="Shield bash",knife="Thrown knife",knives="Magic daggers",coins="Coin throw",dice="Dice roll",whirl="Whirlwind",cross="Cross cut",pierce="Pierce",shade="Shadow strike",bolted="Shock strike",quake="Ground slam",smash="Heavy smash",blade="Cut",dagger="Flurry",twin="Flurry",arrow="Bow skill",
 missile="Magic missile",beam="Magic beam",mind="Mind spike",push="Force push",drain="Life drain",breath="Hot pepper",lob="Potion bomb",spear="Ice spear",meteor="Meteor",bolt="Thunder")
SP="missile beam mind push drain breath lob spear meteor bolt".split()
pairs=[]
for n,v in sk.items():
    if v.get("a") and (v["a"],v.get("al")) not in pairs:pairs.append((v["a"],v.get("al")))
def skl(a,l):
    t=AN[a]+(f", {PN.get(l,l)}" if l and (a in("blade","dagger","twin") or sum(1 for q in pairs if q[0]==a)>1 and l not in("arcane",None)) else "");return P(t,a,say(used("a",a,l)),l)
CAT=[["weapons","Weapons","A plain attack with each kind of weapon. Only the hammer is ever seen.",[
 P("Sword","blade","Swords and blades"),P("Dagger","dagger","Two quick cuts, one hand"),P("Twin daggers","twin","One from each side"),P("Rapier and spear","thrust","One straight stab"),P("Axe","chop","Splits from above"),P("Hammer","smash","Falls out of the sky"),P("Hammer, big hit","smash","A critical or a weakness",big=True),P("Frying pan","bonk","Bonk"),P("Staff","staff","A blunt hit with a spark"),P("Sickle and hook","hook","Yanks them toward you"),P("Claws","claw","Four fast lines"),P("Fists","fists","A jab, then the big one"),P("Miss","blade","They lean away",miss=True)]],
 ["bow","Bow","Your painted arrow: drawn, loosed, and what happens when it lands.",[
 P("Arrow","arrow","Sticks and splashes"),P("Arrow on armor","arrow","Snaps and spins away",who="knight",glance=True,dry=True),P("Arrow, miss","arrow","Flies off past them",miss=True),P("Fire arrow","arrow","",pal="fire"),P("Ice arrow","arrow","",pal="ice"),P("Shadow arrow","arrow","",pal="dark"),dict(n="Arrow rain",cue="volley",who="goblin",u="Comes down at the start of each turn",pal="wind"),F("archer","Shot at you","f_shoot","arrow","Cracks the screen")]],
 ["skills","Skills","Moves you buy or find.",[skl(a,l) for a,l in pairs if a not in SP and a!="arrow"]],
 ["spells","Spells","Magic, by element and by kind.",[P("Fire","fire","Fireball","fire"),P("Ice","ice","Icicle","ice"),P("Lightning","bolt","Lightning Bolt, "+", ".join(used("a","bolt")),"lightning"),P("Earth","quake","Rock Spike, Ground Slam","earth"),P("Shadow","dark","Dark spells","dark"),P("Silver","silver","Silver spells","silver"),P("Pure magic","arcane","Magic Blast","arcane")]+[skl(a,l) for a,l in pairs if a in SP and a!="bolt"]],
 ["helpers","Guards and tricks","On you, the whole screen lights up. On them, it plays on them.",[dict(F("goblin","You guard a hit","f_lunge","stab","The blow stops dead","stab"),o=dict(miss=True,block=True))]+cues+[dict(n="You are on fire",cue="singe",who="goblin",u="Each turn while you burn",pal="fire",foe=0),dict(n="Poison ticking",cue="bubble",who="goblin",u="Each turn while poisoned",pal="poison"),dict(n="Bleeding",cue="drip",who="goblin",u="Each turn while bleeding",pal="blood"),dict(n="Burning",cue="lick",who="goblin",u="Each turn while on fire",pal="fire")]],
 ["forest","Forest","How each one comes at you.",[F("goblin","Goblin","f_lunge","stab","Stab","stab"),F("goblin","Goblin bomb","f_hurl","boom","Big attack","throw","bomb",True),F("slime","Slime","f_spit","splash","Spit","spit"),F("slime","Slime slam","f_flop","splash","Big attack",None,None,True),F("thief","Thief","f_blink","stab","Out of the shadows","stab"),F("dog","Wild Dog","f_pounce","fangs","Bite","bite"),F("hound","Iron Hound","f_pounce","fangs","Elite","b"),F("hound","Iron Hound charge","f_ram","fangs","Big attack","c",None,True),F("wolf","Werewolf","f_claw","claws","Boss","slash"),F("wolf","Werewolf howl","f_howl","claws","Boss, big attack","slash",None,True)]],
 ["volcano","Volcano","How each one comes at you.",[F("imp","Fire Imp","f_hurl","fire","Throws fire"),F("bat","Ember Bat","f_swoop","fangs","Swoop"),F("magma","Magma Slime","f_spit","magma","Spit"),F("magma","Magma Slime slam","f_flop","magma","Big attack",heavy=True),F("cultist","Ash Cultist","f_cast","fire","Casts","b"),F("lava","Lava Hound","f_pounce","fangs","Elite"),F("lava","Lava Hound charge","f_ram","fangs","Big attack",heavy=True),F("dragon","Dragon","f_dive","claws","Boss","roar"),F("dragon","Dragon breath","f_breath","fire","Boss, big attack","breath",None,True)]],
 ["castle","Castle","How each one comes at you.",[F("squire","Hollow Squire","f_lunge","slash","Cut"),F("squire","Hollow Squire cleave","f_cleave","slash","Big attack",heavy=True),F("archer","Duskbow Hunter","f_shoot","arrow","Shot"),F("stalker","Gloam Stalker","f_blink","stab","From behind"),F("wraith","Umbral Wraith","f_cast","dark","Casts"),F("sentinel","Riven Sentinel","f_slam","smash","Shield slam"),F("sentinel","Riven Sentinel charge","f_ram","smash","Big attack",heavy=True),F("dread","Dreadguard","f_cleave","slash","Elite"),F("dread","Dreadguard slam","f_slam","slash","Big attack",heavy=True),F("warden","Black Warden","f_cleave","slash","Gate boss"),F("warden","Black Warden slam","f_slam","slash","Big attack",heavy=True),
  F("knight","Black Knight","f_blade","slash","Boss","slash",pal="dark"),F("knight","Black Knight, bow","f_shoot","arrow","Boss","bow"),F("knight","Black Knight, spell","f_cast","fire","Boss","staff"),F("knight","Black Knight, split","f_split","slash","Boss, big attack","slash",None,True,"dark"),F("hollow","Hollow Knight","f_blade","slash","Second form","slash",pal="dark"),F("hollow","Hollow Knight, spell","f_cast","dark","Second form","staff"),F("hollow","Hollow Knight, split","f_split","slash","Second form, big attack","over",None,True,"dark")]],
 ["theater","Theater","Her stage. The mirrored monsters use the same moves in other colors.",[F("jack","Jack-in-the-Box","f_flop","smash","Elite"),F("jack","Jack-in-the-Box spring","f_spring","smash","Big attack",heavy=True),F("jester","Jester","f_blink","stab","Secret boss","slash",pal="dark"),F("jester","Jester, bow","f_shoot","arrow","Secret boss","bow"),F("jester","Jester, spell","f_cast","bolt","Secret boss","staff"),F("jester","Jester, split","f_split","slash","Secret boss, big attack","over",None,True,"dark")]]]
open(O+"catalog.js","w").write("// who stands on the stage, and every attack in the game\nconst CAST="+json.dumps(C)+";\nconst CATALOG=[\n"+",\n".join('["%s",%s,%s,[\n %s]]'%(a,json.dumps(b),json.dumps(c),",\n ".join(json.dumps(e) for e in l)) for a,b,c,l in CAT)+"];\n")
shutil.copy(S+"demo/page.html",O+"index.html");shutil.copy(S+"demo/demo.js",O)
miss={v.get("a") for v in sk.values()}-{None}-{e.get("act") for c in CAT for e in c[3]};print("tiles",sum(len(c[3]) for c in CAT),[len(c[3]) for c in CAT],"not shown:",miss)
