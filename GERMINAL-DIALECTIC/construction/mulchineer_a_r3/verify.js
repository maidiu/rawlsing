"use strict";
const fs=require("fs"),path=require("path");
const load=n=>JSON.parse(fs.readFileSync(path.join(__dirname,n),"utf8"));
const moduleBody=n=>new Function(fs.readFileSync(path.join(__dirname,n),"utf8"))();
const api=moduleBody("runtime.js"),cap=moduleBody("capture.js"),spec=load("world.json"),formation=load("formation.json");
const same=(a,b,m)=>api.requireThat(JSON.stringify(a)===JSON.stringify(b),m);
const first=api.firstStage(spec,formation,load("first_acts.json"));
same(first.out,load("first_result.json"),"first stage replay");
const rq=load("reprise_request.json"),rr=load("reprise_result.json"),recon=load("reconstituted.json");
const j=first.j;const sent=j.send(rq.act.source,{text:rq.act.text,input:rq.act.input});same(j.snapshot(),rq.before,"request replay");j.advance();same(j.snapshot(),rq.after,"reply replay");
const result=j.publish(rr.ownReprise,{kind:"reference",id:rr.replySource});same(result,rr.result,"reprise result replay");same(j.snapshot(),rr.world,"reprise world replay");
same(cap.capture({world:j.snapshot(),access:true},recon.meaning),recon.result,"reconstitution replay");
same(cap.capture({world:j.snapshot(),access:false},recon.meaning),recon.controls.masked,"masked formation");same(cap.capture({world:rq.after,access:true},recon.meaning),recon.controls.noOwnReprise,"no own reprise");
const J=formation.histories.joint.semantic_product,E=formation.histories.exemplar.semantic_product,J2=recon.result.product,acts=load("later_acts.json");
function branch(form,proposal){
 const w=new api.World(spec,"laterField"),session={};
 const first=api.construct(w,form,proposal,session),before=w.snapshot();
 w.advance();const second=api.construct(w,form,proposal,session),after=w.snapshot();
 return {first,before,second,after};
}
const out={gate:branch(J2,acts.gate),silent:branch(J2,acts.silent),oldJ:branch(J,acts.oldGate),oldE:branch(E,acts.oldGate),staticJ2:branch(J2,acts.static),unrelatedSemanticText:branch(J2,acts.wrong)};
same(out,load("later_result.json"),"later replay");
api.requireThat(out.gate.first.result.state==="waiting"&&out.gate.second.result.state==="settled"&&out.gate.after.acts.length===3,"actual temporal sequence");
api.requireThat(out.silent.second.result.state==="closed_without_reply"&&out.silent.after.display===null,"refusal");
api.requireThat(out.oldJ.before.acts.length===0&&out.oldE.before.acts.length===0&&out.staticJ2.before.acts.length===0,"material control");
api.requireThat(out.unrelatedSemanticText.after.display.complete,"semantic adverse conserved");
console.log("R3 replay verified; semantic adverse remains.");
