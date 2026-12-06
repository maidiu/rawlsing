#!/usr/bin/env python3
"""Private host staging for the incumbent GOLDDUST retained-input contract.
No grant, scientific receipt, provider selection or native execution is issued.
Use exact independently selected input pins, never hashes inferred as authority.
"""
import argparse, hashlib, json, os, subprocess, sys
from pathlib import Path

RUNTIME_HEAD='f12c84d3ecff502a35aeb8dcba1692527fef9b8b'
COMPILER='41de859f223a33561d0968ec54f473cba6f942220f42344975123f0298e6fa4a'
CLI='5f134aafd6a83127293076ce5137736b19781dabe3e3b957c8068411f3e632bd'

def sha(p):
    with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def need(ok,msg):
    if not ok:raise RuntimeError(msg)
def load(p,pin):
    p=Path(p);need(p.is_absolute() and p.is_file() and not p.is_symlink(),'EXACT_INPUT_PATH_REQUIRED');raw=p.read_bytes();need(hashlib.sha256(raw).hexdigest()==pin,'INDEPENDENT_INPUT_PIN_MISMATCH: '+p.name);return json.loads(raw)
def dump(p,d):
    with p.open('x',encoding='utf-8') as f:json.dump(d,f,sort_keys=True,indent=2,allow_nan=False);f.write('\n')
def disjoint(a,b):return not a.is_relative_to(b) and not b.is_relative_to(a)

def stage(runtime,old_profile,profile_pin,old_plan,plan_pin,root,*,receipt_inputs=None,receipt_pin=None,expected_unchanged=False,ab1_provider=None,ab1_provider_pin=None):
    """Metadata only, all paths private. Existing loader validates before launch."""
    runtime=runtime.resolve();root=root.absolute();need(root==root.resolve() and not root.exists(),'NEW_PRIVATE_ROOT_REQUIRED')
    need(sha(runtime/'rawlsing_next/pre553_source_mapping_metadata.py')==COMPILER and sha(runtime/'tools/compile_source_mapping_successor.py')==CLI,'EXACT_CORRECTED_R10_COMPILER_REQUIRED')
    sys.path.insert(0,str(runtime));from tools import pyat_src04_original_preparation as g
    from rawlsing_next.pre553_r157_projection_adapter import canonical_config_hash,SourceConfig
    p,cfg,pairs=g.load_bound_profile(old_profile,profile_pin);g.inspect_bound_inputs(old_profile,profile_pin,old_plan,plan_pin)
    plan=load(old_plan,plan_pin);need(plan['phase']=='prepare','REQUIRE_ORIGINAL_PREPARE_PLAN')
    protected=[runtime,old_profile.resolve(),old_plan.resolve()]+[Path(p[k]).resolve() for k in ('qualified_config_path','receipt_index_path','carrier_directory')]+[Path(p[k]).resolve() for k in ('effective_od_path','effective_od_parent_path') if k in p]
    protected += [Path(e[k]).resolve() for e in plan['partitions'] for k in ('private_output','pin_file')]
    need(all(disjoint(root,q) for q in protected),'ACTIVATION_ROOT_ALIASES_EXISTING_ESTATE')
    root.mkdir(mode=0o700);need(root.stat().st_mode&0o077==0,'PRIVATE_ROOT_REQUIRED')
    p=dict(p);old_config_hash=p['qualified_config_file_sha256'];old_canonical=p['qualified_config_canonical_sha256'];scope='HISTORICAL_CONFIG_CONSERVATION_ONLY'
    if receipt_inputs is not None:
        r=load(receipt_inputs,receipt_pin);need(set(r)=={'compiler_parent_path','compiler_parent_file_sha256','compiler_parent_canonical_sha256','incidence_parent_path','incidence_parent_file_sha256','effective_od_path','effective_od_file_sha256','receipt_id','receipt_artifact_sha256','codebook_sha256'},'EXACT_RECEIVED_INPUTS_REQUIRED')
        for name in ('compiler_parent','incidence_parent','effective_od'):load(r[name+'_path'],r[name+'_file_sha256'])
        out=root/'config.json';argv={'config':r['compiler_parent_path'],'received-od':r['effective_od_path'],'received-od-incidence-parent':r['incidence_parent_path'],'expected-incidence-parent-file-sha256':r['incidence_parent_file_sha256'],'out':out,'expected-config-file-sha256':r['compiler_parent_file_sha256'],'expected-config-canonical-sha256':r['compiler_parent_canonical_sha256'],'expected-source-id':cfg.source_id,'expected-source-sha256':cfg.active_source_sha256,'expected-inheritance-sha256':r['effective_od_file_sha256'],'expected-receipt-id':r['receipt_id'],'expected-receipt-artifact-sha256':r['receipt_artifact_sha256'],'expected-codebook-sha256':r['codebook_sha256']}
        with (root/'compiler.log').open('x') as log:subprocess.run([sys.executable,str(runtime/'tools/compile_source_mapping_successor.py')]+[x for k,v in argv.items() for x in ('--'+k,str(v))],cwd=runtime,env={**os.environ,"PYTHONPATH":str(runtime)},stdout=log,stderr=subprocess.STDOUT,check=True)
        compiled=SourceConfig(json.loads(out.read_bytes()),path=out);canonical=canonical_config_hash(compiled)
        if expected_unchanged:need(sha(out)==old_config_hash and canonical==old_canonical,'HISTORICAL_CONFIG_PARITY_FAILURE')
        p.update(qualified_config_path=str(out),qualified_config_file_sha256=sha(out),qualified_config_canonical_sha256=canonical,effective_od_path=r['effective_od_path'],effective_od_file_sha256=r['effective_od_file_sha256'],effective_od_parent_path=r['incidence_parent_path'],effective_od_parent_file_sha256=r['incidence_parent_file_sha256'])
        scope='RECEIVED_OD_COMPILED__NATIVE_SELECTION_NOT_ISSUED'
    else:need(not expected_unchanged,'RECOMPILE_INPUT_REQUIRED_FOR_PARITY_CHECK')
    prof=root/'profile.json';dump(prof,p);ph=sha(prof);entries=[]
    for e in plan['partitions']:
        k=e['partition_key'];token=hashlib.sha256(k.encode()).hexdigest();entries.append({'partition_key':k,'private_output':str(root/'prepared'/token),'pin_file':str(root/'independent-custody'/(token+'.json')),'pin_sha256':None,'save_receipt_sha256':None})
    outplan=root/'prepare-plan.json';dump(outplan,{'schema':'GOLDDUST_BOUND_PARTITION_PLAN@1','phase':'prepare','profile_sha256':ph,'partitions':entries});pp=sha(outplan)
    result=g.inspect_bound_inputs(prof,ph,outplan,pp)
    summary={'scope':scope,'source_id':cfg.source_id,'old_config_sha256':old_config_hash,'config_sha256':p['qualified_config_file_sha256'],'config_canonical_sha256':p['qualified_config_canonical_sha256'],'profile_sha256':ph,'plan_sha256':pp,'partitions':len(entries),'metadata_preflight':result,'native_authority':'NOT_ISSUED','native_executed':False}
    if ab1_provider is not None:
        need(receipt_inputs is None and cfg.source_id=='SRC04','AB1_OG_PROVIDER_ONLY_FOR_IDENTICAL_CONFIG')
        provider=g.load_provider(ab1_provider.resolve(),ab1_provider_pin,entrypoint='bind_construction');s=provider.settings();oldp,oldcfg,source_current,_,owner_current=provider.authority_context(s)
        need(oldp==load(old_profile,profile_pin) and s['prepare_plan_sha256']==plan_pin and source_current() is True and owner_current() is True,'EXACT_CURRENT_AB1_OWNER_SCOPE_REQUIRED')
        request,decision,current=provider.source_gate(s);receipts={r.country_key:r for _,r in pairs};requests=[]
        for e in entries:
            k=e['partition_key'];hdr=Path(e['private_output'])/('SRC04-country-'+hashlib.sha256(k.encode()).hexdigest()+'.headers.gz');requests.append({'status':'UNISSUED_EXPECTED_BINDING','expected_binding':g.retention_binding(request,decision,receipts[k],s['projection_requests'][k],hdr,Path(e['pin_file']))})
        need(current() is True,'SOURCE_DECISION_DRIFT');dump(root/'retention-requests.UNISSUED.json',{'requests':requests});s=dict(s);s.update(profile_file=str(prof),profile_sha256=ph,prepare_plan_file=str(outplan),prepare_plan_sha256=pp,owner_gate_ref=None,owner_digest_root=str(root/'owner-held-digests'),owner_plan_root=str(root/'owner-derived-plans'),retention_decisions={k:{'path':None,'sha256':None} for k in receipts});dump(root/'owner-inputs.UNISSUED.json',s)
    dump(root/'staging-result.json',summary);return summary

def main():
    os.umask(0o077);a=argparse.ArgumentParser(description=__doc__);a.add_argument('--runtime',type=Path,required=True);a.add_argument('--profile',type=Path,required=True);a.add_argument('--profile-sha256',required=True);a.add_argument('--plan',type=Path,required=True);a.add_argument('--plan-sha256',required=True);a.add_argument('--root',type=Path,required=True);a.add_argument('--received-inputs',type=Path);a.add_argument('--received-inputs-sha256');a.add_argument('--expect-unchanged',action='store_true');a.add_argument('--ab1-provider',type=Path);a.add_argument('--ab1-provider-sha256');x=a.parse_args();need(bool(x.received_inputs)==bool(x.received_inputs_sha256) and bool(x.ab1_provider)==bool(x.ab1_provider_sha256),'MISSING_PAIRED_PIN');need(not subprocess.check_output(['git','-C',str(x.runtime),'status','--porcelain','--untracked-files=all']).strip(),'CLEAN_RUNTIME_REQUIRED');head=subprocess.check_output(['git','-C',str(x.runtime),'rev-parse','HEAD'],text=True).strip();need(head==RUNTIME_HEAD,'EXACT_ISOLATED_ACTIVATION_RUNTIME_REQUIRED');sys.dont_write_bytecode=True;print(json.dumps(stage(x.runtime,x.profile,x.profile_sha256,x.plan,x.plan_sha256,x.root,receipt_inputs=x.received_inputs,receipt_pin=x.received_inputs_sha256,expected_unchanged=x.expect_unchanged,ab1_provider=x.ab1_provider,ab1_provider_pin=x.ab1_provider_sha256),indent=2))
if __name__=='__main__':main()
