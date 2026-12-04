#!/usr/bin/env python3
"""Bind the actual #1002 owner decision to MainMac's observed inputs.
No new decoder, scientific receipt, or G4 selection. No native data in Git.
"""
import argparse, hashlib, json, os, platform, socket, subprocess, sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
REF='https://github.com/maidiu/rawlsing/issues/1002#issuecomment-7423649084'
SCOPE_SHA='7b604da83bc7209604381867d961968dbdffc1bac3e6d8ec56f36f96df1a8c4e'
DECISION_SHA='889a96edea6c0d34cbb8f2d062bbf30f9c7802fade49fc99e1c85044a0daaba4'
SCHEMA='PYAT_SRC07_LOCAL_I02_PREPARATION_RETENTION@1'
def need(x,msg):
    if not x: raise RuntimeError(msg)
def sha(p):
    with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(p):return json.loads(Path(p).read_text())
def save(p,x):
    with Path(p).open('x') as f:json.dump(x,f,sort_keys=True,indent=2,allow_nan=False);f.write('\n')
def pin(p):return {'path':str(Path(p).resolve()),'sha256':sha(p)}
def verify_scope():
    need(sha(HERE/'OWNER_SCOPE.json')==SCOPE_SHA and sha(HERE/'SOURCE_DECISION.json')==DECISION_SHA,'OWNER_DECISION_BYTES_DRIFT')
    s=read(HERE/'OWNER_SCOPE.json')
    need(s['authority_reference']==REF and s['currentness']=='CURRENT_GRANTED' and s['revocation'] is None,'OWNER_SCOPE_NOT_CURRENT')
    return s
def materialize(expected):
    return expected|{'issuer':'HUMAN_USER_VIA_EXISTING_PYAT_HQ','user_decision_ref':REF}
def main():
    os.umask(0o077);sys.dont_write_bytecode=True
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--kit',type=Path,required=True);p.add_argument('--runtime',type=Path,required=True)
    p.add_argument('--staged-physical',type=Path,required=True);p.add_argument('--out',type=Path,required=True)
    sub=p.add_subparsers(dest='mode',required=True)
    ph=sub.add_parser('physical');ph.add_argument('--preflight-only',action='store_true')
    lo=sub.add_parser('logical');lo.add_argument('--db',type=Path,required=True);lo.add_argument('--receipt-id',required=True);lo.add_argument('--review-archive',type=Path,required=True);lo.add_argument('--review-sha',required=True);lo.add_argument('--physical-provider',type=Path,required=True);lo.add_argument('--physical-provider-sha',required=True);lo.add_argument('--index-sha',required=True)
    a=p.parse_args();s=verify_scope();kit=a.kit.resolve();runtime=a.runtime.resolve();staged=a.staged_physical.resolve();out=a.out.resolve()
    need(platform.system()=='Darwin','USER_LOCAL_MAC_REQUIRED')
    sys.path.insert(0,str(kit));import mainmac as mm
    from host_prepare import setup,cfg_for,roots_disjoint,PURPOSE,CONSUMER,SCOPE
    mm.verify_kit();setup(runtime,s['runtime_head'])
    from tools import pyat_src04_original_preparation as g
    from tools.pyat_country_campaign_court import supervise_native_phase
    from rawlsing_next.pre553_r157_projection_adapter import IssuedSourceReadDecision,source_read_request_from_config,_assert_current
    planfile=staged/'physical-plan.json';ph=read(planfile)
    roots_disjoint([out],[kit,runtime,staged,ph['source_path']])
    need(set(ph)=={'schema','source_id','source_path','qualified_config_path','qualified_config_file_sha256','qualified_config_canonical_sha256','partition_variable','carrier_directory','receipt_directory','retained_index_path','retained_index_sha256'} and ph['schema']=='GOLDDUST_BOUND_PHYSICAL_INPUTS@1','EXACT_RAW_PHYSICAL_PLAN_REQUIRED')
    need(ph['source_id']=='SRC07' and ph['partition_variable']=='COUNTRY' and ph['retained_index_path'] is None and ph['retained_index_sha256'] is None,'RAW_PLAN_SCOPE')
    need(ph['qualified_config_file_sha256']==s['physical_parent_sha256']==sha(ph['qualified_config_path']),'PHYSICAL_PARENT_DRIFT')
    need(Path(ph['source_path']).is_file() and not Path(ph['source_path']).is_symlink() and sha(ph['source_path'])==s['source_sha256'],'SOURCE_BYTES_DRIFT')
    c,ch=cfg_for(Path(ph['qualified_config_path']));need(ch==ph['qualified_config_canonical_sha256'],'PARENT_CANONICAL_DRIFT')
    req=source_read_request_from_config(c,host=s['host'],purpose=PURPOSE,consumer_use=CONSUMER,semantic_use_scope=SCOPE)
    dec=IssuedSourceReadDecision(**read(HERE/'SOURCE_DECISION.json'));_assert_current(dec,req)
    need(dict(dec.retention_export_limits)==g.RUNTIME_LIMITS,'SOURCE_LIMITS_DRIFT')
    need(not out.exists(),'NEW_OWNER_OUTPUT_REQUIRED');g.private_dir(out)
    mm.runtime=runtime;mm.work=out
    env=os.environ|{'PYTHONDONTWRITEBYTECODE':'1','PYTHONPATH':str(kit/'harmonizer')+os.pathsep+str(runtime)}
    def run(*args):subprocess.run([sys.executable,*map(str,args)],cwd=runtime,env=env,check=True)
    def continuation(mode,provider,psha,dest,*extra):
        run(kit/'host_continue.py',runtime,provider,psha,dest,'--mode',mode,'--received-head',s['runtime_head'],*extra)
    if a.mode=='physical':
        settings=read(staged/'SRC07.owner-inputs.TEMPLATE.json');need(settings['physical_plan']==pin(planfile) and settings['logical_mode'] is False,'PHYSICAL_TEMPLATE_DRIFT')
        settings.update(verified_host_name=socket.gethostname(),owner_gate_ref=REF,source_decision=pin(HERE/'SOURCE_DECISION.json'),retention_schema=SCHEMA)
        p0,h0=mm.make_provider(settings,out/'source-provider')
        expected=out/'physical-expected.json';continuation('physical-retention-request',p0,h0,expected)
        v=read(expected);need(v['status']=='UNISSUED_EXPECTED_BINDING' and v['expected_binding']['physical_plan_sha256']==sha(planfile),'RETENTION_REQUEST_SCOPE')
        r=out/'PHYSICAL_RETENTION_DECISION.json';save(r,materialize(v['expected_binding']));g.check_retention(r,sha(r),v['expected_binding'])
        settings['physical_retention_decision']=pin(r);provider,psha=mm.make_provider(settings,out/'physical-provider')
        continuation('preflight',provider,psha,out/'unused')
        if a.preflight_only:return
        argv=[sys.executable,'-m','tools.pyat_src04_original_preparation','build-physical','--expected-head',s['runtime_head'],'--physical-plan',str(planfile),'--physical-plan-sha256',sha(planfile),'--construction-provider',str(provider),'--construction-provider-sha256',psha]
        report=supervise_native_phase(argv,cwd=runtime,write_roots=[ph['carrier_directory'],ph['receipt_directory']]);save(out/'physical-economy.json',report);need(report['worker_exit']==0 and report['stop_reason'] is None,'PHYSICAL_PHASE_HELD')
        index=Path(ph['receipt_directory'])/'country_receipts.json';need(index.is_file(),'PHYSICAL_INDEX_MISSING')
        print(json.dumps({'status':'NATIVE_PHYSICAL_BUILD_RETURNED','provider':pin(provider),'index_observed':pin(index),'owner_receiving':'Authenticate actual index and independently hold its digest before logical stage.'},indent=2));return
    provider=a.physical_provider.resolve();need(sha(provider)==a.physical_provider_sha,'PROVIDER_PIN_DRIFT')
    index=Path(ph['receipt_directory'])/'country_receipts.json';need(sha(index)==a.index_sha,'INDEPENDENT_INDEX_DRIFT')
    effective=out/'received-effective-od.json';config=out/'qualified-config.json';parent=kit/'R7_TYPED_RESTRICTED_PARENT_REVIEW_CANDIDATE.json'
    run(kit/'extract_received.py',a.db,a.receipt_id,a.review_archive,a.review_sha,effective)
    run(kit/'compile_received_r7.py',runtime,parent,effective,config,'--received-head',s['runtime_head'],'--parent-sha256',s['physical_parent_sha256'],'--effective-od-sha256',sha(effective),'--receipt-id',a.receipt_id,'--receipt-artifact-sha256',a.review_sha)
    cfg,_=cfg_for(config);need((len(cfg.document['response_slots']),len(cfg.document['coordinate_slots']),len(cfg.document['weight_slots']))==(651,3,0) and not any(x.get('copy_observed_raw') for x in cfg.document['coordinate_slots']),'RESTRICTED_SCOPE_DRIFT')
    continuation('retained-plan',provider,a.physical_provider_sha,out/'logical','--received-config',config,'--effective-od',effective,'--effective-od-parent',parent,'--receipt-index',index,'--independent-index-sha256',a.index_sha)
    st=read(out/'logical/SRC07.owner-inputs.TEMPLATE.json');p1,h1=mm.make_provider(st,out/'request-provider')
    run(runtime/'tools/golddust.py','--check-inputs','--profile-file',st['profile']['path'],'--profile-sha256',st['profile']['sha256'],'--partition-plan',st['prepare_plan']['path'],'--partition-plan-sha256',st['prepare_plan']['sha256'])
    rr=out/'UNISSUED_LOGICAL_RETENTION.json';argv=[sys.executable,str(kit/'host_continue.py'),str(runtime),str(p1),h1,str(rr),'--mode','retention-requests','--received-head',s['runtime_head']]
    report=supervise_native_phase(argv,cwd=runtime,write_roots=[out]);save(out/'retention-economy.json',report);need(report['worker_exit']==0 and report['stop_reason'] is None,'RETENTION_PROJECTION_HELD')
    envelope=read(rr);need(envelope['status']=='UNISSUED_EXPECTED_BINDINGS' and envelope['profile']==st['profile'] and envelope['prepare_plan']==st['prepare_plan'],'RETENTION_SCOPE_DRIFT')
    requests=envelope['requests'];mapping={}
    for r in requests:
        k=r['country_key'];need(k not in mapping and r['source_id']=='SRC07' and r['source_sha256']==s['source_sha256'] and r['source_decision_ref']==dec.decision_ref.as_dict() and r['operations']==['LOCAL_I02_PREPARE','LOCAL_I02_REOPEN'] and r['currentness']=='CURRENT_GRANTED' and r['revocation']=='NONE_RECORDED','LOGICAL_RETENTION_SCOPE_DRIFT')
        path=out/('retention-'+hashlib.sha256(k.encode()).hexdigest()+'.json');save(path,materialize(r));g.check_retention(path,sha(path),r);mapping[k]=pin(path)
    st.update(retention_decisions=mapping,retention_requests=pin(rr));p2,h2=mm.make_provider(st,out/'selected-provider');continuation('preflight',p2,h2,out/'unused');continuation('selection-request',p2,h2,out/'UNISSUED_SELECTION_REQUEST.json')
    print('G4: receive actual exact closure/marker under the already issued user-delegated scope; no new Browser approval. Run common ./GOLDDUST ArabBar8.')
if __name__=='__main__':main()
