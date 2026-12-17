"use strict";
function algebra(){
 const term=(n,v=1)=>new Map([[n,v]]);
 const add=(...ps)=>{const out=new Map();for(const p of ps)for(const [n,v] of p)out.set(n,(out.get(n)||0)+v);for(const [n,v] of out)if(v===0)out.delete(n);return out;};
 const scale=(p,s)=>new Map([...p].map(([n,v])=>[n,v*s]).filter(([,v])=>v!==0));
 const mul=(...ps)=>ps.reduce((a,b)=>{const out=new Map();for(const [i,v] of a)for(const [j,w] of b)out.set(i+j,(out.get(i+j)||0)+v*w);for(const [n,v] of out)if(v===0)out.delete(n);return out;},term(0));
 const adj=p=>new Map([...p].map(([n,v])=>[-n,v]));
 const norm=p=>[...p.values()].reduce((s,x)=>s+Math.abs(x),0);
 const cap=p=>norm(p)>1?scale(p,1/norm(p)):p;
 const dump=p=>[...p].sort((a,b)=>a[0]-b[0]).map(([n,v])=>[n,Number(v.toPrecision(12))]);
 const keys=p=>[...p.keys()].sort((a,b)=>a-b);
 const val=p=>[...p].reduce((s,[n,v])=>s+(Math.abs(n)%2?-v:v),0);
 const form=(k,p,r,a)=>cap(add(scale(k,.5),scale(mul(a,adj(p),adj(r)),.5)));
 return {term,add,scale,mul,adj,norm,cap,dump,keys,val,form};
}

function openAlgebra(){
 const {term,add,scale,mul,adj,norm,cap,dump,keys,form}=algebra();
 class Body{
  constructor(k=new Map()){this.k=new Map(k);}
  act(p,r,basal=new Map()){return cap(add(basal,mul(this.k,p,r)));}
  form(p,r,a){this.k=form(this.k,p,r,a);}
 }
 class Else{
  constructor(seed=term(4)){this.seed=seed;this.last=new Map();this.product=new Map();this.clock=0;this.work=0;}
  offer(exposeProduct=true){
   const p=cap(add(term(2),exposeProduct?this.product:new Map()));
   const r=this.clock===0?this.seed:cap(mul(term(3),this.last));
   return {p,r,u:term(this.clock%2===0?5:6)};
  }
  settle(a,u){
   this.last=new Map(a);this.product=cap(mul(a,u));this.work+=norm(a);this.clock++;
  }
  clone(){
   const w=new Else(this.seed);w.last=new Map(this.last);w.product=new Map(this.product);w.clock=this.clock;w.work=this.work;return w;
  }
 }
 const b=new Body(),w=new Else(term(3));
 const o=w.offer(),a=b.act(o.p,o.r,term(1));w.settle(a,o.u);b.form(o.p,o.r,a);
 const original=new Map(b.k);
 const training={p:dump(o.p),r:dump(o.r),a:dump(a),worldProduct:dump(w.product),k:dump(b.k)};
 function life(k,{masked=false,exposeProduct=true,plastic=true}={}){
  const body=new Body(k),world=new Else(),rows=[];
  for(let t=0;t<4;t++){
   const {p,r,u}=world.offer(exposeProduct),seen=masked?new Map():r;
   const before=new Map(body.k),act=body.act(p,seen);
   let counter=null;
   if(t===2){
    const retained=new Map([...before].filter(([n])=>original.has(n)));
    const cut=new Body(retained).act(p,seen);
    const cutWorld=world.clone();cutWorld.settle(cut,u);
    counter={cut:dump(cut),worldProduct:dump(cutWorld.product),newOutputModes:keys(act).filter(n=>!cut.has(n)),newWorldModes:keys(cap(mul(act,u))).filter(n=>!cutWorld.product.has(n)),cutNorm:norm(cut),actualNorm:norm(act)};
   }
   world.settle(act,u);if(plastic)body.form(p,seen,act);
   rows.push({t,p:dump(p),r:dump(r),u:dump(u),a:dump(act),worldProduct:dump(world.product),before:dump(before),after:dump(body.k),newConstraintModes:keys(body.k).filter(n=>!before.has(n)),activityMagnitude:norm(act),counter});
  }
  return {rows,work:world.work};
 }
 return {training,formed:life(original),unformed:life(new Map()),masked:life(original,{masked:true}),productUnavailable:life(original,{exposeProduct:false}),frozen:life(original,{plastic:false})};
}

function interruption(){
 const {term,add,scale,mul,norm,cap,val,dump,form}=algebra();
 const p=term(2),r=term(3),trainingAct=cap(add(term(0),term(1)));
 const k=form(new Map(),p,r,trainingAct);
 function arm({independent=true,uptake=true,access=true,exert=true}={}){
  const current=cap(mul(k,p,term(4)));
  const worldReturn=cap(add(mul(term(3),current),independent?term(8,.25):new Map()));
  const seen=access?worldReturn:new Map();
  const actual=exert?cap(add(current,uptake?scale(seen,.5):new Map())):new Map();
  const settledProduct=mul(actual,term(5));
  const formed=form(k,p,seen,actual);
  const later=cap(mul(formed,term(0),term(0)));
  return {initial:dump(current),worldReturn:dump(worldReturn),received:dump(seen),reexerted:dump(actual),settledProduct:dump(settledProduct),formed:dump(formed),atMinusOne:{initial:val(current),worldReturn:val(worldReturn),received:val(seen),reexerted:val(actual),formed:val(formed),later:val(later)},later:dump(later)};
 }
 return{initialK:dump(k),initialRoot:val(k),actual:arm(),ownOnly:arm({independent:false}),noUptake:arm({uptake:false}),masked:arm({access:false}),noExertion:arm({exert:false})};
}

function run(){return {open:openAlgebra(),interruption:interruption()};}

function verify(z){
 const ok=(x,m)=>{if(!x)throw Error(m);};
 const o=z.open,f=o.formed.rows,i=z.interruption;
 ok(JSON.stringify(o.training.k)==="[[-4,0.5]]","initial concrete relation");
 ok(JSON.stringify(f[1].newConstraintModes)==="[-9,1]","new constraint modes");
 ok(JSON.stringify(f[2].counter.newOutputModes)==="[-1,6,14,26]","new operative modes");
 ok(JSON.stringify(f[2].counter.newWorldModes)==="[4,11,19,31]","new settled world modes");
 ok(o.unformed.work===0&&o.masked.work===0,"no activity without formation/access");
 ok(o.productUnavailable.rows.every(x=>x.newConstraintModes.length===0),"new world product is formative material");
 ok(o.frozen.rows[1].a.length===2&&o.frozen.rows.every(x=>x.newConstraintModes.length===0),"novel output without novel constraint");
 ok(f[3].after.length===141&&f[3].activityMagnitude<f[0].activityMagnitude,"proliferation is not vitality");
 ok(i.initialRoot===0&&i.actual.atMinusOne.formed===.015625&&i.actual.atMinusOne.later===.015625,"prior invariant broken and subsequently consumed");
 for(const k of ["ownOnly","noUptake","masked","noExertion"])ok(i[k].atMinusOne.formed===0&&i[k].atMinusOne.later===0,"invariant retained "+k);
 return true;
}

const result=run();
verify(result);
const replay=run();
verify(replay);
if(JSON.stringify(result)!==JSON.stringify(replay))throw Error("replay diverged");
console.log(JSON.stringify(result,null,2));
