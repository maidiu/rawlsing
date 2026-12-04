#!/usr/bin/env python3
"""Narrow WVS7 R13 input repair. Owner-family authority is separate from semantics.
Proposal generation does not issue authority. Materialization requires actual
independently approved owner adjudication; incumbent AuthorityMaintenanceExecutor
performs sealing. No modification of the common runtime or guards.
"""
import argparse, copy, hashlib, json, os, platform, shutil, sys, zipfile
from pathlib import Path
HERE=Path(__file__).resolve().parent
R13='eded4c7d038b1474e7c8994ecfa70aa043b038a8'
SRC='2bd2a20fc565e7e7b4b2030fd8457db4d0d88160c5ee5186e9ea6c267209af7d'
OLD='c0a243c10e2ff2d57ed234856fe70ef1d3a152812196927be250bc7ecadce1a9'
OLD_PARENT='a0e2df02c6e30657a5097fd95d5cfc5aea417e261c0cb1eacbb17edb36b16b67'
EXTRACTION='ad9edef43991d43d17817d739b0bd2d69d96de814e6afa4f9ec8e2d852c81c8c'
PREFIX='WVS7_R13_MAINMAC_EXECUTION_KIT_R1/'
KIT_SHA='f513fef430a8fa0f385d9bd6d042d9a107d0e2519766c86867be9aa0cb0d7cf4'
CONSOLIDATED='1bd617db66d613ebbcbb4a925c93f0feb9a4a0141fa7270c28ff8c68a2ce5468'
BOOK='69e68f0b7d054aded816cd70d538c0cf83d297916cb79dcdfd9db193fcc5bb6c'
FAMILIES={'RespondentEvent@1.0.0':('SOURCE_SEMANTICS_TOPOLOGY','R157-SRC35-SOURCE-SOURCE','RESPONSE'), 'EmpiricalCoordinateFact@1.0.0':('COORDINATE_SEMANTICS','R157-SRC35-COORD-SOURCE','COORDINATE')}
HISTORICAL_42=set('Q138 Q173 Q260 Q261 Q262 Q263 Q264 Q265 Q266 Q267 Q268 Q269 Q270 Q271 Q272 Q273 Q274 Q275 Q275A Q276 Q276A Q277 Q277A Q278 Q278A Q279 Q280 Q284 Q287 Q288 Q47 Q51 Q52 Q53 Q54 Q55 Q56 V001 V001A_01 V002 V002A_01 X002_02B'.split())
RUNTIME_PINS={'rawlsing_next/pre553_authority_maintenance.py':'547e6bf20354f38179a0e2600de64c7cb2260ea0','rawlsing_next/pre553_empirical_objects.py':'87a030bf075d1ebd250d916021df4e1ed0557053','rawlsing_next/pre553_empirical_authority.py':'ca65a7fd4d52f0c44447434559b1d09412e7aa39','rawlsing_next/pre553_source_backed_c11_facade.py':'69463ad4a27c67432843a82badd8d1b675d7f792','rawlsing_next/pre553_source_mapping_metadata.py':'51ed92e1040d27acfc04de507b8c7eaa52285cca','rawlsing_next/pre553_r157_projection_adapter.py':'632ce349f2a34c6a7bf6d5ef9a88902a15c07104','tools/pyat_src04_original_preparation.py':'cf513337dfabb6ace13ac193a01a99883403f001'}
LIMITS=['Recorded source-local family representation only','No new canonical transformation, positive routing, risk-set, weights, population, comparison, structural or I03 authority','Preserve all existing semantic DEFERs, raw states, roles, holds and exact source scope','Retained local prepare and reopen only; separate source, retention, host and selection decisions required']
def need(x,m):
    if not x: raise RuntimeError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def digest(p):return sha(Path(p).read_bytes())
def jb(d):return (json.dumps(d,sort_keys=True,indent=2,ensure_ascii=False,allow_nan=False)+'\n').encode()
def put(p,b):
    with Path(p).open('xb') as f:f.write(b)
def load(p):return json.loads(Path(p).read_bytes())
def flat(x):
    d=x.semantic_projection();return {**{k:v for k,v in d.items() if k not in ('schema_id','schema_version','semantic_fields')},**d['semantic_fields']}
def read_inputs(kit):
    need(digest(kit)==KIT_SHA,'EXACT_R1_KIT_REQUIRED')
    import io
    with zipfile.ZipFile(kit) as z:
        m=json.loads(z.read(PREFIX+'MANIFEST.json'))
        need(set(z.namelist())=={PREFIX+n for n in set(m)|{'MANIFEST.json'}},'R1_MANIFEST_CENSUS')
        for n,p in m.items():
            b=z.read(PREFIX+n);need(len(b)==p['bytes'] and sha(b)==p['sha256'],'R1_PAYLOAD:'+n)
        raw=z.read(PREFIX+'inherited/WVS7_R13_CONSOLIDATED_PREPARATION_R1.zip')
    need(sha(raw)==CONSOLIDATED,'EXACT_CONSOLIDATED_REQUIRED')
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        files={n:z.read(n) for n in z.namelist()}
    m=json.loads(files['RETURN_MANIFEST.json']);need(set(files)==set(m)|{'RETURN_MANIFEST.json'},'CONSOLIDATED_MANIFEST_CENSUS')
    for n,p in m.items():need(len(files[n])==p['bytes'] and sha(files[n])==p['sha256'],'CONSOLIDATED_PAYLOAD:'+n)
    p='inherited-S5/inputs/'
    for n,h in [('config.json',OLD),('incidence_parent.json',OLD_PARENT),('effective_od.json',EXTRACTION)]:need(sha(files[p+n])==h,'EXACT_PARENT_INPUT:'+n)
    return files

def make_proposal(files):
    from rawlsing_next.pre553_empirical_objects import AuthoritySnapshot,ExactRef
    from rawlsing_next.pre553_authority_maintenance import AuthorityMaintenanceExecutor,AuthorityCandidate
    from rawlsing_next.pre553_source_mapping_metadata import canonical_sha256
    p='inherited-S5/inputs/';old=json.loads(files[p+'config.json']);parent=json.loads(files[p+'incidence_parent.json'])
    need(old['authority']==parent['authority'] and old['slot_owner_sets']==parent['slot_owner_sets'],'STALE_OWNER_PARENT')
    slots=parent['slot_owner_sets'];need(len(slots)==42 and {s['slot']['name'] for s in slots}==HISTORICAL_42,'EXACT_42_HISTORICAL_MEMBERSHIP_REQUIRED')
    byid={s['authority_id']:s for s in parent['authority']['snapshots']}
    for s in slots:
        need({x['owner_family'] for x in s['owners']}==set(FAMILIES),'DUAL_OWNER_FAMILY_MISMATCH')
        for o in s['owners']:
            a=byid[FAMILIES[o['owner_family']][1]]
            need(a['decision_state']=='DEFER' and o['authority_refs']==[{'authority_id':a['authority_id'],'authority_version':a['authority_version'],'authority_content_hash':a['authority_content_hash']}],'EXACT_DEFERRED_PARENT_REQUIRED')
    ex=AuthorityMaintenanceExecutor(initial_snapshots=[AuthoritySnapshot(**a) for a in parent['authority']['snapshots']]);
    # Exact historical role membership receipt and generated-court scope anchor.
    # The old generated authority snapshots are NOT imported or promoted.
    refs=(ExactRef('SOURCE_CONFIG','urn:rawlsing:src35:compiled-R13-parent',OLD),ExactRef('SOURCE_CONFIG','urn:rawlsing:src35:incidence-parent',OLD_PARENT),ExactRef('EFFECTIVE_OD','urn:rawlsing:src35:effective-od',EXTRACTION),ExactRef('SOURCE_SNAPSHOT','urn:rawlsing:src35:WVS7',SRC),ExactRef('CODEBOOK','urn:rawlsing:src35:section1-reconciled',BOOK),ExactRef('REVIEW_RECEIPT','urn:rawlsing:src35:historical-role-membership',sha(jb(sorted(HISTORICAL_42)))))
    ev=ex.record_evidence(evidence_role='WVS7_RETAINED_OWNER_FAMILY_REPAIR_SOURCE_STATIC',evidence_refs=refs)
    candidates=[]
    for fam,(kind,oldid,tag) in FAMILIES.items():
        a=AuthoritySnapshot(**byid[oldid]);c=AuthorityCandidate(candidate_id='SRC35-R13-DUAL-OWNER-'+tag,candidate_revision=1,authority_id='SRC35-R13-RETAINED-DUAL-'+tag,authority_version='1.0.0',authority_kind=kind,proposed_decision_state='ALLOW',governed_operations=('R157_WVS_PROJECTION',),governed_object_families=(fam,),scope_envelope={'source_id':'SRC35','source_sha256':SRC,'selected_parent_config_sha256':OLD,'incidence_parent_sha256':OLD_PARENT,'effective_od_sha256':EXTRACTION,'physical_slots':[s['slot'] for s in slots],'family':fam,'operation_scope':'EXACT_RETAINED_SOURCE_LOCAL_PREPARE_REOPEN_OWNER_INCIDENCE_ONLY','limits':LIMITS},effective_time_or_interval='WVS_W7',evidence_receipt_refs=(ev.ref,),proposed_parent_authority_refs=(a.authority_ref,),proposed_negative_limit_refs=(),proposed_supersession_refs=(),interpretation_semantics={'only':'Explicit second-owner incidence in GovernedC11Projection; no semantic-state promotion','limits':LIMITS},replay_protocol_ref=ExactRef(**byid['R157-SRC35-REPLAY-SOURCE']['replay_protocol_ref']))
        ex.intake_candidate(c);candidates.append(c)
    proposal={'status':'UNISSUED_OWNER_FAMILY_ADJUDICATION_REQUEST','source_sha256':SRC,'compiled_parent_sha256':OLD,'incidence_parent_sha256':OLD_PARENT,'effective_od_sha256':EXTRACTION,'codebook_sha256':BOOK,'runtime':R13,'historical_evidence':{'lane_a_commit':'a06f2bced8677453cf77fec5e622cb334a9810a5','lane_a_blob':'7213e0f7aa430b6faee609cdb26751101e15330f','HB01_owner_family_closure_blob':'8cf803d577c8f5ce14cea8fda65d61f0057ece60','HB01_report_blob':'172ff4bee2f66ee8ea8b086d7d226f778116bf64','HB01_generated_court_blob':'9017177458b7e12cb26dd068ce0606395b071738','ceiling':'Historical role evidence and generated positive owner authority court; not current native authority'},'limits':LIMITS,'evidence_receipt':ev.as_dict(),'candidates':[c.as_dict() for c in candidates]}
    return proposal,ex,candidates,old,parent

def compile_successor(files,proposal,ex,candidates,old,parent,approval_refs,*,test_only=False):
    """Use incumbent explicit adjudication/seal. Caller must supply authentic owner refs.
    In the independent test court only, synthetic refs are labelled TEST_ONLY and
    results cannot be written as a native kit. No broad original authority upgraded.
    """
    from rawlsing_next.pre553_empirical_objects import ExactRef
    from rawlsing_next.pre553_r157_projection_adapter import SourceConfig,canonical_config_hash
    from rawlsing_next.pre553_source_mapping_metadata import compile_received_od,canonical_sha256,verify_effective_od_local_binding
    need(test_only or all('TEST' not in x['kind'].upper() and not x['object_id'].startswith('urn:test:') for x in approval_refs.values()),'TEST_ONLY_AUTHORITY_NOT_ADMISSIBLE')
    new=copy.deepcopy(parent);new['config_revision']=old['config_revision']+1
    byfam={}
    for c in candidates:
        ad=ex.adjudicate_candidate(c.ref,decision='APPROVED',adjudicator_ref=ExactRef(**approval_refs['adjudicator_ref']),adjudication_authority_ref=ExactRef(**approval_refs['adjudication_authority_ref']),findings_ref=ExactRef(**approval_refs['findings_ref']))
        seal=ex.seal_revision(c.ref,ad.ref,seal_attestation_ref=ExactRef(**approval_refs['seal_attestation_ref']))
        snap=ex.resolve_historical_exact(seal.authority_ref);new['authority']['snapshots'].append(flat(snap));new['authority']['required_refs'].append(snap.authority_ref.as_dict());byfam[c.governed_object_families[0]]=snap.authority_ref.as_dict()
    for s in new['slot_owner_sets']:
        for o in s['owners']:o['authority_refs']=[byfam[o['owner_family']]]
    # A new exact producer identity: existing row identity, universe, response,
    # coordinate, replay and routing objects remain untouched.
    pid=new['authority']['projection_identity_ref'];pid['object_id']+=':R13-DUAL-OWNER-SUCCESSOR';pid['content_hash']=sha(jb({'parent':OLD,'owner_refs':byfam,'findings':approval_refs['findings_ref']}))
    new['evidence']['pinned_inputs'].append({'kind':'SRC35_OWNER_FAMILY_ADJUDICATION_RECEIPT','sha256':approval_refs['findings_ref']['content_hash']})
    p='inherited-S5/inputs/';e=files[p+'effective_od.json'];a=json.loads(e)
    result=compile_received_od(new,e,expected_parent_canonical_sha256=canonical_sha256(new),expected_source_sha256=SRC,expected_inheritance_sha256=EXTRACTION,expected_receipt_id=a['receipt']['id'],expected_receipt_artifact_sha256=a['receipt']['source_sha'],expected_documentary_codebook_sha256=BOOK)
    doc=result['document'];cfg=SourceConfig(doc)
    verify_effective_od_local_binding(doc,a,expected_extraction_sha256=canonical_sha256(a),expected_config_sha256=canonical_config_hash(cfg),expected_source_sha256=SRC,parent_document=new,expected_parent_sha256=canonical_sha256(new))
    allowed={'authority','slot_owner_sets','config_revision','evidence'}
    need(all(doc[k]==old[k] for k in old if k not in allowed),'UNRELATED_SCIENTIFIC_DRIFT')
    need(doc['authority']['snapshots'][:len(old['authority']['snapshots'])]==old['authority']['snapshots'],'EXISTING_AUTHORITY_MUTATED')
    need(doc['authority']['required_refs'][:len(old['authority']['required_refs'])]==old['authority']['required_refs'],'EXISTING_AUTHORITY_DROPPED')
    need(len(doc['authority']['snapshots'])==len(old['authority']['snapshots'])+2,'EXACT_TWO_NEW_FAMILY_SNAPSHOTS_REQUIRED')
    need(doc['evidence']['received_od']==old['evidence']['received_od'],'COMPILED_OD_DRIFT')
    return doc,new,ex.export_checkpoint(),byfam

def project_court(doc, *, generated_row_count=1):
    """Constructor only: 97,220 generated identity placeholders, one selected
    synthetic ordinal. No real row keys or values. Does not grant native use."""
    from rawlsing_next.pre553_r157_projection_adapter import SourceConfig,build_governed_c11_projection
    from rawlsing_next.pre553_c11_integrity import TypedAbsence
    keys=dict.fromkeys(range(1,97221),TypedAbsence('UNKNOWN','GENERATED_KEY_PLACEHOLDER_ONLY'))
    return build_governed_c11_projection(SourceConfig(doc),row_native_keys=keys,country_row_ordinals=tuple(range(1,generated_row_count+1)),packed_routing=True)

def runtime(rt,host_required=False):
    import subprocess
    if host_required:
        need(platform.system()=='Darwin','ACTUAL_MAINMAC_REQUIRED')
        need(subprocess.check_output(['git','-C',str(rt),'rev-parse','HEAD'],text=True).strip()==R13,'EXACT_R13_REQUIRED')
        need(not subprocess.check_output(['git','-C',str(rt),'status','--porcelain','--untracked-files=all'],text=True).strip(),'CLEAN_R13_REQUIRED')
    # Exact relevant runtime owners, even for the source-static replay.
    for n,h in RUNTIME_PINS.items():
        b=(rt/n).read_bytes();need(hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==h,'R13_OWNER_BLOB_MISMATCH:'+n)
    sys.path.insert(0,str(rt));sys.dont_write_bytecode=True

def actual_approval(path,pin,proposal):
    p=Path(path);need(p.is_absolute() and p.is_file() and not p.is_symlink() and p.stat().st_uid==os.getuid() and not p.stat().st_mode&0o077,'PRIVATE_OWNER_APPROVAL_REQUIRED');need(digest(p)==pin,'INDEPENDENT_OWNER_APPROVAL_PIN_REQUIRED')
    a=load(p);need(a.get('status')=='COMPETENT_OWNER_APPROVED_EXACT_REQUEST' and a.get('request_sha256')==sha(jb(proposal)) and a.get('currentness')=='CURRENT_GRANTED' and a.get('revoked') is False and a.get('user_decision_ref') and a.get('issued_at'),'EXACT_CURRENT_OWNER_APPROVAL_REQUIRED')
    need(set(a.get('candidate_refs',[]))=={c['record_ref']['content_hash'] for c in proposal['candidates']},'BOTH_EXACT_CANDIDATES_MUST_BE_APPROVED')
    refs={k:a[k] for k in ('adjudicator_ref','adjudication_authority_ref','seal_attestation_ref')}
    need(all('TEST' not in v['kind'].upper() and not v['object_id'].startswith('urn:test:') for v in refs.values()),'TEST_ONLY_AUTHORITY_NOT_ADMISSIBLE')
    # Findings reference is exact independently pinned approval body, not a
    # locally asserted approved decision. This script does not authenticate the
    # authority of a human issuer; independent owner custody is required.
    refs['findings_ref']={'kind':'OWNER_ADJUDICATION_FINDINGS','object_id':'urn:rawlsing:src35:owner-adjudication:'+pin,'content_hash':pin}
    return refs

def build_kit(kit,files,doc,parent,checkpoint,byfam,approval_path,out):
    """Generate an entirely new kit root. The selected parent and compiled config
    are replaced only after actual independent adjudication. Historical inputs
    preserved in original nested archive. No original host state overwritten."""
    from rawlsing_next.pre553_r157_projection_adapter import canonical_config_hash,SourceConfig
    need(not out.exists(),'NEW_R2_KIT_ROOT_REQUIRED');out.mkdir(mode=0o700)
    with zipfile.ZipFile(kit) as z:
        for n in z.namelist():
            need(not Path(n).is_absolute() and '..' not in Path(n).parts,'SAFE_ARCHIVE_PATH');need(n.startswith(PREFIX),'EXACT_R1_ARCHIVE_PREFIX');p=out/n.removeprefix(PREFIX);p.parent.mkdir(parents=True,exist_ok=True);put(p,z.read(n))
    # Keep all original 59 payloads archived; successor adds exact new input
    # bodies and new matching S5 profile/plan pins to the existing staging path.
    original=out/'inherited'/'WVS7_R13_CONSOLIDATED_PREPARATION_R1.zip'
    newzip=out/'inherited'/'WVS7_R13_CONSOLIDATED_PREPARATION_R2_OWNER_RECEIVED.zip'
    raw=jb(doc);par=jb(parent);cs=sha(raw);canon=canonical_config_hash(SourceConfig(doc));ps=sha(par)
    newfiles=dict(files);prefix='inherited-S5/'
    newfiles[prefix+'inputs/config.json']=raw;newfiles[prefix+'inputs/incidence_parent.json']=par
    for n in ('profile.json',):
        key=prefix+'mainmac/'+n;p=json.loads(files[key]);p['qualified_config_file_sha256']=cs;p['qualified_config_canonical_sha256']=canon;p['effective_od_parent_file_sha256']=ps;newfiles[key]=jb(p)
        for name in ('prepare-plan.json','country20-prepare-plan.json'):
            k=prefix+'mainmac/'+name;plan=json.loads(files[k]);plan['profile_sha256']=sha(newfiles[key]);newfiles[k]=jb(plan)
    newfiles['owner-received/authority_maintenance_checkpoint.json']=jb(checkpoint)
    newfiles['owner-received/approval.json']=Path(approval_path).read_bytes()
    newfiles['owner-received/REPAIR_SCOPE.json']=jb({'original_archive_sha256':CONSOLIDATED,'new_config_sha256':cs,'new_config_canonical_sha256':canon,'new_parent_sha256':ps,'owner_family_refs':byfam,'unchanged':['physical_slots','items','questions','response_slots','coordinate_slots','weight_slots','routing','respondents','universe','residuals','source_relations','replay','supported_scope']})
    newfiles.pop('RETURN_MANIFEST.json');newfiles['RETURN_MANIFEST.json']=jb({n:{'bytes':len(b),'sha256':sha(b)} for n,b in newfiles.items()})
    with zipfile.ZipFile(newzip,'x',compression=zipfile.ZIP_DEFLATED) as z:
        for n,b in newfiles.items():z.writestr(n,b)
    # Existing provider/host logic unchanged. Only exact configuration/archive pins change.
    oldcanon=canonical_config_hash(SourceConfig(json.loads(files[prefix+'inputs/config.json'])))
    for n in ('host.py','SRC35_owner_provider.template.py'):
        path=out/n;t=path.read_text().replace(OLD,cs).replace(oldcanon,canon)
        if n=='host.py':t=t.replace(CONSOLIDATED,digest(newzip)).replace('WVS7_R13_CONSOLIDATED_PREPARATION_R1.zip',newzip.name).replace('WVS7-GOLDDUST-R13-RUN1','WVS7-GOLDDUST-R13-RUN2')
        path.write_text(t);compile(t,str(path),'exec')
    # Original previews/evidence are historical, not operative. Stage recomputes
    # actual new paths and exact source-decision/retention/selection requests.
    (out/'proposed-mainmac').rename(out/'HISTORICAL_R1_PREVIEWS_DO_NOT_USE')
    (out/'evidence').rename(out/'HISTORICAL_R1_EVIDENCE')
    (out/'local_preflight.py').rename(out/'HISTORICAL_R1_local_preflight.py')
    (out/'README.md').rename(out/'R1_HOST_INSTRUCTIONS_HISTORICAL_PINS.md')
    (out/'README.md').write_text('R2 owner-received narrow family correction. Use the same commands in R1_HOST_INSTRUCTIONS_HISTORICAL_PINS.md but set KIT to this directory and RUN to a NEW private WVS7-GOLDDUST-R13-RUN2 root. Do not reuse old source/retention decisions. Stage computes exact new pins. All R1 preview/evidence paths are historical. No I03.\n')
    put(out/'R2_SELECTED_PINS.json',jb({'configuration_sha256':cs,'canonical':canon,'parent_sha256':ps,'archive_sha256':digest(newzip),'approval_sha256':digest(approval_path)}))
    (out/'MANIFEST.json').unlink();put(out/'MANIFEST.json',jb({str(p.relative_to(out)):{'bytes':p.stat().st_size,'sha256':digest(p)} for p in out.rglob('*') if p.is_file()}))
    return load(out/'R2_SELECTED_PINS.json')

def main():
    os.umask(0o077);p=argparse.ArgumentParser(description=__doc__);p.add_argument('--runtime',type=Path,required=True);p.add_argument('--r1-kit',type=Path,required=True);s=p.add_subparsers(dest='cmd',required=True);q=s.add_parser('proposal');q.add_argument('--output',type=Path,required=True);q=s.add_parser('materialize');q.add_argument('--request',type=Path,required=True);q.add_argument('--approval',type=Path,required=True);q.add_argument('--approval-sha256',required=True);q.add_argument('--output',type=Path,required=True);a=p.parse_args();runtime(a.runtime,host_required=a.cmd=='materialize');f=read_inputs(a.r1_kit);proposal,ex,candidates,old,parent=make_proposal(f)
    if a.cmd=='proposal':put(a.output,jb(proposal));print(sha(jb(proposal)));return
    need(a.request.read_bytes()==jb(proposal),'EXACT_PROPOSAL_REQUIRED');refs=actual_approval(a.approval,a.approval_sha256,proposal);doc,parent,checkpoint,byfam=compile_successor(f,proposal,ex,candidates,old,parent,refs);proj=project_court(doc);need(len(proj.slot_owner_sets)==42,'FULL_DUAL_OWNER_PROJECTION_REQUIRED');need(len(proj.cache_identity)==64,'PROJECTION_CACHE_IDENTITY_REQUIRED');print(json.dumps(build_kit(a.r1_kit,f,doc,parent,checkpoint,byfam,a.approval,a.output),indent=2))
if __name__=='__main__':main()
