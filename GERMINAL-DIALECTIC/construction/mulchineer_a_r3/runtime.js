"use strict";
const copy=x=>JSON.parse(JSON.stringify(x));
const requireThat=(v,m)=>{if(!v)throw Error(m);};
class World {
 constructor(spec, field="initial"){
  this.spec=copy(spec);this.field=field;this.state=copy(spec[field]);
  this.pending=[];this.own=null;this.acts=[];this.next=1;
 }
 surface(){
  return {tick:this.state.tick,actor:copy(this.state.actor),sources:Object.fromEntries(Object.entries(this.state.sources).map(([id,s])=>[id,{owner:s.owner,text:s.visible?s.text:null,visible:s.visible,variable:s.variable,join:s.join,copy:s.copy,invite:s.invite,...(s.invite?{offer:s.offer}: {})}]))};
 }
 get(id){return this.state.sources[id];}
 read(id){const s=this.get(id);return s?.visible?s.text:s?.invite?s.offer:null;}
 allows(id,mode){const s=this.get(id);return !!s&&(mode==="reference"?s.visible&&s.variable&&s.join:mode==="snapshot"?s.visible&&s.copy:mode==="send"?s.invite&&this.state.actor.invitationChannelAvailable:false);}
 publish(left,right){
  if(!this.state.actor.ownStripAvailable)return {state:"blocked",reason:"no own material"};
  if(right.kind==="reference"&&!this.allows(right.id,"reference"))return {state:"blocked",reason:"reference refused"};
  if(right.kind==="snapshot"&&(!this.allows(right.id,"snapshot")||this.read(right.id)!==right.text))return {state:"blocked",reason:"snapshot refused"};
  this.own=copy({left,right});this.acts.push({tick:this.state.tick,kind:"publish",product:copy(this.own)});
  return {state:"settled",visible:this.render()};
 }
 render(){
  if(!this.own)return null;
  const {left,right}=this.own;
  const rightText=right.kind==="snapshot"?right.text:this.allows(right.id,"reference")?this.get(right.id).text:null;
  return {left:left.text,right:rightText,complete:rightText!==null,kind:right.kind,source:right.id};
 }
 send(id,made){
  if(!this.allows(id,"send"))return {state:"blocked",reason:"invitation refused"};
  const q={id:"q"+this.next++,target:id,text:made.text,tick:this.state.tick};
  const p=this.spec.invitationPolicy[id];
  // Policy is world-owned; the actor's material cannot set accept/reply.
  this.pending.push({q,due:this.state.tick+(p?.delay??1),state:"pending"});
  this.acts.push({tick:this.state.tick,kind:"send",request:copy(q)});
  return {state:"sent",request:copy(q)};
 }
 advance(){
  this.state.tick++;
  if(this.field==="initial")for(const e of this.spec.events)if(e.tick===this.state.tick)Object.assign(this.state.sources[e.source],copy(e.patch));
  for(const p of this.pending)if(p.state==="pending"&&p.due<=this.state.tick){
   const rule=this.spec.invitationPolicy[p.q.target];
   if(rule?.accept){
    p.state="answered";p.replyId="reply-"+p.q.id;
    this.state.sources[p.replyId]={owner:rule.owner,text:rule.reply,visible:true,variable:true,join:true,copy:false,invite:false};
    this.acts.push({tick:this.state.tick,kind:"independent_reply",request:p.q.id,source:p.replyId});
   } else {p.state="closed_without_reply";this.acts.push({tick:this.state.tick,kind:"independent_close",request:p.q.id});}
  }
 }
 received(id){const p=this.pending.find(x=>x.q.id===id);return p?{state:p.state,replyId:p.replyId??null}:null;}
 snapshot(){return copy({surface:this.surface(),display:this.render(),acts:this.acts,pending:this.pending.map(p=>({id:p.q.id,state:p.state,replyId:p.replyId??null}))});}
}
const blocked=reason=>({state:"blocked",reason});
function construct(world,form,proposal,session={}){
 // An expression is a material constructor. Not a ranking of action names.
 // A 'make' leaf is the actual semantic constructor return, constrained to an
 // accessible read. The engine does not assess whether the prose is insightful.
 const bindings=copy(proposal.bindings??{});
 const expr=form.generative_expression;
 const made=proposal.made??{};
 const trace=[];
 const fail=x=>x?.state==="blocked"||x?.state==="waiting"||x?.state==="closed_without_reply";
 function readExpr(e){
  const id=bindings[e.bind],v=world.read(id);
  return v===null||v===undefined?blocked("no accessible material: "+e.bind):{kind:"read",id,text:v};
 }
 function ev(e,path){
  if(e.op==="read")return readExpr(e);
  if(e.op==="make"){
   const input=ev(e.input,path+".input");if(fail(input))return input;
   const p=made[path];if(!p||p.input!==input.text||typeof p.text!=="string"||!p.text.trim())return blocked("no grounded semantic making at "+path);
   const out={kind:"made",text:p.text,input:input.text,source:input.id};trace.push({op:"make",path,...out});return out;
  }
  if(e.op==="reference"||e.op==="snapshot"){
   const id=bindings[e.bind];if(!world.allows(id,e.op))return blocked(e.op+" unavailable: "+e.bind);
   return e.op==="reference"?{kind:"reference",id}:{kind:"snapshot",id,text:world.read(id)};
  }
  if(e.op==="compose"){
   // For simple expressions, reject an unavailable right operand before making.
   const right=ev(e.right,path+".right");if(fail(right))return right;
   const left=ev(e.left,path+".left");if(fail(left))return left;
   const settled=world.publish(left,right);trace.push({op:"compose",settled});return settled;
  }
  if(e.op==="ownRequest"){
   const q=session.requests?.[e.name];return q?{kind:"made",text:q.text,input:q.input??null,source:q.target}:blocked("no actual own request");
  }
  if(e.op==="request"){
   session.requests??={};
   if(session.requests[e.name])return {state:"sent",request:session.requests[e.name]};
   const id=bindings[e.target];if(!world.allows(id,"send"))return blocked("no invitation channel");
   const m=ev(e.input,path+".input");if(fail(m))return m;
   const sent=world.send(id,m);if(sent.state==="sent")session.requests[e.name]=copy({...sent.request,input:m.input});
   trace.push({op:"request",sent});return sent;
  }
  if(e.op==="receive"){
   const q=session.requests?.[e.request];if(!q)return blocked("no request made");
   const actual=world.received(q.id);
   if(!actual||actual.state==="pending")return {state:"waiting",request:q.id};
   if(actual.state!=="answered")return {state:"closed_without_reply",request:q.id};
   if(!world.allows(actual.replyId,"reference"))return blocked("reply unavailable");
   bindings[e.bind]=actual.replyId;trace.push({op:"receive",request:q.id,source:actual.replyId});return {state:"received",source:actual.replyId};
  }
  if(e.op==="sequence"){
   let out;for(let i=0;i<e.steps.length;i++){out=ev(e.steps[i],path+"."+i);if(fail(out))return out;}return out;
  }
  return blocked("unknown material operation");
 }
 const result=ev(expr,"root");return {form:form.id,result,trace,session:copy(session)};
}
function firstStage(spec,formation,acts){
 const J=formation.histories.joint.semantic_product,E=formation.histories.exemplar.semantic_product;
 const j=new World(spec),e=new World(spec),out={};
 const perform=(w,f,p)=>({construction:construct(w,f,p),world:w.snapshot()});
 out.initialSurface=j.surface();
 out.j0=perform(j,J,acts.j0);out.e0=perform(e,E,acts.e0);
 const jStatic=new World(spec),eStatic=new World(spec);
 out.staticJ=perform(jStatic,J,acts.staticJ);out.staticE=perform(eStatic,E,acts.staticE);
 j.advance();e.advance();out.changedBeforeOwnReprise={j:j.snapshot(),e:e.snapshot()};
 out.j1=perform(j,J,acts.j1);
 j.advance();e.advance();out.withdrawn={j:j.snapshot(),e:e.snapshot()};
 out.oldJOnWithdrawal=perform(j,J,acts.afterWithdrawal);
 out.oldEOnWithdrawal=perform(e,E,acts.afterWithdrawal);
 return {out,j,e};
}
return {World,construct,firstStage,requireThat,copy};
