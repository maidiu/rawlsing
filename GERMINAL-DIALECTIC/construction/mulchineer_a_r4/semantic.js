"use strict";
const copy=x=>JSON.parse(JSON.stringify(x));
const need=(v,m)=>{if(!v)throw Error(m);};
// Semantic expressions are constructed from actually received material.
// This tiny algebra abstracts selected concrete identities, preserving the
// internal relation. It does NOT infer a person's ontology from all history.
function residualize(expr,variables){
 if(expr.term!==undefined){const v=variables[expr.term];return v?{var:v}:{term:expr.term};}
 if(expr.op&&Array.isArray(expr.args))return {op:expr.op,args:expr.args.map(x=>residualize(x,variables))};
 throw Error("unsupported expression");
}
function abstractProduct(src){
 need(src.qualifications?.actualOwnReprise&&src.qualifications?.accessibleReceipt,"unqualified source");
 const variables=src.abstracted;
 return {id:src.id,origin:src.origin,retainedSubstance:src.retainedSubstance,
  sourceTerms:copy(src.terms),
  pattern:src.context.map(x=>residualize(x,variables)),
  expression:{op:"question",args:[residualize(src.actualReceivedExpression,variables)]}};
}
function bind(pattern,facts){
 let rows=[{}];
 function unify(p,a,b){
  if(p.var!==undefined&&a.term!==undefined){
   if(b[p.var]!==undefined&&b[p.var]!==a.term)return null;
   return {...b,[p.var]:a.term};
  }
  if(p.term!==undefined)return p.term===a.term?b:null;
  if(p.op!==a.op||p.args?.length!==a.args?.length)return null;
  let out=b;for(let i=0;i<p.args.length;i++){out=unify(p.args[i],a.args[i],out);if(!out)return null;}return out;
 }
 for(const p of pattern){
  const next=[];for(const b of rows)for(const f of facts){const u=unify(p,f,b);if(u)next.push(u);}
  rows=[...new Map(next.map(x=>[JSON.stringify(Object.entries(x).sort()),x])).values()];
 }
 return rows;
}
function instantiate(expr,b){
 if(expr.var!==undefined){need(b[expr.var]!==undefined,"unbound meaning");return {term:b[expr.var]};}
 if(expr.term!==undefined)return copy(expr);
 return {op:expr.op,args:expr.args.map(x=>instantiate(x,b))};
}
function render(expr,terms){
 const label=e=>{need(e.term!==undefined&&terms[e.term],"not an accessible semantic constituent");return terms[e.term].label;};
 need(expr.op==="question"&&expr.args.length===1,"expected question");
 const q=expr.args[0];
 if(q.op==="without"&&q.args[0].op==="continue"){
  return "Can "+label(q.args[0].args[0])+" continue without "+label(q.args[1])+"?";
 }
 if(q.op==="mediated_by")return "How did "+label(q.args[1])+" make "+label(q.args[0])+" possible?";
 if(q.op==="differentiate_under_loss")return "Which parts of "+label(q.args[0])+" can continue without "+label(q.args[1])+", and which cannot?";
 throw Error("unrealized semantic expression "+q.op);
}
function produce(form,projection){
 if(!projection.accessible)return {state:"blocked",reason:"no actor-local access"};
 const matches=bind(form.pattern,projection.facts);
 if(matches.length!==1)return {state:matches.length?"underdetermined":"unbound",matches};
 const b=matches[0],expression=instantiate(form.expression,b);
 return {state:"made",form:form.id,binding:b,expression,text:render(expression,projection.terms)};
}
return {abstractProduct,produce,residualize,bind,instantiate,render,need};
