// Actual storage conservation and adversarial court; no CIC semantic promotion.
import { ENTRY, PARTS, FORMAT, LOGICAL, serialize, gitBlob, snapshotId, allDescriptors, buildPartitionedCic, loadCic, planCicEdit } from "./cic_partitions.mjs";
async function runPartitionCourt({baselineText,entryText,readPartition,physicalPaths}){
  const assert=(v,s)=>{if(!v)throw new Error("COURT_ASSERT:"+s);};
  const copy=x=>JSON.parse(JSON.stringify(x));
  const eq=(a,b)=>serialize(a)===serialize(b);
  const m=JSON.parse(entryText), b=m.migration_baseline;
  const oldHash=gitBlob(baselineText);
  assert(oldHash.blob===b.blob&&oldHash.bytes===b.bytes,"BASELINE_GIT_ID");
  const plan=buildPartitionedCic(baselineText,b.commit);
  assert(plan.manifest.snapshot===b.partition_snapshot,"BASELINE_PARTITION_SNAPSHOT");
  const paths=Object.keys(plan.files).filter(p=>p.startsWith(PARTS+"/"));
  const get=p=>plan.files[p];
  const original=JSON.parse(baselineText);
  const recovered=await loadCic(plan.files[ENTRY],get,paths);
  assert(eq(recovered,original),"BASELINE_FULL_LOGICAL_EQUALITY");
  const legacy=await loadCic(baselineText,()=>{throw new Error("LEGACY_SHOULD_NOT_READ_PARTITIONS");},[]);
  assert(eq(legacy,original),"LEGACY_COMPATIBILITY");
  const cache=Object.create(null);
  const current=await loadCic(entryText,async p=>{const raw=await readPartition(p);cache[p]=raw;return raw;},physicalPaths);
  assert(Object.keys(cache).length===allDescriptors(m).length,"CURRENT_READBACK_ALL_PARTITIONS");
  const migrationCut=m.snapshot===b.partition_snapshot;
  if(migrationCut)assert(eq(current,original),"ACTUAL_MIGRATION_LOGICAL_EQUALITY");
  const refused=[];
  async function reject(name,fn,code){
    let error;try{await fn();}catch(e){error=String(e.message);}
    assert(typeof error==="string"&&error.startsWith(code),name+":"+(error??"ACCEPTED"));
    refused.push({name,reason:error.split(":")[0]});
  }
  const entry=plan.files[ENTRY], first=plan.manifest.obligations[0], second=plan.manifest.obligations[1];
  const newManifest=mut=>{const n=copy(plan.manifest);mut(n);n.snapshot=snapshotId(n);return serialize(n);};
  const rehash=(kind,mut)=>{
    const n=copy(plan.manifest),d=kind==="metadata"?n.metadata:n.obligations[0];
    const value=JSON.parse(plan.files[d.path]);mut(value);
    const replacement=serialize(value);Object.assign(d,gitBlob(replacement));n.snapshot=snapshotId(n);
    return [serialize(n),p=>p===d.path?replacement:get(p)];
  };
  await reject("missing physical partition",()=>loadCic(entry,get,paths.filter(p=>p!==first.path)),"CIC_MISSING_PARTITION");
  await reject("missing partition read",()=>loadCic(entry,p=>p===first.path?undefined:get(p)),"CIC_MISSING_PARTITION");
  await reject("duplicate manifest partition",()=>loadCic(newManifest(n=>n.obligations.push({...n.obligations[0],ordinal:n.obligations.length})),get),"CIC_DUPLICATE_PARTITION");
  await reject("duplicate physical path",()=>loadCic(entry,get,[...paths,first.path]),"CIC_DUPLICATE_PHYSICAL_PATH");
  await reject("reordered obligations with recomputed digest",()=>loadCic(newManifest(n=>[n.obligations[0],n.obligations[1]]=[n.obligations[1],n.obligations[0]]),get),"CIC_PARTITION_ORDER");
  await reject("reordered rounds with recomputed digest",()=>loadCic(newManifest(n=>[n.refinement_rounds[0],n.refinement_rounds[1]]=[n.refinement_rounds[1],n.refinement_rounds[0]]),get),"CIC_PARTITION_ORDER");
  await reject("corrupted partition bytes",()=>loadCic(entry,p=>p===first.path?get(p)+" ":get(p),paths),"CIC_PARTITION_INTEGRITY");
  const [badMetadata,readBadMetadata]=rehash("metadata",v=>v.schema="INCOMPATIBLE_LOGICAL_SCHEMA");
  await reject("incompatible metadata despite matching hash",()=>loadCic(badMetadata,readBadMetadata,paths),"CIC_METADATA_COMPATIBILITY");
  const [badIdentity,readBadIdentity]=rehash("obligations",v=>v.id=second.id);
  await reject("wrong partition identity despite matching hash",()=>loadCic(badIdentity,readBadIdentity,paths),"CIC_PARTITION_IDENTITY");
  await reject("incompatible physical format",()=>loadCic(newManifest(n=>n.schema="UNKNOWN_PHYSICAL_FORMAT"),get),"CIC_PHYSICAL_SCHEMA");
  await reject("unlisted physical partition",()=>loadCic(entry,get,[...paths,PARTS+"/orphan.json"]),"CIC_UNLISTED_PARTITION");
  await reject("manifest digest corruption",()=>{const n=copy(plan.manifest);n.snapshot="0".repeat(40);return loadCic(serialize(n),get);},"CIC_MANIFEST_INTEGRITY");
  await reject("path substitution",()=>loadCic(newManifest(n=>n.obligations[0].path="../other.json"),get),"CIC_PARTITION_PATH");
  await reject("monolith with partition copy",()=>loadCic(baselineText,get,paths),"CIC_MONOLITH_PARTITION_CONFLICT");
  await reject("noncanonical partition despite matching hash",()=>{const n=copy(plan.manifest),d=n.obligations[0],changed=get(d.path)+" ";Object.assign(d,gitBlob(changed));n.snapshot=snapshotId(n);return loadCic(serialize(n),p=>p===d.path?changed:get(p));},"CIC_NONCANONICAL_PARTITION");
  await reject("stale manifest edit",()=>planCicEdit(m,{expected_snapshot:"0".repeat(40)}),"CIC_STALE_MANIFEST");
  await reject("stale partition edit",()=>planCicEdit(m,{expected_snapshot:m.snapshot,replacements:[{kind:"obligations",id:m.obligations[0].id,expected_blob:"0".repeat(40),value:current.obligations[0]}]}),"CIC_STALE_PARTITION");
  await reject("duplicate round append",()=>planCicEdit(m,{expected_snapshot:m.snapshot,append_rounds:[current.refinement_rounds[0]]}),"CIC_DUPLICATE_PARTITION");
  // Deliberately synthetic and never published. Exercise a real existing criterion record.
  const selected=m.obligations[0], changed=copy(current.obligations[0]), target=changed.criteria[0];
  assert(typeof target.remaining_boundary==="string","REAL_CRITERION_EDIT_FIELD");
  target.remaining_boundary+=" [SYNTHETIC STORAGE COURT — NEVER PUBLISH]";
  const newRound={id:"CIC-STORAGE-COURT-NOT-PUBLISHED",prior_criterion_count:current.counts.criteria,added_criterion_ids:[],status:"SYNTHETIC_STORAGE_COURT_ONLY"};
  const edit=planCicEdit(m,{expected_snapshot:m.snapshot,replacements:[{kind:"obligations",id:selected.id,expected_blob:selected.blob,value:changed}],append_rounds:[newRound]});
  const newPath=edit.manifest.refinement_rounds.at(-1).path;
  const writes=[ENTRY,selected.path,newPath].sort();
  assert(eq(Object.keys(edit.files).sort(),writes),"BOUNDED_THREE_FILES_ONLY");
  for(const old of allDescriptors(m))if(old.path!==selected.path){
    assert(eq(allDescriptors(edit.manifest).find(d=>d.path===old.path),old),"UNCHANGED_DESCRIPTOR:"+old.path);
  }
  const after={...cache,...edit.files};delete after[ENTRY];
  const edited=await loadCic(edit.files[ENTRY],p=>after[p],Object.keys(after));
  const expected=copy(current);expected.obligations[0]=changed;expected.refinement_rounds.push(newRound);
  assert(eq(edited,expected),"EXACT_BOUNDED_LOGICAL_DELTA");
  const inverse={...after,[selected.path]:cache[selected.path]};delete inverse[newPath];
  const restored=await loadCic(entryText,p=>inverse[p],Object.keys(inverse));
  assert(eq(restored,current),"EXACT_BOUNDED_INVERSE");
  assert(serialize(restored)===serialize(current),"EXACT_MATERIALIZED_INVERSE");
  return {baseline:b,baseline_logical_equality:true,baseline_serialized_byte_equality:serialize(recovered)===baselineText,legacy_monolith_compatible:true,current_snapshot:m.snapshot,current_partitions:Object.keys(cache).length,current_is_migration_cut:migrationCut,actual_migration_logical_equality:migrationCut?true:null,actual_migration_byte_equality:migrationCut?serialize(current)===baselineText:null,counts:{obligations:current.obligations.length,criteria:current.obligations.reduce((n,o)=>n+o.criteria.length,0),rounds:current.refinement_rounds.length,paragraph_routes:Object.values(current.paragraph_routes).reduce((n,a)=>n+a.length,0)},adversaries_refused:refused.length,refusals:refused,bounded_edit:{criterion:target.id,written_paths:writes,unchanged_existing_partitions:allDescriptors(m).length-1,exact_logical_delta:true,exact_inverse:true,materialized_inverse:true,total_write_bytes:Object.values(edit.files).reduce((n,t)=>n+gitBlob(t).bytes,0)}};
}

export { runPartitionCourt };
