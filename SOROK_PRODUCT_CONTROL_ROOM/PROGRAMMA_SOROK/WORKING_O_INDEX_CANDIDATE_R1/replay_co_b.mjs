// SOROK G4 documentary helper: CO-B ordered parent and linked source-coverage replay.
// Use acquireCoB with exact GitHub fetch adapters, then projectCoB repeatedly in the same invocation.
// Not a runtime, scientific court, global corpus reconstruction or authority grant.
export async function acquireCoB({fetchFile,fetchBlob,ref,expectedPointer,partitionPaths,baseCorrection=null}) {
  const root="SOROK_PRODUCT_CONTROL_ROOM/SOROK-PM/CO-HQ/HOMESPEC/B/";
  const lock=await fetchFile(ref,root+"DUEL/LATEST.json");
  if(lock.sha!==expectedPointer)throw Error("POINTER_MOVED");
  const p=JSON.parse(lock.content),e=p.effective_B_candidate,prev=p.pre_duel_candidates.B;
  if(!e||!prev||e.base_commit!==prev.commit||e.base_revision!==prev.revision)throw Error("BASE_CONTRACT");
  const actual=await fetchFile(e.base_commit,root+"LATEST.json");
  if(actual.sha!==prev.pointer_blob)throw Error("BASE_PREDECESSOR_MISMATCH");
  if(e.base_pointer_blob!==actual.sha && !(baseCorrection&&baseCorrection.recorded===e.base_pointer_blob&&baseCorrection.verified===actual.sha))throw Error("BASE_LOCATOR_DISAGREEMENT");
  const b=JSON.parse(actual.content);
  if(b.revision!==e.base_revision)throw Error("BASE_REVISION");
  const partitions=[];
  for(const path of partitionPaths){
    const a=b.active_partitions.filter(x=>x.path===path),q=prev.active_partitions.filter(x=>x.path===path);
    if(a.length!==1||q.length!==1||a[0].blob!==q[0].blob||!path.endsWith(".json"))throw Error("PARTITION_LOCK:"+path);
    partitions.push({path,blob:a[0].blob,records:JSON.parse(await fetchBlob(a[0].blob)).records});
  }
  const overlays=[];
  for(const o of e.mandatory_ordered_overlays){
    const records=(await fetchBlob(o.blob)).trim().split("\n").map(JSON.parse);
    if(records[0].record_type!=="OVERLAY_MANIFEST"||records[0].revision!==o.revision)throw Error("OVERLAY_MANIFEST:"+o.revision);
    overlays.push({revision:o.revision,blob:o.blob,records});
  }
  return {pointer:lock.sha,base:actual.sha,baseCommit:e.base_commit,baseCorrection:e.base_pointer_blob===actual.sha?null:baseCorrection,order:e.mandatory_ordered_overlays.map(o=>[o.revision,o.blob]),partitions,overlays};
}
export function projectCoB(a,parentIds){
  const clone=x=>JSON.parse(JSON.stringify(x));
  const canon=x=>Array.isArray(x)?x.map(canon):x!==null&&typeof x==="object"?Object.fromEntries(Object.keys(x).sort().map(k=>[k,canon(x[k])])):x;
  const eq=(x,y)=>JSON.stringify(canon(x))===JSON.stringify(canon(y));
  if(!eq(a.order,a.overlays.map(o=>[o.revision,o.blob])))throw Error("OVERLAY_ORDER_OR_OMISSION");
  const raw=new Map(),where=new Map(),parents=new Set(parentIds);
  for(const p of a.partitions)for(const r of p.records)if(r.id){if(raw.has(r.id))throw Error("DUPLICATE_BASE_ID:"+r.id);raw.set(r.id,r);where.set(r.id,p.blob)}
  for(const id of parents)if(raw.get(id)?.record_type!=="REQUIREMENT")throw Error("MISSING_PARENT:"+id);
  const relevant=v=>{if(typeof v==="string")return parents.has(v);if(Array.isArray(v))return v.some(relevant);if(v&&typeof v==="object")return Object.values(v).some(relevant);return false};
  const coverage=new Set([...raw.values()].filter(r=>r.record_type==="SOURCE_COVERAGE"&&relevant([r.linked_requirement_ids,r.claim_dispositions])).map(r=>r.id));
  for(const o of a.overlays)for(const r of o.records)if(r.record_type==="FIELD_AMENDMENT"&&(r.target_record_type==="SOURCE_COVERAGE"||raw.get(r.target_id)?.record_type==="SOURCE_COVERAGE")&&relevant([r.expected_before,r.replacement])){
    if(!raw.has(r.target_id))throw Error("RELEVANT_COVERAGE_OUTSIDE_PARTITIONS:"+r.target_id);coverage.add(r.target_id);
  }
  const selected=new Set([...parents,...coverage]), effective=new Map([...selected].map(id=>[id,clone(raw.get(id))])), aux=new Map(),changes=[],correspondence=[];
  const allowed=new Set(["OVERLAY_MANIFEST","FIELD_AMENDMENT","OVERLAY_SOURCE_CORRESPONDENCE","COMPOSITION_ADJUDICATION_ROUTE","SCOPED_CONDITION_WITNESS","EFFECTIVE_REPLACEMENTS","COMPOSITION_ROUTE_AMENDMENT","SCOPED_WITNESS_AMENDMENT","REVIEW_FINDING_DISPOSITION","AUTHOR_RESPONSE","CHECKPOINT"]);
  for(const o of a.overlays){
    const stage=[];
    for(const r of o.records){
      if(!allowed.has(r.record_type))throw Error("UNKNOWN_OVERLAY_TYPE:"+r.record_type);
      if(r.record_type==="COMPOSITION_ADJUDICATION_ROUTE"||r.record_type==="SCOPED_CONDITION_WITNESS"){
        const k=r.id||r.condition_id;if(!k||aux.has(k))throw Error("AUX_ID:"+k);aux.set(k,clone(r));
      }
      if(r.record_type==="FIELD_AMENDMENT"&&selected.has(r.target_id)||["COMPOSITION_ROUTE_AMENDMENT","SCOPED_WITNESS_AMENDMENT"].includes(r.record_type)){
        const isField=r.record_type==="FIELD_AMENDMENT",t=(isField?effective:aux).get(r.target_id);
        if(!t||r.target_record_type&&t.record_type!==r.target_record_type||!Object.prototype.hasOwnProperty.call(t,r.field)||!eq(t[r.field],r.expected_before))throw Error("BEFORE_MISMATCH:"+o.revision+":"+r.target_id+":"+r.field);
        t[r.field]=clone(r.replacement);const c={blob:o.blob,id:r.id||null,operation:r.field,target:r.target_id,reason:r.reason||null};if(isField)changes.push(c);else stage.push(c);
      }
      if(r.record_type==="EFFECTIVE_REPLACEMENTS")for(const v of r.records||[])if(selected.has(v.id))for(const [k,val] of Object.entries(v.fields))if(!eq(effective.get(v.id)[k],val))throw Error("EFFECTIVE_PROJECTION_MISMATCH:"+v.id+":"+k);
    }
    const ids=new Set(changes.filter(c=>c.blob===o.blob).map(c=>c.id));
    for(const r of o.records)if(r.record_type==="OVERLAY_SOURCE_CORRESPONDENCE"&&(coverage.has(r.source_block_id)||r.amendment_ids?.some(id=>ids.has(id))))correspondence.push({blob:o.blob,record:clone(r)});
    for(const c of stage)if(relevant(aux.get(c.target)))changes.push(c);
  }
  const resultParents=[...parents].map(id=>({id,base_blob:where.get(id),effective_parent:effective.get(id),applied_amendments:changes.filter(c=>c.target===id)}));
  for(const p of resultParents){const ids=p.effective_parent.constituent_conditions.map(c=>c.id),full=p.effective_parent.full_realization_condition_ids;if(new Set(ids).size!==ids.length||!Array.isArray(full)||full.some(id=>!ids.includes(id)))throw Error("LEAF_IDENTITY:"+p.id)}
  return {parents:resultParents,source_coverage:[...coverage].map(id=>({id,base_blob:where.get(id),effective_record:effective.get(id),applied_amendments:changes.filter(c=>c.target===id)})),auxiliary:[...aux.values()].filter(r=>relevant(r)),overlay_source_correspondence:correspondence,changes,scope:"Selected CO-B parent and linked coverage within supplied locked base partitions; review findings and unselected partitions not adjudicated."};
}
