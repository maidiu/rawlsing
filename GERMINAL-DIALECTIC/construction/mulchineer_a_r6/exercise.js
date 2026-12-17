"use strict";
function exercise(api,sem,stock,seed,world){
 const a={
  differentiated:api.run(sem,stock,seed,world,{initial:["differentiated"]}),
  simple:api.run(sem,stock,seed,world,{initial:["simple"]}),
  dormant:api.run(sem,stock,seed,world),
  noReprise:api.run(sem,stock,seed,world,{initial:["differentiated"],cutReprise:true}),
  noFormation:api.run(sem,stock,seed,world,{initial:["differentiated"],cutFormation:true}),
  shared:api.run(sem,stock,seed,world,{initial:["simple","differentiated"],shared:true}),
  separate:api.run(sem,stock,seed,world,{initial:["simple","differentiated"]}),
  refusal:api.run(sem,stock,seed,{...world,people:{...world.people,archive:{...world.people.archive,accept:false}}},{initial:["differentiated"]}),
  supplyCut:api.run(sem,stock,seed,{...world,supply:{...world.supply,laptop:{...world.supply.laptop,enabled:false}}},{initial:["differentiated"]})
 };
 const sends=x=>x.own.filter(v=>v.kind==="send"),pubs=x=>x.own.filter(v=>v.kind==="publish");
 const n=api.need;
 n(sends(a.differentiated).length===2&&pubs(a.differentiated).length===2,"actual continuing circuit");
 n(sends(a.simple).length===1&&pubs(a.simple).length===1,"distinct meaning produces different further contact");
 n(sends(a.differentiated)[1].practice==="translation"&&sends(a.differentiated)[1].form===a.differentiated.formations[0].id,"formed product actually consumes new contact");
 n(sends(a.differentiated)[1].text.includes("whose independent activity")&&!sends(a.noFormation)[1].text.includes("whose independent activity"),"newly acquired semantic determination causal in actual own activity");
 n(a.dormant.own.length===0&&a.dormant.world.work.length===a.differentiated.world.work.length,"independent world proceeds without actor");
 n(a.noReprise.formations.length===0&&sends(a.noReprise).length===1&&pubs(a.noReprise).length===0,"exposure alone does not form or continue");
 n(sends(a.shared).length===0&&a.shared.own[0].kind==="material_interference","no manufactured winner on shared line");
 n(sends(a.separate).length===3&&pubs(a.separate).length===3,"coactivity if material supports it");
 n(sends(a.refusal).length===1&&pubs(a.refusal).length===0&&a.refusal.formations.length===0,"independent refusal");
 n(a.differentiated.world.work.some(w=>w.tick===2&&w.part==="compare"&&w.means==="board"),"independently reopened board actually used");
 n(a.differentiated.world.work.every(w=>a.differentiated.world.supplies.some(s=>s.id===w.supply&&s.provider===w.participant)),"every asserted independent contribution has actual provision");
 n(a.supplyCut.world.resources.laptop.available&&a.supplyCut.world.resources.laptop.owner==="scribe"&&!a.supplyCut.world.work.some(w=>w.part==="transcript")&&sends(a.supplyCut).length===1,"availability and ownership without actual provision do not produce work or further contact");
 return a;
}
return {exercise};
