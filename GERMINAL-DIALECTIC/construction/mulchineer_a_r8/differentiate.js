"use strict";
function exercise(api,sem,prior,positive,patch,heldout,stage){
 const m=new api.Medium(sem,prior.state),rec=positive.receipt;
 api.need(patch.operation==="differentiate"&&patch.source.receipt===rec.id&&m.current(patch.target).version===patch.expectedVersion,"patch scope");
 const before=rec.acts.find(a=>a.id===patch.source.act),after=rec.acts.find(a=>a.id===patch.source.resumed);
 api.need(positive.first.settlements.some(s=>s.actual.id===before.id&&s.production.consumers.some(c=>c.id===patch.target&&c.version===patch.expectedVersion)),"prior constituent not actually exercised");
 m.differentiate(patch.target,rec,after,patch.meaning);
 const state=m.snapshot(),same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
 const changed=Object.keys(prior.state.nodes).filter(id=>!same(prior.state.nodes[id],state.nodes[id]));
 api.need(same(changed,[patch.target]),"unscoped graph rewrite");
 api.need(same(state.nodes[patch.target].versions.slice(0,-1),prior.state.nodes[patch.target].versions),"earlier versions lost");
 api.need(Object.keys(prior.state.receipts).every(id=>same(state.receipts[id],prior.state.receipts[id])),"earlier history rewritten");
 function probe(s,st){const a=new api.Medium(sem,st),w=new api.Encounter(s);const out=a.realize(w);return {out,receipt:w.receipt()};}
 const comparison=Object.fromEntries(heldout.scenes.map(s=>[s.id,{before:probe(s,prior.state),after:probe(s,state)}]));
 const ops=x=>x.receipt.acts.map(a=>a.operation.op);
 for(const k of ["different-jon","different-home","different-mara","different-unfamiliar"]){
  api.need(ops(comparison[k].before).includes("draw_back")&&ops(comparison[k].after).includes("reach_waiting"),"differentiation not actually productive");
 }
 api.need(ops(comparison["plain-jon"].after).includes("draw_back"),"no universal restoration");
 api.need(!ops(comparison["different-home"].before).includes("coupled_exchange")&&ops(comparison["different-home"].after).includes("coupled_exchange"),"actual higher production not restored");
 api.need(comparison["different-unfamiliar"].after.receipt.acts[0].effect.independent==="hand gripped and moved","no claim that new contact guarantees independent outcome");
 api.need(same(state.nodes[stage.whole],prior.state.nodes[stage.whole]),"higher formation rewritten");
 return {state,changedNodes:changed,comparison,transaction:state.transactions.at(-1)};
}
return {exercise};
