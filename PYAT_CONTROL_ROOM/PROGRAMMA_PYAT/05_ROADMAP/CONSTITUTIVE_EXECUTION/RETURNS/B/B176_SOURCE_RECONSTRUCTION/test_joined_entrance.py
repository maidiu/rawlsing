"""Actual Field/participation with controlled retained/recipient/C6 boundary.
This does not claim actual incumbent retained acquisition or C6 execution.
"""
from dataclasses import dataclass, replace
from fractions import Fraction as F
from pathlib import Path
from types import ModuleType, SimpleNamespace as N
import json,sys,pytest
from mastra.field import Field,Activity,Record
from mastra.families import Basis,Bound,match,Held
from mastra.participation import Correspondence,Participation,reach
from C26_INTERPENETRATION import Binding,Conjunction
from exposure import Exposure
from joined_entrance import prepare,read


class Study:
    calls=0
    positions=('G','L')
    domains={'G':('0',),'L':('0',),'A':('0','1'),'Y':('0','1'),'B':('0','1')}
    refs={k:'generated '+k for k in domains}
    meanings={k:'explicit reading '+k for k in domains}
    basis=Basis('generated','period','raw','fixture',('four',4))
    mode='open'
    def _roles(self,axes):
        assert axes and len(set(axes))==len(axes) and set(axes)<=self.domains.keys()
    def evidence(self):
        b=self.basis
        laws=[Bound(b,'four-axis generated cell',match(G='0',L='0',A=v,Y=v),F(1,2),F(1,2)) for v in '01']
        laws.extend(Bound(b,'B margin',match(B=v),F(1,2),F(1,2)) for v in '01')
        if self.mode!='open':
            laws.extend(Bound(b,'independent AB measurement',match(A=v,B=v if self.mode=='aligned' else str(1-int(v))),F(1,2),F(1,2)) for v in '01')
        return b,self.domains,tuple(laws)


def inputs():
    s=Study()
    work=Field('work','one',2,{'hour':1,'credential':0},(
        Activity('school',0,('p','teacher'),'school',yields={'credential':1},excludes=('workshop','visit')),
        Activity('workshop',0,('p','teacher'),'workshop',yields={'credential':1}),
        Activity('renew',1,('office',),'renew',requires={'credential':1}),
        Activity('visit',2,('p','office'),'visit',uses={'hour':1},veto=('office',)),
    ),committed=('renew',))
    care=Field('care','one',2,{'time':1,'standing':0},(
        Activity('course',0,('person','tutor'),'course',yields={'standing':1},excludes=('training',)),
        Activity('training',0,('person','tutor'),'training',yields={'standing':1}),
        Activity('appointment',2,('person','center'),'appointment',uses={'time':1},veto=('manager',)),
        Activity('care',2,('person','house'),'care',uses={'time':1}),
    ))
    x=Binding(work.scope,(('hour','hour'),('credential','credential')),
              tuple((k,k) for k in work.rules),(('p','p'),('teacher','teacher'),('office','host')),(),'work identity')
    y=Binding(care.scope,(('time','hour'),('standing','standing')),
              (('course','school'),('training','workshop'),('appointment','visit'),('care','care')),
              (('person','p'),('tutor','teacher'),('center','host'),('manager','manager'),('house','house')),(),'care identity')
    premise=Conjunction('joint','one',2,(x,y),'one hour, person and actual appointment')
    r,t=Record(work.scope,0,(),'work partial record'),Record(care.scope,0,(),'care partial record')
    a=Exposure(work.scope,'instruction','p',(('school',),('workshop',)),'work meaning')
    b=Exposure(care.scope,'instruction','person',(('course',),('training',)),'care meaning')
    def model(f,act,role,axis):
        return Correspondence(s.basis,f.scope,((axis,s.refs[axis],s.meanings[axis]),),
                    (Participation(act,role,match(**{axis:'1'}),'local condition'),),'model')
    m,n=model(work,'visit','p','A'),model(care,'appointment','person','B')
    return s,(work,care),premise,((r,(a,)),(t,(b,))),(m,n),(premise,x,y,r,t,a,b,m,n)


@dataclass(frozen=True)
class Situated:
    role:str;history_scope:tuple;source_query:str;crosswalk:str;position:tuple;activities:tuple


class Packet:
    def __init__(self,m,ref):self.m=m;self.ref=ref
    def material(self):return self.m


@pytest.fixture
def court(monkeypatch):
    s,fields,premise,histories,models,admitted=inputs()
    p=prepare(s,fields,premise,histories,models,admitted=admitted)
    h=p.history;approved=(h.record,*h.exposures,p.correspondence)
    request=Situated('p',h.field.scope,'q','explicit common recipient',('0','0'),('visit',))
    assert h.field.options(('visit','care')).state=='BLOCKED_IN_MODEL'
    assert len(h.field.rules)==5 and h.plan.material==p.participation_plan.material
    calls={'refine':0,'build':0,'assembly':0}
    rows=[dict(output_states=['0','0',v,v],raw_count=2) for v in '01']
    finding=N(receipt=Packet({'complete_output_cells':rows},'joint'))
    rec=ModuleType('mastra.recipient');rec.Situated=Situated;rec.Held=Held
    rec.canonical_json=lambda x:json.dumps(x,sort_keys=True,separators=(',',':'))
    def refine(study,f,world,req,*,slice_ref,prefix,proposed,withdrawn):
        calls['refine']+=1
        selected=[(tuple(c['output_states'][2+len(prefix):]),c['raw_count']) for c in rows if tuple(c['output_states'][:2+len(prefix)])==req.position+prefix]
        n=sum(k for _,k in selected)
        return dict(request=req,source='source',base=slice_ref,prefix=prefix,selection=None,route_probability=None,
            source_full_case_law=tuple((v,F(k,n)) for v,k in selected),material=world.options(req.activities,withdrawn=withdrawn),
            empirical_state='CONDITIONAL_SOURCE_SUPPORT' if n else 'NO_OBSERVED_PREFIX')
    rec.refine=refine
    owner=N(read_s04=lambda *a,**k:N(first_consumer=N(execution='e',knowledge=N(ref='k'))))
    rec._resolve=lambda *a:(owner,N(ref='q',target_refs=tuple('GLAY')))
    # Exact A24 owner proposal uses the controlled empirical refine and real material Field.options.
    exec(Path(__file__).with_name('refine_many.py').read_text(),rec.__dict__)
    rec.DHIKRComparisonRequest=lambda **k:k;rec.SOURCEFREE_ASSERTION='generated'
    def build(**kw):
        calls['build']+=1
        return N(first_consumer=N(knowledge=N(ref='k')),envelope=Packet({'min_branch_n':2},'env'),external_pin='pin')
    rec.build_empirical_field_forge_v3_handoff=build
    rec.run_v3_sourcefree_context_path=lambda **kw:tuple(kw['starting_conditions'].values())
    def assemble(**kw):
        calls['assembly']+=1;v=kw['path'];n=next(c['raw_count'] for c in rows if tuple(c['output_states'])==v)
        return Packet(dict(entrance=kw['entrance'],scenario_slot_not_actor_id=kw['slot'].strip(),
                    min_disclosure_cell_n=kw['min_disclosure_cell_n'],conditioned_raw_n_if_disclosable=n,
                    source_states_conditioning=[dict(axis=i,exact_state=x) for i,x in enumerate(v)],
                    whole_case_state='SOURCEFREE_CELL_PROPOSAL_ONLY__NO_PERSON',hypothetical_joint_configuration=[dict(candidate_state=x) for x in v],
                    original_selected_cell_n_if_disclosable=n,original_data_usable=False,world_or_actor_issuer=None,actor_state_transition=None),(kw['entrance'],v))
    rec.assemble_c6_contextual_entrance=assemble
    raw=ModuleType('rawlsing_next');c6=ModuleType('rawlsing_next.pre553_c6_seam_contextual_entrances')
    c6.ENTRY_PARENT='parent';c6.ENTRY_NADIA='nadia';c6.HELD_WORLD_STATE='held';c6.as_nonissuing_world_conditioned_prefix=lambda **kw:N(step={'state':'held','cells':[]})
    import mastra
    monkeypatch.setattr(mastra,'recipient',rec,raising=False)
    for mod in (rec,raw,c6):monkeypatch.setitem(sys.modules,mod.__name__,mod)
    # The alternate backend uses exact finite owner excerpts, not identify.
    # In the no-event-query path the actual D08 reader's identify is never invoked.
    import mastra.families as fam
    monkeypatch.setattr(fam,'identify',lambda *a,**kw:pytest.fail('unexpected event optimization'),raising=False)
    def deliver(**kw):
        return read(s,finding,p,request,admitted=kw.pop('admitted',approved),slice_ref='slice',
                    entrance=kw.pop('entrance','parent'),slot='test',seed=0,offers=('AB',),**kw)
    return N(study=s,prepared=p,read=deliver,rec=rec,calls=calls,approved=approved,request=request,fields=fields,models=models)


def status(out):
    return {tuple(sorted(a.prefix.occurred)):(a.provision.material.state,a.staffing_grade) for a in out.entrance.alternatives}


def packets(out):
    return {a.scope:tuple(p.ref for p,_ in a.provision.entrances) for a in out.entrance.alternatives}


def test_actual_joined_fields_reach_and_separate_c6_delivery(court):
    c=court;s=c.study
    for f,m,act in zip(c.fields,c.models,('visit','appointment')):
        assert reach(s,f,m,{'local':((act,),)},minimum=1).conclusion=='ALL_COHORTS'
    open_=c.read()
    assert status(open_)=={('school',):('BLOCKED_IN_MODEL','IMPOSSIBLE'),('workshop',):('FEASIBLE','DEPENDS_ON_COHORT')}
    assert c.calls=={'refine':1,'build':1,'assembly':2}
    assert all(a.exposure==('0:instruction','1:instruction') for a in open_.entrance.alternatives)
    assert len(open_.research)==2 and not hasattr(open_.entrance,'research')
    assert all(not hasattr(a,'reach') and len(a.provision.entrances)==2 for a in open_.entrance.alternatives)
    witness=next(w.reach for w in open_.research if w.reach.conclusion=='DEPENDS_ON_COHORT')
    assert witness.packages==((('A','B'),),) and witness.possible[2]=={'p':('1','1')}
    # Independent material and empirical interventions: same entrance cells.
    closed=c.read(withdrawn=('manager',))
    assert all(v==('BLOCKED_IN_MODEL','IMPOSSIBLE') for v in status(closed).values())
    assert packets(closed)==packets(open_)
    s.mode='aligned';positive=c.read()
    assert status(positive)[('workshop',)]==('FEASIBLE','ALL_COHORTS')
    s.mode='opposed';negative=c.read()
    assert status(negative)[('workshop',)]==('FEASIBLE','IMPOSSIBLE')
    assert packets(positive)==packets(negative)==packets(open_) and s.calls==0
    print('actual joined:',status(open_),status(positive),status(negative))


def test_admission_disclosure_and_entrance_binding(court,monkeypatch):
    c=court
    with pytest.raises(Held,match='external admission'):
        c.read(admitted=c.approved[:-1])
    assert c.calls=={'refine':0,'build':0,'assembly':0}
    out=c.read(min_disclosure_cell_n=3)
    assert c.calls=={'refine':1,'build':0,'assembly':0}
    assert all(a.provision.withheld and not a.provision.entrances for a in out.entrance.alternatives)
    with pytest.raises(Held,match='packet budget'):
        c.read(packet_budget=1)
    original=c.rec.assemble_c6_contextual_entrance
    def bad(**kw):
        packet=original(**kw);packet.m['entrance']='wrong';return packet
    monkeypatch.setattr(c.rec,'assemble_c6_contextual_entrance',bad)
    with pytest.raises(Held,match='entrance or conditioning'):
        c.read(entrance='nadia')
