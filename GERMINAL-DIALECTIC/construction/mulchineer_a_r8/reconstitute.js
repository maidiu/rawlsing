"use strict";
function exercise(api,sem,stage,fields,patch){
 const m=new api.Medium(sem,stage.state),rec=stage.adverse.receipt;
 api.need(patch.operation==="reconstitute"&&patch.source.receipt===rec.id&&m.current(patch.target).version===patch.expectedVersion,"patch scope");
 const prior=rec.acts.find(a=>a.id===patch.source.act),resumed=rec.acts.find(a=>a.id===patch.source.resumed);
 const witnessed=stage.adverse.out.settlements.some(s=>s.actual.id===prior.id&&s.production.consumers.some(c=>c.id===patch.target&&c.version===patch.expectedVersion));
 api.need(witnessed,"no actual historical consumer");
 m.replace(patch.target,rec,prior,resumed,patch.meaning);
 const state=m.snapshot(),same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
 const changed=Object.keys(stage.state.nodes).filter(id=>!same(stage.state.nodes[id],state.nodes[id]));
 api.need(same(changed,[patch.target]),"unscoped graph rewrite");
 api.need(same(state.nodes[patch.target].versions[0],stage.state.nodes[patch.target].versions[0]),"earlier version lost");
 api.need(Object.keys(stage.state.receipts).every(id=>same(state.receipts[id],stage.state.receipts[id])),"history rewritten");
 const probe=s=>{const local=new api.Medium(sem,state),w=new api.Encounter(s),out=local.realize(w);return {out,receipt:w.receipt()};};
 const after=Object.fromEntries(fields.probes.map(s=>[s.id,probe(s)])),music=probe(fields.secular);
 const ops=x=>x.receipt.acts.map(a=>a.operation.op);
 for(const key of ["probe-home","probe-mara","probe-jon","probe-new"]){
  api.need(ops(stage.baseline[key]).includes("reach")&&ops(after[key]).includes("draw_back")&&!ops(after[key]).includes("reach"),"live shared change did not propagate: "+key);
 }
 api.need(ops(after["probe-home"]).includes("voice_continue")&&!ops(after["probe-home"]).includes("coupled_exchange"),"particular distinct relation and higher unity");
 api.need(after["probe-home"].out.compositions.some(c=>c.id===stage.whole&&c.combined?.state==="blocked"),"higher organization not materially obstructed");
 api.need(ops(after["probe-no-current"]).length===0,"no ongoing incoming relation");
 api.need(same(music,stage.music),"unrelated historical current affected");
 return {state,changedNodes:changed,after,music,transaction:state.transactions.at(-1)};
}
return {exercise};
