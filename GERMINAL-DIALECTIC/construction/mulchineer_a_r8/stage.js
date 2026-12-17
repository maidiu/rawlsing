"use strict";
function stage(api,sem,seed,fields){
 const m=new api.Medium(sem,seed.state),w=new api.Encounter(fields.combined);
 const hand=w.perform({op:"reach",target:w.person,current:w.current,object:w.object});
 const voice=w.perform({op:"voice_continue",target:w.person,current:w.current,object:fields.combined.voice.motif});
 const combined=w.couple([hand,voice]);api.need(combined.state==="settled","no actual combined production");
 const rec=w.receipt(),h=m.intern(rec,rec.acts[0],"actual hand continuation"),v=m.intern(rec,rec.acts[1],"actual vocal continuation");
 api.need(h===seed.shared.hand&&v===seed.shared.voice,"re-exercised actual shared constituents");
 const whole=m.compose(rec,[seed.ids["home-1"]],"The actual returned object and own/other vocal turn become material of a further rhythmic pass; this relation is produced through the two already constituted continuations.",rec.acts[2]);
 const state=m.snapshot();
 const probe=s=>{const local=new api.Medium(sem,state),a=new api.Encounter(s),out=local.realize(a);return {out,receipt:a.receipt()};};
 const baseline=Object.fromEntries(fields.probes.map(s=>[s.id,probe(s)])),music=probe(fields.secular);
 const a=new api.Encounter(fields.adverse),out=m.realize(a);
 const reached=a.acts.find(x=>x.operation.op==="reach");api.need(reached?.effect.independent==="hand gripped and moved","actual adverse settlement");
 const recoil=a.perform({op:"draw_back",target:a.person,current:a.current,object:a.object});api.need(recoil.state==="settled"&&recoil.effect.independent==="grip released","actual changed own exertion");
 api.need(out.settlements.some(s=>s.actual.id===reached.id&&s.production.consumers.some(c=>c.id===h)),"shared constituent actually consumed in adverse occurrence");
 api.need(baseline["probe-home"].receipt.acts.some(a=>a.operation.op==="coupled_exchange"&&a.effect.independent==="other catches and returns the object in the sounding turn"),"higher unity actually productive");
 api.need(music.receipt.acts[0].effect.own.notes.join(",")==="58,56,54","historical phrase produced new actual notes");
 return {state,whole,combinedReceipt:rec,baseline,music,adverse:{out,receipt:a.receipt()}};
}
return {stage};
