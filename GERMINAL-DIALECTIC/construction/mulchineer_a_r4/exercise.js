"use strict";
function exercise(sem,api,f,m,prior){
 const J2=prior.result.product;
 function branch(form){
  const production=sem.produce(form,m.projection),w=new api.World(m.world),session={};
  if(production.state!=="made")return {production,world:w.snapshot()};
  const proposal={bindings:{x:m.projection.source},made:{"root.0.input":{input:m.projection.sourceText,text:production.text}}};
  const first=api.construct(w,J2,proposal,session),before=w.snapshot();
  w.advance();const second=api.construct(w,J2,proposal,session),after=w.snapshot();
  return {production,first,before,second,after};
 }
 const actual=branch(f.formed),earlier=branch(f.alternative);
 // Causal cut: same formed eligibility, same semantic projection, same
 // historical procedural J2 and world, but substitute the earlier meaning.
 const substituted=branch({...f.formed,id:"SEMANTIC-BODY-SUBSTITUTION",expression:f.alternative.expression});
 const controls=Object.fromEntries(Object.entries(m.controls).map(([k,p])=>[k,sem.produce(f.formed,p)]));
 const check=sem.need;
 check(actual.production.state==="made"&&actual.first.result.state==="waiting"&&actual.second.result.state==="settled","actual productive circuit");
 check(earlier.second.result.state==="settled"&&substituted.second.result.state==="settled","contrast settlement");
 check(actual.production.text!==substituted.production.text&&earlier.production.text===substituted.production.text,"semantic body is causal");
 check(actual.after.acts[0].request.text===actual.production.text&&substituted.after.acts[0].request.text===substituted.production.text,"actual text from semantic form");
 check(controls.sameTermsNoMediation.state==="unbound"&&controls.mediationNoWithdrawal.state==="unbound"&&controls.ambiguous.state==="underdetermined"&&controls.masked.state==="blocked","nonformation and ambiguity");
 return {actual,earlier,substituted,controls};
}
return {exercise};
