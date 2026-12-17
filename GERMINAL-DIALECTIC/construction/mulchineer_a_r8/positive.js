"use strict";
function recover(api,sem,prior,scene){
 const m=new api.Medium(sem,prior.state),w=new api.Encounter(scene.scene),first=m.realize(w);
 const before=w.acts.find(a=>a.operation.op==="draw_back");
 api.need(before?.state==="settled","actual existing constitution not exercised");
 const exploration=w.perform({op:"reach_waiting",target:w.person,current:w.current,object:w.object});
 api.need(exploration.state==="settled"&&exploration.effect.independent==="object passed back","no independently settled positive exploration");
 return {first,receipt:w.receipt(),scope:"The second own act is supplied exploratory exertion, not a consequence deduced from the stored constituent. The subsequent formative transaction has not yet been proposed."};
}
return {recover};
