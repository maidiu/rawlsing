"use strict";
function exercise(sem,api,f,m,prior){
 function branch(form){
  const production=sem.conjoin(form,m.projection),w=new api.World(m.world),session={};
  if(production.state!=="made")return {production,world:w.snapshot()};
  const proposal={bindings:{x:m.projection.source},made:{"root.0.input":{input:m.projection.sourceText,text:production.text}}};
  const first=api.construct(w,prior.result.product,proposal,session),before=w.snapshot();
  w.advance();const second=api.construct(w,prior.result.product,proposal,session),after=w.snapshot();
  return {production,first,before,second,after};
 }
 const simple=branch(f.simple),differentiated=branch(f.differentiated);
 const noConnection=sem.conjoin(f.differentiated,{...m.projection,facts:m.projection.facts.slice(1)});
 const check=sem.need;
 check(simple.second.result.state==="settled"&&differentiated.second.result.state==="settled","actual settlement");
 check(simple.production.text!==differentiated.production.text,"closed historical product determines actual question");
 check(Object.keys(simple.production.openOrigins).length===0&&Object.keys(differentiated.production.openOrigins).length===3,"unmapped historical terms become new open roles, not supplied new facts");
 check(differentiated.after.acts[0].request.text===differentiated.production.text&&simple.after.acts[0].request.text===simple.production.text,"actual own act consumes conjunction");
 check(noConnection.state==="unbound","missing connective relation");
 return {simple,differentiated,noConnection};
}
return {exercise};
