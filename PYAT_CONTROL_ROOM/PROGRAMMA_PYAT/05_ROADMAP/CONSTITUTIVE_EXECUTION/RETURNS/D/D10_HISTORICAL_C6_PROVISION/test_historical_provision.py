"""Joined exact source with controlled material/empirical/C6 owner boundaries."""
from dataclasses import dataclass
from fractions import Fraction as F
from types import SimpleNamespace as N,ModuleType
from pathlib import Path
import importlib.util,json,sys,pytest
from test_covered_family import batch,Study,Held


@pytest.fixture
def joined(batch,monkeypatch):
    s=Study({('ab',('a','b')):{('0','0'):2,('1','1'):2}},4);s.calls=0;s.positions=('a','b')
    calls={'refine':0,'material':0,'path':0,'assembly':0};q=N(ref='q',target_refs=tuple('abcd'))
    class Packet:
        def __init__(self,m,ref):self.m=m;self.ref=ref
        def material(self):return self.m
    rows=[dict(output_states=['0','0','0','0'],raw_count=2),dict(output_states=['0','0','1','1'],raw_count=1),dict(output_states=['0','0','0','1'],raw_count=0)]
    finding=N(receipt=Packet({'complete_output_cells':rows},'joint'))
    @dataclass(frozen=True)
    class Situated:
        role:str;history_scope:tuple;source_query:str;crosswalk:str;position:tuple;activities:tuple
    root=('site','date','role','root');record='record';worlds=tuple(N(scope=(*root[:3],key),prefix=N(record=record,occurred=('a',)),state=state) for key,state in [('h1','FEASIBLE'),('h2','BLOCKED_IN_MODEL')]);field=N(scope=root,rules={'act':1},prefixes=lambda *args,**kw:worlds)
    request=Situated('role',root,'q','crosswalk',('0','0'),('act',))
    ex=ModuleType('exposure');ex.validate_exposures=lambda *args:None;ex.exposure_signature=lambda *args:('exposure',)
    rec=ModuleType('mastra.recipient');rec.Situated=Situated;rec.canonical_json=lambda x:json.dumps(x,sort_keys=True,separators=(',',':'))
    def refine_many(s,f,cases,*,slice_ref,prefix,withdrawn,proposed=None):
        calls['refine']+=1;out=[]
        assert proposed is None
        for w,req in cases:
            calls['material']+=1
            selected=[(tuple(c['output_states'][2+len(prefix):]),c['raw_count']) for c in rows if c['raw_count'] and c['output_states'][:2+len(prefix)]==list(req.position+prefix)]
            total=sum(n for _,n in selected)
            out.append(dict(source='source',base=slice_ref,prefix=prefix,empirical_state='CONDITIONAL_SOURCE_SUPPORT' if total else 'NO_OBSERVED_PREFIX',
                source_full_case_law=tuple((v,F(n,total)) for v,n in selected),request=req,material=N(scope=w.scope,state='BLOCKED_IN_MODEL' if withdrawn else w.state),selection=None,route_probability=None))
        return tuple(out)
    rec.refine_many=refine_many;rec.refine=lambda *a,**k:pytest.fail('unnecessary single refinement')
    owner=N(read_s04=lambda *a,**k:N(first_consumer=N(execution='e',knowledge=N(ref='k'))))
    rec._resolve=lambda *a:(owner,q);rec.DHIKRComparisonRequest=lambda **k:k;rec.SOURCEFREE_ASSERTION='generated'
    rec.build_empirical_field_forge_v3_handoff=lambda **k:N(first_consumer=N(knowledge=N(ref='k')),envelope=Packet({'min_branch_n':2},'env'),external_pin='pin')
    def run(**kw):calls['path']+=1;return tuple(kw['starting_conditions'].values())
    def assemble(**kw):
        calls['assembly']+=1;v=kw['path'];n=next(c['raw_count'] for c in rows if tuple(c['output_states'])==v)
        return Packet(dict(whole_case_state='SOURCEFREE_CELL_PROPOSAL_ONLY__NO_PERSON',hypothetical_joint_configuration=[dict(candidate_state=x) for x in v],original_selected_cell_n_if_disclosable=n,original_data_usable=False,world_or_actor_issuer=None,actor_state_transition=None),(kw['entrance'],v))
    rec.run_v3_sourcefree_context_path=run;rec.assemble_c6_contextual_entrance=assemble
    raw=ModuleType('rawlsing_next');c6=ModuleType('rawlsing_next.pre553_c6_seam_contextual_entrances');c6.ENTRY_PARENT='parent';c6.ENTRY_NADIA='nadia';c6.HELD_WORLD_STATE='held';c6.as_nonissuing_world_conditioned_prefix=lambda **kw:N(step={'state':'held','cells':[]})
    sys.modules['mastra'].recipient=rec
    for name,m in [('exposure',ex),('mastra.recipient',rec),('event_batch',batch),('rawlsing_next',raw),(c6.__name__,c6)]:monkeypatch.setitem(sys.modules,name,m)
    for name in ('c6_provisions','history_recipient'):
        spec=importlib.util.spec_from_file_location(name,Path(__file__).with_name(name+'.py'));m=importlib.util.module_from_spec(spec);monkeypatch.setitem(sys.modules,name,m);spec.loader.exec_module(m)
    h=sys.modules['history_recipient']
    def read(**kw):return h.read_historical_provisions(s,finding,field,record,(),request,admitted=(),slice_ref='slice',entrance=kw.pop('entrance','parent'),slot='test',seed=kw.pop('seed',0),**kw)
    return N(s=s,calls=calls,rec=rec,read=read,rows=rows)


def test_one_guard_and_refinement_without_disclosure_leak(joined):
    e=joined;out=e.read();assert e.s.reads==2 and e.calls==dict(refine=1,material=2,path=1,assembly=1)
    a,b=out.alternatives;assert a.scope!=b.scope and a.provision.material.state=='FEASIBLE' and b.provision.material.state=='BLOCKED_IN_MODEL'
    assert a.provision.entrances==b.provision.entrances and a.provision.withheld and b.provision.withheld
    assert not hasattr(out,'events') and not hasattr(out,'empirical') and not hasattr(a,'received') and not hasattr(a.provision,'source_full_case_law')
    assert out.authority=='SOURCEFREE_C6_HYPOTHETICAL_SUPPORT_ONLY'


def test_source_drift_during_c6_refuses_whole_return(joined,monkeypatch):
    e=joined;old=e.rec.assemble_c6_contextual_entrance
    def changed(**kw):e.s.domains['b']=('0','1','2');return old(**kw)
    monkeypatch.setattr(e.rec,'assemble_c6_contextual_entrance',changed)
    with pytest.raises(Held,match='retained evidence changed'):e.read()
    assert e.s.reads==2 and e.calls['refine']==1


def test_invalid_spec_and_two_disclosed_profiles(joined):
    e=joined
    with pytest.raises(ValueError):e.read(seed=-1)
    assert e.s.reads==0 and e.calls['refine']==0
    e.rows.append(dict(output_states=['0','0','1','0'],raw_count=2));out=e.read(entrance='nadia')
    assert all(len(a.provision.entrances)==2 and a.provision.withheld for a in out.alternatives)
    assert e.calls==dict(refine=1,material=2,path=2,assembly=2)
