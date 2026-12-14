"""Generated-only process court; fixture transport is NOT a production issuer.
Route/demand pins and mutable admission files are separate from historical R16.
No pickle, dynamic type imports, new source execution or production rights.
"""
from collections.abc import Mapping
from dataclasses import fields, replace
from fractions import Fraction as F
from hashlib import sha256
from pathlib import Path
from unittest.mock import patch
import json, os, subprocess, sys
import pytest
import B16_ADVISORY_COURT as b16
import B14_DECISION_INQUIRY_COURT as b14
from rawlsing_next import pre553_saved_durable_delivery as d, pre553_empirical_query as kernel, pre553_source_backed_c11_facade as f
from rawlsing_next.pre553_empirical_objects import CanonicalSemanticObject, ExactRef, AuthorityRef, canonical_json
from rawlsing_next.pre553_c11_integrity import TypedAbsence, RespondentIdentity, QuestionVariableBinding
from rawlsing_next.pre553_country_numeric_carrier import CountryReceipt
from rawlsing_next.pre553_issued_workload import NativeWorkload, IssuedWorkloadRecord
from rawlsing_next.pre553_carrier_execution import RuntimeObjectCatalog, materialize_public_object
from rawlsing_next.pre553_route_b_production import I03ExecutionRequest
from rawlsing_next.pre553_empirical_authority import AuthorityRegistry
from rawlsing_next.pre553_discovery_adaptive import AdaptiveSearchCheckpoint
from authored_world_handoff import formation_repertoire_offers, prepare_formation_authored_history, verify_handoff, repertoire_source_seals

# Bounded test wire only. Existing public-object materializer owns identity.
TYPES={c.__name__:c for c in (ExactRef,AuthorityRef,TypedAbsence,RespondentIdentity,QuestionVariableBinding,CountryReceipt,NativeWorkload,IssuedWorkloadRecord,RuntimeObjectCatalog,I03ExecutionRequest,f.GovernedC11Projection,f.RowRespondentBinding,f.PhysicalSlot,f.OccurrenceRule,f.ResponseValueRule,f.ResponseSlotRule,f.CoordinateValueRule,f.CoordinateSlotRule,f.WeightValueRule,f.WeightSlotRule,f.PhysicalSlotOwnerAuthorization,f.PhysicalSlotOwnerSet)}
def encode(x):
    if isinstance(x,CanonicalSemanticObject):return {'public':x.as_dict()}
    if type(x) in TYPES.values():return {'type':type(x).__name__,'fields':{a.name:encode(getattr(x,a.name)) for a in fields(x)}}
    if type(x) is bytes:return {'bytes':x.hex()}
    if type(x) is F:return {'fraction':[x.numerator,x.denominator]}
    if isinstance(x,Mapping):return {'mapping':{k:encode(v) for k,v in x.items()}}
    if type(x) in (tuple,list):return {'sequence':[encode(v) for v in x]}
    if x is None or type(x) in (str,int,bool,float):return x
    raise TypeError(f'fixture wire unsupported: {type(x)}')
def decode(x):
    if x is None or type(x) in (str,int,bool,float):return x
    if type(x) is not dict:raise ValueError('fixture wire shape')
    if set(x)=={'public'}:return materialize_public_object(x['public'])
    if set(x)=={'bytes'}:return bytes.fromhex(x['bytes'])
    if set(x)=={'fraction'}:return F(*x['fraction'])
    if set(x)=={'mapping'}:return {k:decode(v) for k,v in x['mapping'].items()}
    if set(x)=={'sequence'}:return tuple(decode(v) for v in x['sequence'])
    if set(x)=={'type','fields'} and x['type'] in TYPES:
        cls=TYPES[x['type']]
        if set(x['fields'])!={a.name for a in fields(cls)}:raise ValueError('fixture fields drift')
        return cls(**{k:decode(v) for k,v in x['fields'].items()})
    raise ValueError('fixture wire unsupported shape')
def write(path,obj):
    raw=canonical_json(obj).encode();tmp=path.with_suffix('.tmp');tmp.write_bytes(raw);os.replace(tmp,path);return sha256(raw).hexdigest()
def read(path,pin=None):
    raw=path.read_bytes()
    if pin is not None and sha256(raw).hexdigest()!=pin:raise ValueError('fixture route pin mismatch')
    obj=json.loads(raw)
    if canonical_json(obj).encode()!=raw:raise ValueError('noncanonical fixture wire')
    return obj
class DiskFixtureResolver:
    """Test-only external currentness input, not permission from receipt."""
    def __init__(self,path):self.path=path
    def resolve_current(self,ref):
        rec=decode(read(self.path))
        if type(rec) is not IssuedWorkloadRecord or rec.scope!='TEST_ONLY_SOURCEFREE' or rec.original_wave_identity is not None or rec.decision_ref!=ref:raise ValueError('outside generated fixture admission')
        return rec

def save_source(root,name,src):
    write(root/(name+'.grant.json'),encode(src.resolver.record))
    return encode(dict(closure_path=str(src.closure_path),expected_root=src.expected_root,expected_release_ref=src.expected_release_ref,country_receipt=src.country_receipt,workload=src.workload,host=src.host,purpose=src.purpose))
def load_source(root,name,wire):return d.SelectedCountryQuestionSource(**decode(wire),resolver=DiskFixtureResolver(root/(name+'.grant.json')))
def save_demand(kw):
    a=kw['discovery_authority'];reg=kw['authority_registry']
    return encode({**{k:v for k,v in kw.items() if k not in ('authority_registry','joint_source')},'snapshots':tuple(reg.resolve_exact(r).snapshot for r in a.authority_snapshot_refs)})
def restore_demand(wire):
    kw=decode(wire);kw['authority_registry']=AuthorityRegistry(kw.pop('snapshots'));return kw

def formation(out,advice):
    offers=formation_repertoire_offers(out,advisory_dependencies=(advice,))
    sl=next(s for s in offers['slices'] if s['inquiry']=='property' and len(s['offer_ids'])>=2)
    choice={'id':'relief','arena':'provision','carrier_roles':['worker','household'],'offer_ids':[sl['offer_ids'][0]],'public_notice_ids':['food_notice'],'interpretation':'fictional alternative','reproduction_channels':[{'resource':'food','provider_role':'collective','controller_role':'collective','beneficiary_role':'household','cost_bearer_role':'worker','renewal_condition':'reserve renewed','rule_id':'gate'}]}
    packet=prepare_formation_authored_history(out,advisory_dependencies=(advice,),formation_choices=[choice],scenario_id='generated-formation',rationale='provisional research only',positions=[{'id':'position','actor':'worker','field':'relief_access','value':'admitted','effective_from':0,'effective_until':1}],rules=[{'id':'gate','operation':'EAT','location':'home','effective_from':0,'effective_until':1,'all_of':[{'kind':'RECORDED_POSITION','field':'relief_access','equals':'admitted'}]}],public_notices=[{'id':'food_notice','public':True,'location':'home','public_terms':['eat','available'],'public_text':'Food is available here.','effective_from':0,'effective_until':20}])
    assert verify_handoff(packet,advisory_dependencies=(advice,))
    assert repertoire_source_seals(packet,advisory_dependencies=(advice,))[1][2]==packet
    return packet

def produce(root,mode):
    if mode=='concept':
        case=b16.setup(root);out,_,adv=b16.run(case,minimum=F(1,2),demand=(b16.CELLS[:3],b16.CELLS));_,_,_,l,lref,r,rref=case
        a,reg,rule,child=b16._authority('B16-advice')
        kw=dict(left_query_ref=lref,right_query_ref=rref,left_event_cell='1',right_event_cell='1',questions=((b16.CELLS[:3],b16.CELLS),),minimum_probabilities=(F(1,2),),discovery_authority=a,authority_registry=reg,root_rule=rule,child_rule=child,budget=1)
        receipt=adv[0].advisory_dependency();packet=formation(out,adv[0]);joint=None
    else:
        e,l,r,kw,_=b14.setup(root,'OPPOSED' if mode=='opposed' else False)
        i=0 if mode=='sufficient' else 2
        kw={**kw,'questions':(b14.QUESTIONS[i],),'minimum_probabilities':(b14.MINIMA[i],)}
        joint=kw['joint_source'];adv=b14.run((e,l,r,kw,None));receipt=adv.advisory_dependency();out=None;packet=None
    routes={'left':save_source(root,'left',l),'right':save_source(root,'right',r),'demand':save_demand(kw)}
    if joint is not None:routes['joint']=save_source(root,'joint',joint)
    pin=write(root/'routes.json',routes);write(root/'history.json',{'receipt':receipt,'concept':out,'packet':packet})
    assert not (root/'country.sqlite').exists()
    print(json.dumps({'pid':os.getpid(),'pin':pin,'mode':mode}))
def revoke(root,name):
    path=root/(name+'.grant.json');rec=decode(read(path));write(path,encode(replace(rec,currentness='REVOKED')))
def consume(root,pin,mode):
    assert not (root/'country.sqlite').exists()
    routes=read(root/'routes.json',pin);hist=read(root/'history.json');l=load_source(root,'left',routes['left']);r=load_source(root,'right',routes['right']);kw=restore_demand(routes['demand'])
    if 'joint' in routes:kw['joint_source']=load_source(root,'joint',routes['joint'])
    with patch.object(kernel,'execute_empirical_query',side_effect=AssertionError('new I03')),patch.object(d,'execute_issued_workload',side_effect=AssertionError('new issuance')),patch.object(d,'execute_publish_country',side_effect=AssertionError('new publish')),patch('B08_ECONOMY_FIXTURE.acquire',side_effect=AssertionError('new acquisition')),patch('B08_ECONOMY_FIXTURE.issue_followup',side_effect=AssertionError('new followup')):
        if mode=='refuse':
            try:d.readmit_country_s04_decision_advice_selected(hist['receipt'],l,r,**kw)
            except (ValueError,FileNotFoundError) as exc:print(json.dumps({'pid':os.getpid(),'refused':str(exc)}));return
            raise AssertionError('revoked admission accepted')
        adv=d.readmit_country_s04_decision_advice_selected(hist['receipt'],l,r,**kw)
        assert adv.advisory_dependency()==hist['receipt']
        checkpoint=AdaptiveSearchCheckpoint.from_dict(adv.search.checkpoint.as_dict());assert checkpoint==adv.search.checkpoint
        result={'pid':os.getpid(),'reads':[x['blobs_read'] for x in adv.selected_sources],'decisions':list(adv.minimum_probability_decisions),'visits':len(checkpoint.visits),'formation':hist['concept'] is not None,'joint_offer_state':adv.joint_offer_state}
        if hist['concept'] is not None:
            packet=formation(hist['concept'],adv);assert packet==hist['packet']
            subprocess.run([sys.executable,__file__,'revoke',str(root),'left'],check=True)
            with pytest.raises(ValueError):verify_handoff(packet,advisory_dependencies=(adv,))
        print(json.dumps(result))
def proc(*args):
    p=subprocess.run([sys.executable,__file__,*map(str,args)],capture_output=True,text=True)
    assert p.returncode==0,p.stderr
    return json.loads(p.stdout.strip().splitlines()[-1])
@pytest.mark.parametrize('mode,expected,reads',[('concept','MINIMUM_MET',[13,13]),('aligned','MINIMUM_MET',[13,13,13]),('opposed','MINIMUM_NOT_MET',[13,13,13])])
def test_process_boundary(tmp_path,mode,expected,reads):
    producer=proc('produce',tmp_path,mode)
    if mode=='concept':
        bad=subprocess.run([sys.executable,__file__,'consume',str(tmp_path),'0'*64,'positive'],capture_output=True,text=True)
        assert bad.returncode!=0 and 'fixture route pin mismatch' in bad.stderr
        original=(tmp_path/'left.grant.json').read_bytes();(tmp_path/'left.grant.json').unlink()
        missing=proc('consume',tmp_path,producer['pin'],'refuse');assert missing['refused']=='CURRENT_DECISION_RESOLVER_REFUSED'
        (tmp_path/'left.grant.json').write_bytes(original)
    res=proc('consume',tmp_path,producer['pin'],'positive')
    assert res['pid']!=producer['pid'] and res['reads']==reads and res['decisions'][0].startswith(expected)
    assert res['formation']==(mode=='concept') and res['visits']==len(reads)-1
    if mode!='concept':subprocess.run([sys.executable,__file__,'revoke',str(tmp_path),'joint'],check=True)
    denial=proc('consume',tmp_path,producer['pin'],'refuse');assert 'refused' in denial
    print(mode,producer,res,denial)
def test_process_unselected_revoked_joint(tmp_path):
    producer=proc('produce',tmp_path,'sufficient')
    proc2=subprocess.run([sys.executable,__file__,'revoke',str(tmp_path),'joint'],check=True)
    result=proc('consume',tmp_path,producer['pin'],'positive')
    assert result['pid']!=producer['pid'] and result['reads']==[13,13] and result['visits']==1
    assert result['joint_offer_state']=='OFFERED_NOT_SELECTED_FOR_THIS_DEMAND__EMPIRICAL_CONTENT_UNKNOWN'
    print('unselected revoked offer',producer,result)

if __name__=='__main__':
    op,root,*args=sys.argv[1:];{'produce':produce,'consume':consume,'revoke':revoke}[op](Path(root),*args)
