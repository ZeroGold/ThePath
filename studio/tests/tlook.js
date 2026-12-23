const {chromium}=require('playwright');(async()=>{const b=await chromium.launch(),p=await b.newPage({viewport:{width:390,height:735}});let bad=0;const ok=(c,m)=>{console.log(c?'ok':'FAIL',m);if(!c)bad++};p.on('pageerror',e=>ok(false,e.message));p.setDefaultTimeout(9000);
const U=process.env.BASE+'/index.html',clear=()=>p.evaluate(()=>{document.getElementById('tut')?.remove();document.querySelectorAll('.sheet,.shgone').forEach(e=>Element.prototype.remove.call(e))});
await p.goto(U);await p.waitForTimeout(900);await clear();
ok(await p.evaluate(()=>__t.P.look)==='plain','starts plain');
await p.evaluate(()=>{__t.character()});await p.waitForTimeout(900);await p.screenshot({path:'ui/look0.png'});
await p.click('.por');ok(await p.evaluate(()=>__t.P.look)==='plume','portrait tap swaps');await p.click('.por');ok(await p.evaluate(()=>__t.P.look)==='plain','and back');await p.screenshot({path:'ui/look0.png'});await p.click('[data-look=plume]');await p.waitForTimeout(500);
ok((await p.getAttribute('.chr .por img','src')).includes('plume'),'portrait changes');ok((await p.getAttribute('#knImg','href')).includes('knight_walk_0'),'map knight changes');
ok(await p.evaluate(()=>document.querySelectorAll('[data-look].on').length===1&&document.querySelector('[data-look=plume]').getAttribute('aria-pressed')==='true'),'one chosen');
await p.evaluate(()=>document.querySelector('.looks').scrollIntoView({block:'center'}));await p.screenshot({path:'ui/look1.png'});
await clear();await p.evaluate(()=>{__t.inventory()});await p.waitForTimeout(400);ok((await p.getAttribute('.doll .kn img','src')).includes('plume'),'inventory figure changes');
const K='thepath.dev.save',I=process.env.BASE+'/intro.html',look=()=>p.evaluate(()=>__t.P.look);
await p.goto(I);await p.waitForTimeout(700);await p.evaluate(()=>{document.getElementById('tut')?.remove();__t.character()});await p.waitForTimeout(500);
await p.evaluate(()=>document.querySelector('[data-look=plume]').click());ok(await p.evaluate(K=>JSON.parse(localStorage.getItem(K)).P.look,K)==='plume','saved');
await p.reload();await p.waitForTimeout(700);ok(await look()==='plume','kept after reload');
for(const [w,l] of [[1,'plume'],[0,'plain']]){await p.goto(U);await p.evaluate(([K,w])=>{const z=JSON.parse(localStorage.getItem(K));delete z.P.look;z.P.wins=w;localStorage.setItem(K,JSON.stringify(z))},[K,w]);await p.goto(I);await p.waitForTimeout(700);ok(await look()===l,`old save with ${w} wins is ${l}`)}
const q=await b.newPage({viewport:{width:390,height:735}});q.on('pageerror',e=>ok(false,e.message));await q.goto(U);await q.waitForTimeout(700);
await q.evaluate(()=>{document.getElementById('tut')?.remove();document.querySelectorAll('.sheet').forEach(e=>Element.prototype.remove.call(e))});
if(await q.evaluate(()=>typeof __t.firstPick==='function')){await q.evaluate(()=>{__t.firstPick()});await q.waitForTimeout(900);await q.screenshot({path:'ui/look2.png'});const o=await q.evaluate(()=>__t.P.look);const n=o==='plume'?'plain':'plume';await q.click(`[data-look=${n}]`);ok(await q.evaluate(()=>__t.P.look)===n,'new game choice works');ok(await q.evaluate(()=>document.querySelector('#go1').disabled),'still needs a weapon and skill')}else ok(false,'no firstPick hook');
console.log(bad?'FAILED':'ALL PASS');await b.close();process.exit(bad?1:0)})()
