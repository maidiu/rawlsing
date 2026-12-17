"""Generated dual-estate observational equivalence and separately issued follow-up.
Derived from B07 fixture; test-only authorities, never original-source issuance.
"""
from dataclasses import replace
from itertools import product
from pathlib import Path
from time import perf_counter
import pandas as pd
import pytest
from rawlsing_next.tests.test_pre553_source_backed_c11_facade import _fixture
from rawlsing_next.tests.test_pre553_empirical_query import _ref,_query_authority,_branch_predicate,_query
from rawlsing_next.tests.test_pre553_discovery_adaptive import _authority
from rawlsing_next.pre553_physical_decoder import PHYSICAL_METADATA_CONTRACT,PhysicalVariable
from rawlsing_next.pre553_source_backed_c11_facade import (PhysicalSlot,ResponseSlotRule,ResponseValueRule,OccurrenceRule,RowRespondentBinding,physical_value_binding_key)
from rawlsing_next.pre553_carrier_execution import RuntimeObjectCatalog
from rawlsing_next.pre553_country_numeric_carrier import build_country
from rawlsing_next.pre553_empirical_objects import semantic_hash,ExactRef,RoutingEligibilityFact
from rawlsing_next.pre553_issued_workload import NativeWorkload,IssuedWorkloadRecord,canonical,operation_jobs
from rawlsing_next.pre553_route_b_production import I03ExecutionRequest
from rawlsing_next.pre553_saved_durable_delivery import execute_publish_country,open_country_product
from rawlsing_next.pre553_s04_dynamic_research import S04DynamicResearchSession,S04DynamicQuestion,SOURCEFREE_ONLY_ASSERTION
from rawlsing_next.pre553_physical_decoder import PhysicalMissingState
from relational_context import develop_social_concept

class Resolver:
    def __init__(self,record): self.record=record
    def resolve_current(self,ref):
        if ref!=self.record.decision_ref or self.record.scope!='TEST_ONLY_SOURCEFREE': raise ValueError('outside generated fixture')
        return self.record

def _generated_values(names,mode,rows,domains):
    """Test-only physical input, not an empirical decoder or new state authority."""
    if (mode or type(rows) is not tuple or not rows or len(rows)>2048
            or any(type(r) is not tuple or len(r)!=len(names) for r in rows)):
        raise ValueError("bounded generated complete physical rows required")
    if domains is None:
        if any(type(v) is not int or v not in (0,1) for r in rows for v in r):
            raise ValueError("bounded generated binary physical rows required")
        return [list(map(str,r))+['A'] for r in rows],{q:('0','1') for q in names}
    if (type(domains) is not dict or set(domains)!=set(names)
            or any(type(d) is not tuple or not 2<=len(d)<=4
                   or any(type(v) is not str or not v.strip() or len(v)>64 for v in d)
                   or len(set(d))!=len(d) for d in domains.values())):
        raise ValueError("explicit bounded nominal physical domains required")
    for i,q in enumerate(names):
        if (any(type(r[i]) is not str or r[i] not in domains[q] for r in rows)
                or {r[i] for r in rows}!=set(domains[q])):
            raise ValueError("generated rows must realize each exact declared nominal domain")
    return [list(r)+['A'] for r in rows],dict(domains)


def acquire(tmp_path, mode=False, *, edition_suffix="", generated_rows=None, generated_domains=None):
    missing=mode=='MISSING'; tag='B08-ECONOMY-GENERATED-'+('OPPOSED' if mode=='OPPOSED' else 'MISSING' if missing else 'ALIGNED')+edition_suffix; fx=_fixture(tag); p=fx['projection']; names=('X','W','Y','Z','P','Q','A','B')
    # Same parity construction as inherited R16; distinct risk set S for third joint.
    vals=[]
    for x,w,y in product((0,1),repeat=3):
        for rep in range(2): vals.append([str(v) for v in (x,w,y,x^w^y,y,1^(x^w^y),y,y)]+['A'])
    if mode=='OPPOSED':
        # Flip both property axes, leaving every within-position property joint
        # count unchanged. Y and P now disagree for every respondent.
        for row in vals: row[4:6]=[str(1-int(v)) for v in row[4:6]]
    if missing: vals[0][4]=None  # known eligible missing property value
    response_domains={q:('0','1') for q in names}
    if generated_domains is not None and generated_rows is None:
        raise ValueError("nominal domains require explicit generated rows")
    if generated_rows is not None:
        # Only test physical inputs/rules vary. Existing issuer and all retained
        # carrier, projection, S04 and owner-read mechanisms are unchanged.
        vals,response_domains=_generated_values(names,mode,generated_rows,generated_domains)
    qs=tuple(replace(p.questions[0],native_question_ref=_ref('QUESTION_NATIVE','B05-'+q)) for q in names)
    refs={q:b.native_question_ref for q,b in zip(names,qs)}
    people=tuple(replace(p.respondents[0],respondent_key=f'R{i}',source_native_respondent_key_ref_or_typed_absence=_ref('SOURCE_RESPONDENT',f'{tag}-R{i}')) for i in range(len(vals)))
    risks={s:_ref('RISK_SET',tag+'-'+s) for s in ('R','S')}
    route=[]
    for s in risks:
        for q in names:
            for i,r in enumerate(people):
                state='ELIGIBLE_APPLICABLE' if s=='R' or i%2==0 else 'NOT_ELIGIBLE'
                route.append(RoutingEligibilityFact(typed_state=state,authority_snapshot_refs=(fx["routing_auth"].authority_ref,),dependency_refs=(),empirical_universe_ref=fx["universe"].ref,parent_predicate_refs=(),scoped_respondent_ref=r.ref,question_or_target_ref=refs[q],risk_set_ref=risks[s],routing_rule_ref=_ref('ROUTING_RULE',f'{tag}-{s}-{q}'),applicability_state=state,routing_state=state,member_set_replay_ref=_ref('MEMBER_SET',f'{tag}-{s}-{q}'),producer_replay_locator_or_reference_root=_ref('REPLAY_ROOT',f'{tag}-{s}-{q}-{i}')))
    rules=[]
    for i,(q,b) in enumerate(zip(names,qs),1):
        occ=OccurrenceRule('0',_ref('TOPOLOGY','B05-'+q),{'kind':'SCALAR_SINGULAR','index':0})
        rules.append(ResponseSlotRule(PhysicalSlot(i,q),b,tuple(ResponseValueRule(physical_value_binding_key(v,PhysicalMissingState.OBSERVED_STORAGE_VALUE),'SUBSTANTIVE_RESPONSE',(occ,),v,fx['projection'].response_slots[0].values[0].transform_authority_ref) for v in response_domains[q])+(ResponseValueRule(physical_value_binding_key(None,PhysicalMissingState.SYSTEM_MISSING),'MISSING',(occ,)),)))
    pp=replace(p,respondents=people,row_bindings=tuple(RowRespondentBinding(i+1,r.ref) for i,r in enumerate(people)),questions=qs,response_slots=tuple(rules),routing=tuple(route),coordinate_slots=(replace(p.coordinate_slots[0],slot=PhysicalSlot(9,'G')),),weight_slots=())
    var=tuple(PhysicalVariable(i,n,None,n,{},(),{}, {}) for i,n in enumerate((*names,'G'),1))
    inc=replace(fx['incidence'],row_count=len(vals),variables=var,_frame=pd.DataFrame(vals,columns=(*names,'G')),file_metadata={'contract_schema':PHYSICAL_METADATA_CONTRACT,'raw_layout_declarations':{},'normalized_geometry':{},'display_metadata':{},'decoder_identity':{'fixture':tag}})
    src={**fx,'qrefs':refs,'respondents':{r.respondent_key:r for r in people},'risk_refs':risks};
    if generated_domains is not None:
        src['target_domains']=response_domains
    qa=_query_authority(tag);predicate=_branch_predicate(src,qa,tag=tag)
    specs=[_query(src,qa,predicate,targets,risk=s,tag=tag+str(i)) for i,(targets,s) in enumerate([(('X','W','Y','Z'),'R'),(('X','W','P','Q'),'R'),(('X','W','A','B'),'S')])]
    cat=RuntimeObjectCatalog((*fx['authorities'],qa),(predicate,),tuple(specs),())
    req=tuple(I03ExecutionRequest(q.ref,predicate.ref) for q in specs); jobs=operation_jobs(req,());root=semantic_hash({'fixture':tag});frontier=semantic_hash({'jobs':jobs,'root':root});decision=_ref('TEST_ONLY_DECISION',tag);host='B05-test';purpose='TEST_ONLY_RETAINED_RECURSION'
    desc=dict(source_edition=inc.source_sha256,native_item_ids=list(names),release_tag=pp.instrument_release_id,routing_and_risk={'fixture':True},carrier={'kind':'COUNTRY_NUMERIC'},country_and_population={'fixture':'A'},weight_design_estimand={'measure':'RAW'},missing_and_occurrence_policy={'fixture':True},target_conditioner_roles={'joint':list(names)})
    w=NativeWorkload(decision_ref=decision,source_factory_ref=_ref('TEST_ONLY_FACTORY',tag),descriptor=canonical(desc),projection=pp,catalog=cat,requests=req,discoveries=(),original_u_root=root,expected_frontier_root=frontier)
    rec=IssuedWorkloadRecord(decision_ref=decision,source_permission_ref=_ref('TEST_ONLY_SOURCE_PERMISSION',tag),scientific_permission_refs=(_ref('TEST_ONLY_SCIENCE_PERMISSION',tag),),host=host,purpose=purpose,source_sha256=inc.source_sha256,envelope_sha256=semantic_hash(w.envelope()),original_u_root=root,expected_frontier_root=frontier,expected_jobs=jobs,currentness='CURRENT_GRANTED',scope='TEST_ONLY_SOURCEFREE',native_universe_refs=(fx['universe'].ref,));resolver=Resolver(rec)
    path=tmp_path/'country.sqlite'; products=tmp_path/'products';products.mkdir();receipt=build_country(inc,country_variable='G',country_value='A',output=path,require_current=lambda:None)
    t=perf_counter(); pub=execute_publish_country(w,resolver,host=host,purpose=purpose,country_path=path,country_receipt=receipt,root_dir=products); acquisition_seconds=perf_counter()-t
    assert pub.complete and pub.batch_census['unit_count']==3
    cold=open_country_product(pub.receipt.root_path,expected_root=pub.receipt.root_identity,expected_release_ref=pub.release_identity.release_ref,country_receipt=receipt,workload=w,resolver=resolver,host=host,purpose=purpose)
    inquiries={}
    for key,q,meanings in zip(('entitlement','property','authority'),specs,(('gender priority','national priority'),('property claim','redistribution'),('authority','obedience'))):
        inquiries[key]={'question':S04DynamicQuestion(q.ref,predicate.ref,0),'description':key+' fixture propositions','position_axes':(0,1),'repertoire_axes':(2,3),'axis_meanings':{0:'resources',1:'credentials',2:meanings[0],3:meanings[1]},'active_ancestry':{0:('X',),1:('W',),2:(key+'-a',),3:(key+'-b',)},'budget':3,'max_position_order':2,'min_position_n':2}
    return dict(cold=cold,menu=inquiries,resolver=resolver,record=rec,workload=w,
                receipt=receipt,path=path,products=products,src=src,qa=qa,predicate=predicate,
                refs=refs,tag=tag,acquisition_seconds=acquisition_seconds,
                retained_bytes=sum(f.stat().st_size for f in products.rglob('*') if f.is_file()))


def issue_followup(e,targets=('X','W','Y','P'),risk='R'):
    """Explicit generated-only test issuance. No production source authority.

    The fresh query is NOT preloaded in the original runtime catalog. Reuse
    the same governed country carrier and independently supplied new workload
    decision; do not substitute the old authorization for the new question.
    """
    tag=e['tag']+'-FOLLOWUP-'+''.join(targets)+'-'+risk
    q=_query(e['src'],e['qa'],e['predicate'],targets,risk=risk,tag=tag)
    assert q.ref.key not in e['cold']._queries
    w=e['workload']; old=e['record']; predicate=e['predicate']
    cat=RuntimeObjectCatalog(w.catalog.authorities,(predicate,),(q,),())
    req=(I03ExecutionRequest(q.ref,predicate.ref),)
    jobs=operation_jobs(req,()); root=semantic_hash({'fixture':tag}); frontier=semantic_hash({'jobs':jobs,'root':root})
    decision=_ref('TEST_ONLY_DECISION',tag)
    w2=replace(w,decision_ref=decision,catalog=cat,requests=req,original_u_root=root,expected_frontier_root=frontier)
    rec=replace(old,decision_ref=decision,source_permission_ref=_ref('TEST_ONLY_SOURCE_PERMISSION',tag),
        scientific_permission_refs=(_ref('TEST_ONLY_SCIENCE_PERMISSION',tag),),
        envelope_sha256=semantic_hash(w2.envelope()),original_u_root=root,expected_frontier_root=frontier,expected_jobs=jobs)
    resolver=Resolver(rec)
    t=perf_counter()
    pub=execute_publish_country(w2,resolver,host=rec.host,purpose=rec.purpose,country_path=e['path'],country_receipt=e['receipt'],root_dir=e['products'])
    elapsed=perf_counter()-t
    assert pub.complete and pub.batch_census['unit_count']==1
    cold=open_country_product(pub.receipt.root_path,expected_root=pub.receipt.root_identity,expected_release_ref=pub.release_identity.release_ref,country_receipt=e['receipt'],workload=w2,resolver=resolver,host=rec.host,purpose=rec.purpose)
    return cold,q,elapsed

