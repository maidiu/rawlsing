function experiment() {
 // Local research only. No LLM or biological claim. All fixtures are synthetic.
 class Additive {
  constructor(){this.stats={}}
  gain(f,v){const cells=this.stats[f],yes=cells?.[v];if(!yes||yes.n<2)return [0,0];const other=Object.entries(cells).filter(([k])=>k!==v).map(([,x])=>x),n=other.reduce((s,x)=>s+x.n,0);return n<2?[0,0]:yes.a.map((x,i)=>x/yes.n-other.reduce((s,o)=>s+o.a[i],0)/n)}
  receive(obs,basal=[0,0],{learn=true,motor=true,cut=[],freeze=[]}={}){const current=basal.slice(),gains={};for(const [f,v] of Object.entries(obs)){if(cut.includes(f))continue;const g=this.gain(f,v);gains[f]=g;for(let i=0;i<2;i++)current[i]+=g[i]}const action=select(current,motor);if(learn)for(const [f,v]of Object.entries(obs)){if(freeze.includes(f))continue;const cell=(this.stats[f]??={})[v]??={n:0,a:[0,0]};cell.n++;if(action!==null)cell.a[action]++}return {action,current:current.map(x=>+x.toFixed(6)),gains}}
  fork(){const a=new Additive();a.stats=JSON.parse(JSON.stringify(this.stats));return a}
  snapshot(){return this.stats}
 }
 function select(current,motor){return !motor||Math.max(...current)<.5||Math.abs(current[0]-current[1])<1e-9?null:current[0]>current[1]?0:1}
 const eq=(x,y)=>JSON.stringify(x)===JSON.stringify(y);
 const key=o=>JSON.stringify(Object.entries(o).sort(([a],[b])=>a.localeCompare(b)));
 const subset=(a,b)=>Object.entries(a).every(([k,v])=>b[k]===v);
 class Joint {
  // Cells are jointly acquired constraints, not a transcript or list of future functions.
  // A partial completion may solicit activity BEFORE independent causal differentiation.
  constructor(){this.cells={}}
  classified(c){if(c.n<2)return {ready:false};const i=c.count.findIndex(x=>x===c.n);return {ready:true,action:i===-1?"ambiguous":i===0?null:i-1}}
  combine(rows,mode){const acts=[...new Set(rows.map(x=>x.action))];return {mode:acts.length===1?mode:"conflict",action:acts.length===1&&acts[0]!=="ambiguous"?acts[0]:null,witnesses:rows.map(x=>x.id)}}
  recruit(obs) {
   const rows=Object.entries(this.cells).map(([id,c])=>({id,...c,...this.classified(c)})).filter(x=>x.ready);
   // Exact or wholly witnessed subset; most specific active conjunction takes precedence.
   const included=rows.filter(r=>subset(r.obs,obs));
   if(included.length){const max=Math.max(...included.map(r=>Object.keys(r.obs).length));return this.combine(included.filter(r=>Object.keys(r.obs).length===max),"witnessed")}
   // One-coordinate differentiations under an otherwise fixed witnessed conjunction.
   // These are empirical contrasts, not objective causal identification.
   const possible=[];
   for(let i=0;i<rows.length;i++)for(let j=i+1;j<rows.length;j++){
    const a=rows[i],b=rows[j],ks=Object.keys(a.obs);
    if(a.action==="ambiguous"||b.action==="ambiguous"||a.action===b.action||ks.length!==Object.keys(b.obs).length||ks.some(k=>!(k in b.obs)))continue;
    const different=ks.filter(k=>a.obs[k]!==b.obs[k]);if(different.length!==1)continue;
    const f=different[0];if(!(f in obs))continue;
    const r=obs[f]===a.obs[f]?a:obs[f]===b.obs[f]?b:null;if(!r)continue;
    const others=ks.filter(k=>k!==f&&k in obs);
    const matches=others.filter(k=>obs[k]===r.obs[k]).length;
    const misses=others.length-matches;
    possible.push({...r,matches,misses});
   }
   if(possible.length){
    const min=Math.min(...possible.map(r=>r.misses)),best=possible.filter(r=>r.misses===min);
    const max=Math.max(...best.map(r=>r.matches));
    return this.combine(best.filter(r=>r.matches===max),"contrast-crossing");
   }
   // Preserve unresolved whole; partial matching is NOT a claim of independent function.
   const partial=rows.filter(r=>Object.keys(obs).length>0&&subset(obs,r.obs));
   if(partial.length)return this.combine(partial,"partial-completion");
   return {mode:"unformed",action:null,witnesses:[]};
  }
  receive(obs,basal=[0,0],{learn=true,motor=true,cut=[]}={}){
   const visible=Object.fromEntries(Object.entries(obs).filter(([f])=>!cut.includes(f)));
   const r=this.recruit(visible),current=basal.slice();
   if(r.action!==null)current[r.action]++;
   const action=select(current,motor);
   if(learn){const k=key(obs);const c=this.cells[k]??={obs:{...obs},n:0,count:[0,0,0]};c.n++;c.count[action===null?0:action+1]++}
   return {action,current,recruit:r};
  }
  fork(){const a=new Joint();a.cells=JSON.parse(JSON.stringify(this.cells));return a}
  snapshot(){return this.cells}
 }
 const patterns=[[-1,-1],[-1,1],[1,-1],[1,1]],byAction=[[patterns[0],patterns[3]],[patterns[1],patterns[2]]];
 function frame(p,medium="old",origin=10,spacing=2){return [{name:medium+"0",t:origin},{name:medium+"1",t:origin+spacing*p[0]},{name:medium+"2",t:origin+spacing*p[1]}]}
 function sense(tracks,mode="joint",extras={}){const o={...extras};if(!tracks)return o;o.material=tracks.map(t=>t.name).join("/");if(mode==="joint"){let signs=[];for(let i=0;i<tracks.length;i++)for(let j=i+1;j<tracks.length;j++)signs.push(Math.sign(tracks[j].t-tracks[i].t));o.shape=signs.join(",")}else for(let j=1;j<tracks.length;j++)o["slot"+j]=String(Math.sign(tracks[j].t-tracks[0].t));return o}
 class World {
  constructor({rule="contingent",replay=[],policy="accept",owner="peer",mapping=["rune","reed"],medium="old"}={}){Object.assign(this,{rule,replay,policy,owner,mapping,medium,n:[0,0],ledger:[],offers:[]})}
  respond(a,t){let p;if(this.rule==="contingent"||this.rule==="reverse"){if(a===null)return null;p=byAction[this.rule==="reverse"?1-a:a][this.n[a]++%2]}else if(this.rule==="balanced")p=patterns[Math.floor(t/2)%4];else p=this.replay[t];this.offers.push({t,action:a,p:p.slice()});return frame(p,this.medium)}
  commit(a){if(a===null)return null;const r={id:this.ledger.length+1,action:a,settled:this.policy!=="refuse",owner:this.policy==="refuse"?null:this.owner};this.ledger.push(r);return r}
  use(r){return !r?.settled||this.policy==="withhold"?"quiet":this.mapping[r.action]}
 }
 function train(Type,{rule="contingent",mode="joint",replay=[],passive=false,medium="old",actor=null}={}){const a=actor??new Type(),w=new World({rule,replay,medium}),seen=[];for(let t=0;t<32;t++){const b=t%2===0?[3,0]:[0,3];const initial=a.receive({},b,{learn:false,motor:!passive}).action;w.commit(initial);const obs=sense(w.respond(initial,t),mode);const r=a.receive(obs,b,{motor:!passive});w.commit(r.action);seen.push({obs,initial,continued:r.action})}return {a,w,seen}}
 function held(a,mode="joint",cut=[],medium="unseen"){return patterns.map(p=>a.receive(sense(frame(p,medium,81,7),mode),[0,0],{learn:false,cut}).action)}
 function grow(a,w,inputs,newFamily,opts={}){return inputs.map(obs=>{const first=a.receive(obs,[0,0],opts),artifact=w.commit(first.action),value=w.use(artifact),resumed=a.receive({...obs,[newFamily]:value},[0,0],opts),after=w.commit(resumed.action);return {obs,first,artifact,value,resumed,after}})}
 const probe=(a,f,values)=>values.map(v=>a.receive({[f]:v},[0,0],{learn:false}));
 const acts=(a,f,v)=>probe(a,f,v).map(x=>x.action);
 const counts=w=>patterns.map(p=>w.offers.filter(o=>eq(o.p,p)).length);
 const inputs=(order=[0,1,2,3])=>Array.from({length:4},()=>order.map(i=>sense(frame(patterns[i],"new",81,7)))).flat();
 const toneInputs=Array.from({length:8},()=>[{tone:"rune"},{tone:"reed"}]).flat();
 const checks=[];const check=(name,actual,expected)=>checks.push({name,actual,expected,match:eq(actual,expected)});
 const byKernel={};
 for(const Type of [Additive,Joint]){
  const c=train(Type),y=train(Type,{rule:"balanced"}),m=train(Type,{mode:"marginal"}),replay=c.w.offers.map(o=>o.p),same=train(Type,{rule:"replay",replay}),passive=train(Type,{rule:"replay",replay,passive:true});
  const label=Type.name;
  check(label+" matched exposure counts",counts(c.w),counts(y.w));
  check(label+" same overt acts",c.seen.map(x=>x.continued),y.seen.map(x=>x.continued));
  check(label+" held-out cross-medium recruitment",held(c.a),[0,1,1,0]);
  check(label+" balanced noncontingent",held(y.a),[null,null,null,null]);
  if(Type===Additive)check(label+" marginal decomposition",held(m.a,"marginal"),[null,null,null,null]);
  check(label+" exact replay alias",same.a.snapshot(),c.a.snapshot());
  check(label+" passive exposure",held(passive.a),[null,null,null,null]);
  check(label+" operative cut",held(c.a,"joint",["shape"]),[null,null,null,null]);
  check(label+" unformed shape",c.a.receive(sense(frame([0,1],"unseen")),[0,0],{learn:false}).action,null);
  const variants=[["live",{},{}],["reverse_order",{},{},[1,0,3,2]],["cut_shape",{},{cut:["shape"]}],["refuse",{policy:"refuse"},{}],["withhold",{policy:"withhold"},{}],["aliased_product",{mapping:["rune","rune"]},{}]];
  if(Type===Additive)variants.push(["cut_material",{},{cut:["material"]}],["freeze_old",{},{freeze:["shape","material"]}]);
  const arms={};
  for(const [id,policy,opts,order]of variants){
   const a=c.a.fork(),w=new World(policy),tr=grow(a,w,inputs(order),"tone",opts);
   const out={attempts:tr.filter(t=>t.first.action!==null).length,settled:tr.filter(t=>t.artifact?.settled).length,first:tr.map(t=>t.first.action),tone:acts(a,"tone",["rune","reed"]),toneProbe:probe(a,"tone",["rune","reed"]),trace:tr,snapshot:JSON.parse(JSON.stringify(a.snapshot()))};
   const w2=new World({mapping:["grain","glass"]}),tr2=grow(a,w2,toneInputs,"surface");
   out.second={settled:tr2.filter(t=>t.artifact?.settled).length,surface:acts(a,"surface",["grain","glass"]),trace:tr2,snapshot:a.snapshot()};arms[id]=out;
  }
  check(label+" live all sixteen",arms.live.settled,16);
  check(label+" live both new entrances",arms.live.tone,[0,1]);
  check(label+" live second generation both entrances",arms.live.second.surface,[0,1]);
  check(label+" cut shape prevents settlement",arms.cut_shape.settled,0);
  check(label+" cut shape prevents tone",arms.cut_shape.tone,[null,null]);
  check(label+" refusal prevents settlement",arms.refuse.settled,0);
  check(label+" refusal prevents tone",arms.refuse.tone,[null,null]);
  check(label+" withholding prevents tone",arms.withhold.tone,[null,null]);
  check(label+" aliased product remains ambiguous",arms.aliased_product.tone,[null,null]);
  const free=new World(),capture=new World({owner:"gate"}),a=c.a.receive(sense(frame([-1,-1],"unseen")),[0,0],{learn:false}).action;
  check(label+" same act independently appropriated",[free.commit(a).owner,capture.commit(a).owner],["peer","gate"]);
  check(label+" bodily obstruction not erasure",[c.a.receive(sense(frame([-1,-1],"unseen")),[0,0],{learn:false,motor:false}).action,a],[null,0]);
  const reversal=train(Type,{rule:"reverse",medium:"new",actor:c.a.fork()});
  const reversalProbe={old:held(reversal.a,"joint",[],"old"),new:held(reversal.a,"joint",[],"new"),unseen:held(reversal.a)};
  check(label+" contrary acquired context retains old route",reversalProbe.old,[0,1,1,0]);
  check(label+" contrary context can produce different route",reversalProbe.new,[1,0,0,1]);
  check(label+" conflict beyond both contexts remains open",reversalProbe.unseen,[null,null,null,null]);
  byKernel[label]={arms,reversalProbe,training:{contingent:c.seen,balanced:y.seen,snapshot:c.a.snapshot()},marginal:held(m.a,"marginal")};
 }
 return {grade:"SYNTHETIC_BOUNDED_CONSTRUCTIVE_COURT",checks,byKernel,adverse:["Exact actor-visible replay indistinguishable from contingent origin.","Joint signature is granted sensory abstraction and aliases unrelated contexts.","Own exercise is used as formation evidence; compulsive or coerced exercise can form the same route.","Finite actuators, physical sensor slots, basal training pulses, and independently authored world physics are granted.","Joint cell interpolation is bounded, heuristic and potentially combinatorial; partial completion is not causal discovery.","No actual semantic LLM, new motor operation, phenomenological desire, scientific calibration or native adoption."]};
}
console.log(JSON.stringify(experiment(),null,2));
