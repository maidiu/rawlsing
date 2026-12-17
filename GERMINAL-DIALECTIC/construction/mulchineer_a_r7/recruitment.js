"use strict";
const copy=x=>JSON.parse(JSON.stringify(x));
const need=(v,m)=>{if(!v)throw Error(m);};
const t=term=>({term}),op=(op,...args)=>({op,args});
function impression(world,sheets){
 if(!world.own||!world.state.actor.ownStripAvailable)return null;
 // The ongoing ordinary material operation makes an actual sheet. It is
 // not an activation flag or a proposed psychological action.
 const printed={id:"sheet-"+sheets.length,tick:world.state.tick,display:copy(world.render()),operand:copy(world.own.right)};
 sheets.push(printed);return printed;
}
function contact(world,printed){
 if(!printed)return {accessible:false,facts:[]};
 const facts=[];
 const x=printed.operand.id,s=t(printed.id);
 if(printed.operand.kind==="reference"){
  facts.push(op("live_mediation",s,t(x)));
  if(!world.allows(x,"reference"))facts.push(op("unavailable",t(x)));
 }
 if(!printed.display.complete)facts.push(op("incomplete",s));
 for(const id of Object.keys(world.surface().sources))if(world.allows(id,"send"))facts.push(op("reply_channel",t(id)));
 return {accessible:true,facts};
}
function run(runtime,sem,stock,occasion,spec,options={}){
 const input=copy(spec);
 if(options.withdraw)Object.assign(input.events[0].patch,{text:null,visible:false,join:false,copy:false});
 const world=new runtime.World(input),sheets=[],trace=[],inscriptions=[],forms=options.both?[stock.simple,stock.differentiated]:[stock.differentiated];
 const occasions=options.cutOccasion?[]:[occasion.form];
 // Ordinary pre-existing work is physically produced in both alternatives.
 // Only the actual mode of dependence differs. No archived form is invoked.
 const initial=world.read("radio"),left={kind:"made",text:input.ordinaryOwnText,input:initial,source:"radio"};
 const right=options.snapshot?{kind:"snapshot",id:"radio",text:initial}:{kind:"reference",id:"radio"};
 const initialAct=world.publish(left,right);need(initialAct.state==="settled","initial ordinary work");
 let pending=null;
 for(let step=0;step<2;step++){
  if(step===1&&options.cutBody)world.state.actor.ownStripAvailable=false;
  const printed=impression(world,sheets),present=contact(world,printed),made=[];
  for(const h of occasions){
   const mapping=present.accessible?sem.align(h,present):[];
   const full=present.accessible?sem.align({...h,contact:h.fullContact},present):[];
   trace.push({tick:world.state.tick,kind:"actual_contact",printed:printed?.id??null,present,mapping,fullHistoryMatch:full});
   for(const m of mapping){
    const target=m[h.targetTerm];
    // Only the matched actual independent contribution is consumed.
    if(input.projection.source!==target||world.read(target)!==input.projection.sourceText)continue;
    for(const f of forms){
     const q=sem.conjoin(f,input.projection);
     if(q.state==="made")made.push({h,f,q,target});
    }
   }
  }
  if(made.length>1){
   inscriptions.push({kind:"material_interference",tick:world.state.tick,texts:made.map(v=>v.q.text)});
  }else if(made.length===1){
   const {h,f,q,target}=made[0],session={};
   const proposal={bindings:{x:target},made:{"root.0.input":{input:world.read(target),text:q.text}}};
   const first=runtime.construct(world,h,proposal,session);
   inscriptions.push({kind:"actual_opening",tick:world.state.tick,occasion:h.id,semanticSource:f.id,target,production:q,first});
   pending={h,proposal,session};
  }
  world.advance();
 }
 let resumed=null;
 if(pending){resumed=runtime.construct(world,pending.h,pending.proposal,pending.session);}
 return {initialAct,sheets,trace,inscriptions,resumed,world:world.snapshot(),availableHistory:occasions.map(x=>x.id).concat(forms.map(x=>x.id))};
}
function exercise(runtime,sem,stock,occasion,spec){
 const a={live:run(runtime,sem,stock,occasion,spec),snapshot:run(runtime,sem,stock,occasion,spec,{snapshot:true}),withdrawn:run(runtime,sem,stock,occasion,spec,{withdraw:true}),bodyCut:run(runtime,sem,stock,occasion,spec,{cutBody:true}),occasionCut:run(runtime,sem,stock,occasion,spec,{cutOccasion:true}),coactive:run(runtime,sem,stock,occasion,spec,{both:true})};
 const sends=x=>x.world.acts.filter(v=>v.kind==="send");
 need(a.live.sheets.length===2&&a.live.sheets.every(s=>s.display.complete),"ordinary current proceeds without deficit");
 need(a.live.trace[0].mapping.length===0&&a.live.trace[1].mapping.length===1&&a.live.trace[1].fullHistoryMatch.length===0,"new relation emerges; not full recurrence of formative deprivation");
 need(sends(a.live).length===1&&sends(a.live)[0].tick===1&&sends(a.live)[0].request.target==="radio"&&a.live.resumed.result.state==="settled","actual historically recruited J2 operation");
 need(a.snapshot.sheets.length===2&&a.snapshot.sheets.every(s=>s.display.complete)&&sends(a.snapshot).length===0,"same world and historical stock, differently constituted ongoing work");
 need(!a.withdrawn.sheets[1].display.complete&&a.withdrawn.trace[1].fullHistoryMatch.length===1&&a.withdrawn.resumed.result.state==="settled","formative deprivation also works");
 need(a.bodyCut.sheets.length===1&&sends(a.bodyCut).length===0,"conserved history and offer not sufficient without own exertion");
 need(a.occasionCut.sheets.length===2&&sends(a.occasionCut).length===0,"ongoing work and offer not sufficient without historical organization");
 need(a.coactive.inscriptions[0].kind==="material_interference"&&sends(a.coactive).length===0,"no arbitrary choice among competing semantic constructions");
 need(JSON.stringify(a.live.availableHistory)===JSON.stringify(a.snapshot.availableHistory)&&JSON.stringify(a.live.world.surface.sources.radio)===JSON.stringify(a.snapshot.world.surface.sources.radio),"same historical availability and independent source");
 return a;
}
return {run,exercise,contact,impression};
