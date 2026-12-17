"use strict";
function seed(api,sem,input){
 const m=new api.Medium(sem),ids={},receipts={};
 for(const s of input.scenes){
  const w=new api.Encounter(s),a={target:s.person,current:w.current,object:s.object},acts=[];
  if(s.hand)acts.push(w.perform({op:"reach",...a}));
  if(s.voice)acts.push(w.perform({op:"voice_continue",...a,object:s.voice.motif}));
  if(s.music)acts.push(w.perform({op:"phrase_answer",...a,pulse:s.music.pulse,offsets:[0,-2,-4]}));
  const rec=w.receipt();receipts[s.id]=rec;
  const children=acts.map(a=>m.intern(rec,a,input.semanticConstruction[a.operation.op==="reach"?"hand":a.operation.op==="voice_continue"?"voice":"music"]));
  if(s.voice){
   const local=m.compose(rec,[children[0]],input.semanticConstruction.homeHand);
   ids[s.id]=m.compose(rec,[local,children[1]],input.semanticConstruction.homeWhole);
  }else ids[s.id]=m.compose(rec,children,s.music?input.semanticConstruction.songWhole:input.semanticConstruction.individual);
 }
 const state=m.snapshot(),hand=Object.values(state.nodes).find(n=>n.kind==="constituent"&&n.versions[0].branches[0].operation.op==="reach");
 const voice=Object.values(state.nodes).find(n=>n.kind==="constituent"&&n.versions[0].branches[0].operation.op==="voice_continue");
 const music=Object.values(state.nodes).find(n=>n.kind==="constituent"&&n.versions[0].branches[0].operation.op==="phrase_answer");
 api.need(hand.occurrences.length===3&&voice.occurrences.length===1&&music.occurrences.length===2,"sharing from actual material equivalence");
 api.need(m.leaves(ids["home-1"]).includes(hand.id)&&m.leaves(ids["play-1"]).includes(hand.id)&&m.leaves(ids["play-2"]).includes(hand.id),"same constituent identity in distinct whole formations");
 return {state,ids,shared:{hand:hand.id,voice:voice.id,music:music.id},receipts};
}
return {seed};
