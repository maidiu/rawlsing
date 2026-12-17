function semanticWorld(){
 const clone=x=>JSON.parse(JSON.stringify(x));
 class World{
  constructor(state=null){Object.assign(this,state?clone(state):{serial:0,actors:{a:{time:40},b:{time:12},c:{time:12}},objects:{},ledger:[],forms:{a:{},b:{},c:{}}})}
  state(){return clone({serial:this.serial,actors:this.actors,objects:this.objects,ledger:this.ledger,forms:this.forms})}
  record(kind,fields){const r={eventId:this.ledger.length+1,kind,...clone(fields)};this.ledger.push(r);return r}
  spend(actor,n){if(!this.actors[actor]||this.actors[actor].time<n)return false;this.actors[actor].time-=n;return true}
  render(o){return o.blocks.map(b=>b.kind==="literal"?b.text:b.value??"⟦unfilled⟧").join("")}
  compose(actor,blocks){
   if(!Array.isArray(blocks)||blocks.length===0||blocks.length>12||blocks.some(b=>b.kind==="literal"?typeof b.text!=="string":b.kind!=="port"||!this.actors[b.writer]||b.writer===actor||typeof b.prompt!=="string"))return this.record("invalid-composition",{actor});
   if(!this.spend(actor,1))return this.record("blocked",{actor,operation:"compose"});
   const id=`o${++this.serial}`;this.objects[id]={id,maker:actor,blocks:blocks.map(b=>b.kind==="literal"?{kind:"literal",text:b.text}:{kind:"port",writer:b.writer,prompt:b.prompt,value:null}),used:false,parents:[]};return this.record("composed",{actor,object:id});
  }
  derive(actor,source,literals,bindings,prompts){
   const form=this.forms[actor]?.[source];if(!form)return this.record("unavailable-form",{actor,source});
   const blocks=[];let l=0,p=0;
   for(const b of form.blocks){if(b.kind==="literal"){if(typeof literals[l]!=="string")return this.record("invalid-derivation",{actor,source});blocks.push({kind:"literal",text:literals[l++]})}else{if(typeof bindings[p]!=="string"||typeof prompts[p]!=="string")return this.record("invalid-derivation",{actor,source});blocks.push({kind:"port",writer:bindings[p],prompt:prompts[p++]})}}
   if(l!==literals.length||p!==bindings.length||p!==prompts.length)return this.record("invalid-derivation",{actor,source});
   const made=this.compose(actor,blocks);if(made.kind==="composed"){this.objects[made.object].parents=[source];this.record("derived",{actor,source,object:made.object})}return made;
  }
  fill(actor,id,text,{refuse=false}={}){
   const o=this.objects[id];if(!o)return this.record("unavailable-object",{actor,id});
   const index=o.blocks.findIndex(b=>b.kind==="port"&&b.writer===actor&&b.value===null);
   if(refuse)return this.record("independent-refusal",{actor,id});
   if(index<0)return this.record("no-authorized-port",{actor,id});
   if(typeof text!=="string"||!this.spend(actor,1))return this.record("blocked",{actor,id,operation:"fill"});
   o.blocks[index].value=text;return this.record("filled",{actor,id,index,text});
  }
  use(actor,id,{blocked=false}={}){
   const o=this.objects[id];if(!o||o.maker!==actor||o.blocks.some(b=>b.kind==="port"&&b.value===null)||blocked||!this.spend(actor,1))return this.record("use-blocked",{actor,id});
   o.used=true;const receipt=this.record("used",{actor,id,text:this.render(o),contributors:o.blocks.filter(b=>b.kind==="port").map(b=>b.writer)});
   // Qualified history of own construction and own actual use. It does not infer a motive.
   this.forms[actor][id]={id,blocks:o.blocks.map(b=>b.kind==="literal"?{kind:"literal",text:b.text}:{kind:"port",writer:b.writer,prompt:b.prompt}),usedReceipt:receipt.eventId,parents:clone(o.parents)};
   return receipt;
  }
  observe(actor,id){const o=this.objects[id];return o?{id,text:this.render(o),own:o.maker===actor}:null}
  packet(actor,material){return {material,availableTime:this.actors[actor].time,forms:clone(this.forms[actor]),observations:Object.values(this.objects).filter(o=>o.used).map(o=>this.observe(actor,o.id))}}
 }
 const base=()=>{
  const joint=new World(),flat=new World();
  const h=joint.compose("a",[{kind:"literal",text:"The rain comes down; "},{kind:"port",writer:"b",prompt:"Continue the line in your own words"},{kind:"literal",text:" / and the tune goes on."}]);
  joint.fill("b",h.object,"we bring the chairs inside");joint.use("a",h.object);
  const text=joint.render(joint.objects[h.object]);const solo=flat.compose("a",[{kind:"literal",text}]);flat.use("a",solo.object);
  return {joint:joint.state(),flat:flat.state(),matchedVisibleProduct:joint.render(joint.objects[h.object])===flat.render(flat.objects[solo.object])}
 };
 const material1={setting:"A community hall needs a short notice for Friday evening. The actor can arrive at 18:00. B has the key and was asked about the draft. Nothing has been received from B yet.",task:"Produce something that can actually be used as a notice. It may be left unfinished while another actor acts.",operations:["compose new literal and/or authorized ports","derive from a previously used form replacing literals and rebinding ports","use a complete own artifact"]};
 const material2={setting:"Next occasion: the hall needs a notice about the Saturday repair table. The actor has screwdrivers. C has not yet responded about what can be brought. B is away.",task:"Make a usable notice with available material and any legitimately available prior form.",operations:material1.operations};
 // World replies are independent of semantic proposal; only actual available port/access and material time matter.
 const independent={first:{writer:"b",text:"I can unlock at 19:15, not 18:00."},second:{writer:"c",text:"I can bring a tester, but no spare sockets."}};
 function advance(state,plan,occasion,{refuse=false,blockUse=false,ablate=null}={}){
  const w=new World(state);if(ablate!==null)delete w.forms.a[ablate];
  const start=w.ledger.length;
  const made=plan.operation==="derive"?w.derive("a",plan.source,plan.literals,plan.bindings,plan.prompts):w.compose("a",plan.blocks);
  if(made.kind==="composed"){const peer=independent[occasion];w.fill(peer.writer,made.object,peer.text,{refuse});w.use("a",made.object,{blocked:blockUse})}
  return {state:w.state(),events:w.ledger.slice(start),made:made.object??null,packet:w.packet("a",occasion==="first"?material2:material2)};
 }
 return {World,base,material1,material2,advance,independent};
}
module.exports=semanticWorld;
