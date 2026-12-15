"""Local contract doubles for the exact detached orchestration; no owner solver."""
from fractions import Fraction as F
from types import SimpleNamespace as N, ModuleType
from dataclasses import dataclass
import json,sys,pytest
from c6_provisions import provisions

class Held(RuntimeError):pass
class Packet:
    def __init__(self,m,ref):self.m=m;self.ref=ref
    def material(self):return self.m

@pytest.fixture
def setup(monkeypatch):
    calls=[];s=N(calls=0,positions=('a','b'));q=N(ref='q',target_refs=tuple('abcd'))
    rows=[dict(output_states=['0','0','0','0'],raw_count=2),dict(output_states=['0','0','1','1'],raw_count=1),dict(output_states=['0','0','0','1'],raw_count=0)]
    finding=N(receipt=Packet({'complete_output_cells':rows},'joint'))
    @dataclass(frozen=True)
    class Req:position:tuple;history_scope:tuple
    f=N(scope=('open',));g=N(scope=('closed',));cases=((f,Req(('0','0'),f.scope)),(g,Req(('0','0'),g.scope)))
    def canonical(x):return json.dumps(x,sort_keys=True,separators=(',',':'))
    def refine(s,finding,cases,*,slice_ref,prefix,withdrawn):
        out=[]
        for field,req in cases:
            selected=[(c['output_states'][2+len(prefix):],c['raw_count']) for c in rows if c['raw_count'] and c['output_states'][:2+len(prefix)]==list(req.position+prefix)]
            total=sum(n for _,n in selected)
            law=tuple((tuple(v),F(n,total)) for v,n in selected)
            out.append(dict(request=req,source='source',base=slice_ref,selection=None,route_probability=None,source_full_case_law=law,
                            material=N(scope=field.scope,state='BLOCKED_IN_MODEL' if withdrawn or field.scope==g.scope else 'FEASIBLE'),
                            empirical_state='CONDITIONAL_SOURCE_SUPPORT' if total else 'NO_OBSERVED_PREFIX'))
        return tuple(out)
    rec=ModuleType('mastra.recipient');rec.refine_many=refine;rec.canonical_json=canonical
    owner=N(read_s04=lambda *a,**k:N(first_consumer=N(execution='e',knowledge=N(ref='k'))))
    rec._resolve=lambda *a:(owner,q);rec.DHIKRComparisonRequest=lambda **k:k;rec.SOURCEFREE_ASSERTION='generated'
    rec.build_empirical_field_forge_v3_handoff=lambda **k:N(first_consumer=N(knowledge=N(ref='k')),envelope=Packet({'min_branch_n':2},'env'),external_pin='pin')
    def run(**kw):
        values=tuple(kw['starting_conditions'].values());calls.append(values);return values
    rec.run_v3_sourcefree_context_path=run
    def assemble(**kw):
        v=kw['path'];n=next(c['raw_count'] for c in rows if tuple(c['output_states'])==v)
        return Packet(dict(whole_case_state='SOURCEFREE_CELL_PROPOSAL_ONLY__NO_PERSON',hypothetical_joint_configuration=[dict(candidate_state=x) for x in v],
                           original_selected_cell_n_if_disclosable=n,original_data_usable=False,world_or_actor_issuer=None,actor_state_transition=None),(kw['entrance'],v))
    rec.assemble_c6_contextual_entrance=assemble
    mastra=ModuleType('mastra');mastra.recipient=rec;fam=ModuleType('mastra.families');fam.Held=Held
    root=ModuleType('rawlsing_next');c6=ModuleType('rawlsing_next.pre553_c6_seam_contextual_entrances')
    c6.ENTRY_PARENT='parent';c6.ENTRY_NADIA='nadia';c6.HELD_WORLD_STATE='held';c6.as_nonissuing_world_conditioned_prefix=lambda **kw:N(step={'state':'held','cells':[]})
    for mod in (mastra,rec,fam,root,c6):monkeypatch.setitem(sys.modules,mod.__name__,mod)
    def read(**kw):return provisions(s,finding,cases,slice_ref='slice',entrance=kw.pop('entrance','parent'),slot='test',seed=0,**kw)
    return N(read=read,calls=calls,rec=rec,c6=c6,rows=rows,s=s)


def test_plural_reuse_and_disclosure(setup):
    e=setup;a,b=e.read();assert a.entrances==b.entrances and len(a.entrances)==1
    assert a.withheld and b.withheld and e.calls==[('0','0','0','0')]
    assert a.material.state=='FEASIBLE' and b.material.state=='BLOCKED_IN_MODEL'
    assert a.entrances[0][1].step['state']=='held'
    assert 'source_full_case_law' not in vars(a)
    c,d=e.read(withdrawn=('host',));assert c.entrances==d.entrances or c.entrances[0][0].ref==d.entrances[0][0].ref
    assert c.entrances[0][0].ref==a.entrances[0][0].ref and c.material.state=='BLOCKED_IN_MODEL'
    n,_=e.read(entrance='nadia');assert n.entrances[0][0].ref!=a.entrances[0][0].ref


def test_threshold_prefix_budget(setup):
    e=setup;assert all(x.withheld and not x.entrances for x in e.read(min_disclosure_cell_n=3)) and not e.calls
    assert all(not x.withheld and not x.entrances and x.empirical_state=='NO_OBSERVED_PREFIX' for x in e.read(prefix=('9',)))
    with pytest.raises(Held,match='budget'):e.read(budget=1)
    assert not e.calls


def test_actual_law_and_authority_guards(setup,monkeypatch):
    e=setup;old=e.rec.refine_many
    def wrong(*a,**k):
        result=old(*a,**k);result[0]['source_full_case_law']=();return result
    monkeypatch.setattr(e.rec,'refine_many',wrong)
    with pytest.raises(Held,match='differs'):e.read()
    monkeypatch.setattr(e.rec,'refine_many',old)
    assemble=e.rec.assemble_c6_contextual_entrance
    def forge(**kw):
        p=assemble(**kw);p.m['world_or_actor_issuer']='forged';return p
    monkeypatch.setattr(e.rec,'assemble_c6_contextual_entrance',forge)
    with pytest.raises(Held,match='authority'):e.read()
    monkeypatch.setattr(e.rec,'assemble_c6_contextual_entrance',assemble)
    monkeypatch.setattr(e.c6,'as_nonissuing_world_conditioned_prefix',lambda **kw:N(step={'state':'positive','cells':[]}))
    with pytest.raises(Held,match='positive world'):e.read()


def test_two_disclosed_profiles_not_one_seeded_choice(setup):
    e=setup;e.rows.append(dict(output_states=['0','0','1','0'],raw_count=2))
    a,b=e.read()
    assert len(a.entrances)==len(b.entrances)==2 and a.withheld and b.withheld
    assert set(e.calls)=={('0','0','0','0'),('0','0','1','0')}
    assert len(e.calls)==2
