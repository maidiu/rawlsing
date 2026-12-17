"use strict";
const copy=x=>JSON.parse(JSON.stringify(x));
const need=(v,m)=>{if(!v)throw Error(m);};
function align(closed,present){
 // No future variables stored in closed. At encounter, unify relation
 // structure and create an injective, internally consistent correspondence
 // between concrete identities. All contact facts must be witnessed.
 let rows=[{}];
 function pair(h,c,m){
  if(h.term!==undefined){
   if(c.term===undefined)return null;
   if(m[h.term]!==undefined)return m[h.term]===c.term?m:null;
   if(Object.values(m).includes(c.term))return null;
   return {...m,[h.term]:c.term};
  }
  if(h.op!==c.op||h.args?.length!==c.args?.length)return null;
  let out=m;for(let i=0;i<h.args.length;i++){out=pair(h.args[i],c.args[i],out);if(!out)return null;}return out;
 }
 for(const h of closed.contact){
  const next=[];for(const m of rows)for(const c of present.facts){const n=pair(h,c,m);if(n)next.push(n);}
  rows=[...new Map(next.map(v=>[JSON.stringify(Object.entries(v).sort()),v])).values()];
 }
 return rows;
}
function transport(e,m,open){
 if(e.term!==undefined){
  if(m[e.term]!==undefined)return {term:m[e.term]};
  if(open[e.term]===undefined)open[e.term]="new"+(Object.keys(open).length+1);
  return {open:open[e.term],from:e.term};
 }
 return {op:e.op,args:e.args.map(a=>transport(a,m,open))};
}
function render(x,terms){
 const label=e=>{need(e.term!==undefined&&terms[e.term],"unbound current term");return terms[e.term].label;};
 if(x.op==="without"&&x.args[0].op==="continue")return "Can "+label(x.args[0].args[0])+" continue without "+label(x.args[1])+"?";
 if(x.op==="differentiated_under_loss"){
  need(x.args[2].op==="continues_through"&&x.args[3].op==="blocked","unsupported differentiation");
  need(x.args[2].args.every(e=>e.open)&&x.args[3].args[0].open,"unexpected supplied differentiation");
  return "While "+label(x.args[1])+" is unavailable, what of "+label(x.args[0])+" could continue through a different means, and what part cannot presently continue?";
 }
 throw Error("unrealized meaning construction");
}
function conjoin(closed,present){
 if(!present.accessible)return {state:"blocked"};
 const mappings=align(closed,present);
 if(mappings.length!==1)return {state:mappings.length?"underdetermined":"unbound",mappings};
 const mapping=mappings[0],open={},product=transport(closed.product,mapping,open);
 // The old proposition is not asserted of the new situation. Its actual
 // organization becomes an open semantic construction with unanswered roles.
 return {state:"made",source:closed.id,mapping,openOrigins:Object.fromEntries(Object.entries(open).map(([id,v])=>[v,{sourceTerm:id,label:closed.terms[id]?.label??null}])),expression:{op:"question",args:[product]},text:render(product,present.terms)};
}
return {align,transport,render,conjoin,need};
