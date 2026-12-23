const H0={goblin:200,wolf:262,knight:262},IM={};
const loadArt=async()=>{for(const k in ART){IM[k]={};await Promise.all(Object.entries(ART[k]).map(([p,u])=>new Promise(r=>{const i=new Image();i.onload=r;i.src=u;IM[k][p]=i})))}};
const sizeFor=(who,img)=>H0[who]*img.height/IM[who].idle.height;
