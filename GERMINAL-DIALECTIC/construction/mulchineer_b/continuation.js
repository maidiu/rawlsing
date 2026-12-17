function continuationCourt(seed){
 const key=o=>JSON.stringify(Object.entries(o).sort(([a],[b])=>a.localeCompare(b)));
 const subset=(a,b)=>Object.entries(a).every(([k,v])=>b[k]===v);
 const clone=x=>JSON.parse(JSON.stringify(x));
 class Joint{
 constructor(cells,enabled){this.cells=clone(cells);this.carry=[0,0];this.enabled=enabled}
 classify(c){if(c.n<2)return {ready:false};const i=c.count.findIndex(x=>x===c.n);return {ready:true,action:i===-1?"ambiguous":i===0?null:i-1}}
 combine(rows,mode){const acts=[...new Set(rows.map(r=>r.action))];return {mode:acts.length===1?mode:"conflict",action:acts.length===1&&acts[0]!=="ambiguous"?acts[0]:null,witnesses:rows.map(x=>x.id)}}
 recruit(obs){
 const rows=Object.entries(this.cells).map(([id,c])=>({id,...c,...this.classify(c)})).filter(x=>x.ready);
 const included=rows.filter(r=>subset(r.obs,obs));
 if(included.length){const max=Math.max(...included.map(r=>Object.keys(r.obs).length));return this.combine(included.filter(r=>Object.keys(r.obs).length===max),"witnessed")}
 const possible=[];
 for(let i=0;i<rows.length;i++)for(let j=i+1;j<rows.length;j++){
 const a=rows[i],b=rows[j],ks=Object.keys(a.obs);
 if(a.action==="ambiguous"||b.action==="ambiguous"||a.action===b.action||ks.length!==Object.keys(b.obs).length||ks.some(k=>!(k in b.obs)))continue;
 const different=ks.filter(k=>a.obs[k]!==b.obs[k]);if(different.length!==1)continue;
 const f=different[0];if(!(f in obs))continue;
 const r=obs[f]===a.obs[f]?a:obs[f]===b.obs[f]?b:null;if(!r)continue;
 const others=ks.filter(k=>k!==f&&k in obs),matches=others.filter(k=>obs[k]===r.obs[k]).length;
 possible.push({...r,matches,misses:others.length-matches});
 }
 if(possible.length){const min=Math.min(...possible.map(r=>r.misses)),best=possible.filter(r=>r.misses===min),max=Math.max(...best.map(r=>r.matches));return this.combine(best.filter(r=>r.matches===max),"contrast-crossing")}
 const partial=rows.filter(r=>Object.keys(obs).length>0&&subset(obs,r.obs));
 return partial.length?this.combine(partial,"partial-completion"):{mode:"unformed",action:null,witnesses:[]}
 }
 receive(obs,{dt=10,motor=true,learn=true,cut=[]}={}){
 this.carry=this.carry.map(x=>this.enabled?x*.8**dt:0);
 const r=this.recruit(Object.fromEntries(Object.entries(obs).filter(([f])=>!cut.includes(f))));
 const fresh=[0,0];if(r.action!==null)fresh[r.action]=1;
 const before=this.carry.slice(),current=fresh.map((x,i)=>x+before[i]);
 const a=!motor||Math.max(...current)<.5||Math.abs(current[0]-current[1])<1e-9?null:current[0]>current[1]?0:1;
 if(this.enabled&&a!==null&&fresh[a]>=.5)this.carry[a]=Math.max(this.carry[a],1);
 if(learn){const k=key(obs),c=this.cells[k]??={obs:{...obs},n:0,count:[0,0,0]};c.n++;c.count[a===null?0:a+1]++}
 return {action:a,recruit:r,before,current,carry:this.carry.slice(),dt,motor}
 }}
 function run({enabled=true,delay=1,policy="accept",mapping=["grain","glass"],motor=true,external=false,cut=[]}={}){
 const a=new Joint(seed,enabled),ledger=[],trace=[];
 for(let i=0;i<16;i++){
 const obs={tone:i%2?"reed":"rune"},first=a.receive(obs,{dt:20,cut});
 const artifact=first.action===null?null:{id:i,act:first.action,settled:policy!=="refuse"};
 if(artifact)ledger.push(artifact);
 const value=external?mapping[i%2]:!artifact?.settled||policy==="withhold"?"quiet":mapping[artifact.act];
 const resumed=a.receive({...obs,surface:value},{dt:delay,motor,cut});
 trace.push({obs,first,artifact,value,resumed});
 }
 const cold=a.carry.slice();const probes=["grain","glass","quiet"].map(surface=>{const q=new Joint(a.cells,enabled);return q.receive({surface},{dt:20,learn:false})});
 return {first:trace.map(x=>x.first.action),continued:trace.map(x=>x.resumed.action),settled:ledger.filter(x=>x.settled).length,probes:probes.map(x=>x.action),probeDetails:probes,cold,trace,cells:a.cells}
 }
 const cases={punctate:{enabled:false},continuing:{},long_gap:{delay:10},motor_block:{motor:false},refusal:{policy:"refuse"},withheld:{policy:"withhold"},aliased:{mapping:["grain","grain"]},external_same:{external:true},cut_tone:{cut:["tone"]}};
 const arms=Object.fromEntries(Object.entries(cases).map(([k,v])=>[k,run(v)]));
 const fade=new Joint(seed,true);const start=fade.receive({tone:"rune"},{learn:false});const empty=Array.from({length:8},()=>fade.receive({novel:"none"},{dt:1,learn:false}));
 const equal=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
 const checks=[["punctate failed reproduction",arms.punctate.probes.slice(0,2),[null,null]],["continuity second generation",arms.continuing.probes.slice(0,2),[0,1]],["long gap blocks acquisition",arms.long_gap.probes.slice(0,2),[null,null]],["blocked exercise",arms.motor_block.probes.slice(0,2),[null,null]],["withheld",arms.withheld.probes.slice(0,2),[null,null]],["refused",arms.refusal.probes.slice(0,2),[null,null]],["alias",arms.aliased.probes.slice(0,2),[null,null]],["same actor-visible cue from external source",arms.external_same.probes,arms.continuing.probes],["cut entrance",arms.cut_tone.settled,0],["finite local carry fades",empty.at(-1).action,null]].map(([name,actual,expected])=>({name,actual,expected,match:equal(actual,expected)}));
 return {grade:"SYNTHETIC_TIMED_CONTINUATION_COURT",checks,arms,fade:{start,empty},limits:["Carry dynamics are granted, not acquired; local excitation is not desire.","Frozen seed is the original Joint live first-generation snapshot; no re-training.","Independent world's rule is authored; actor sees no ownership or causal tags.","Exact actor-visible replay and incidental conjunction cannot be distinguished by this learner.","No semantic inference, biological calibration, or independent review."]}
}
const fs=require("node:fs");
const seed=JSON.parse(fs.readFileSync(require("node:path").join(__dirname,"result.json"),"utf8")).byKernel.Joint.arms.live.snapshot;
console.log(JSON.stringify(continuationCourt(seed),null,2));
