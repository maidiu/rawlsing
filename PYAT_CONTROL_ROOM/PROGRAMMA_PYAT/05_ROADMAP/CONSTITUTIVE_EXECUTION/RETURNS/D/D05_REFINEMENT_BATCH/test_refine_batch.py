"""Controlled owner-boundary tests; no claim of actual MASTRA solver execution."""
from dataclasses import dataclass
from fractions import Fraction as F
from types import SimpleNamespace as NS
from pathlib import Path
import json
import pytest

class Held(RuntimeError): pass

@pytest.fixture
def env():
    calls={'resolve':0,'workspace':0,'projection':0,'options':0}
    q=NS(ref='question',target_refs=('p','v','w'))
    s=NS(positions=('p',),changed=False)
    finding=NS(question=NS(axes=('p','v','w')))
    class Workspace:
        def query_by_refs(self, out, given):
            calls['projection']+=1
            if given['p'] != '0': ref='other-slice'
            elif 'v' in given: ref='prefix-answer'
            else: ref='slice'
            cells=[{'output_states':['0','0'] if len(out)==2 else ['0'],'raw_count':2},
                   {'output_states':['1','1'] if len(out)==2 else ['1'],'raw_count':0}]
            state='NO_SUPPORT' if given.get('v')=='9' else 'OBSERVED_FULL_CASE_SUPPORT'
            return NS(ref=ref,material=lambda:dict(state=state,complete_output_cells=cells,raw_selected_full_case_n=2))
    class Owner:
        def joint_workspace(self, ref):
            calls['workspace']+=1
            assert ref==q.ref
            return Workspace()
    owner=Owner()
    def resolve(study, f):
        calls['resolve']+=1
        assert f is finding and study is s
        if study.changed: raise Held('changed empirical owner')
        return owner,q
    @dataclass(frozen=True)
    class Request:
        history_scope:tuple; position:tuple=('0',); source_query:str='question'; role:str='parent'; crosswalk:str='generated'; activities:tuple=('visit',)
    class Field:
        def __init__(self, label, state='FEASIBLE', change=False, forged=False):
            self.scope=('site','edition',label);self.state=state;self.change=change;self.forged=forged
        def options(self, acts, *, withdrawn):
            calls['options']+=1
            assert acts==('visit',)
            if self.change: s.changed=True
            return NS(scope=('forged',) if self.forged else self.scope,state='BLOCKED_IN_MODEL' if withdrawn else self.state)
    ns=dict(_resolve=resolve,exact_ref=lambda x:x,canonical_json=lambda x:json.dumps(x,sort_keys=True,separators=(',',':')),Held=Held,F=F)
    exec(compile(Path(__file__).with_name('refine_block.py').read_text(),'refine_block.py','exec'),ns)
    return NS(calls=calls,s=s,finding=finding,Request=Request,Field=Field,refine=ns['refine'],many=ns['refine_many'])

def cases(e,n=2):
    return tuple((f,e.Request(f.scope)) for f in [e.Field(str(i),'FEASIBLE' if i%2==0 else 'BLOCKED_IN_MODEL') for i in range(n)])

def read(e,c,**kw):
    return e.many(e.s,e.finding,c,slice_ref='slice',**kw)

def test_batch_preserves_material_and_empirical(env):
    e=env;c=cases(e,8)
    out=read(e,c,proposed=('0','0'))
    assert e.calls==dict(resolve=2,workspace=1,projection=2,options=8)
    assert sum(a['usable_in_model'] for a in out)==4
    assert all(a['source_full_case_law']==((('0','0'),F(1)),) for a in out)
    assert all(a['selection'] is a['route_probability'] is None for a in out)
    assert [a['material'].scope for a in out]==[f.scope for f,r in c]
    for k in e.calls:e.calls[k]=0
    single=tuple(e.refine(e.s,e.finding,f,r,slice_ref='slice',proposed=('0','0')) for f,r in c)
    assert out==single
    assert e.calls==dict(resolve=16,workspace=8,projection=16,options=8)

def test_matched_interventions(env):
    e=env;c=cases(e)
    a=read(e,c,proposed=('0','0'));b=read(e,c,proposed=('0','0'),withdrawn=('host',));d=read(e,c,proposed=('1','1'))
    assert [x['empirical_state'] for x in a+b]==['OBSERVED']*4
    assert [x['empirical_state'] for x in d]==['OBSERVED_ZERO']*2
    assert [x['material'] for x in a]==[x['material'] for x in d]
    assert not any(x['usable_in_model'] for x in b+d)
    assert read(e,c,prefix=('9',))[0]['empirical_state']=='NO_OBSERVED_PREFIX'
    assert read(e,c,proposed=('9','9'))[0]['empirical_state']=='OUTSIDE_RESPONSE_DOMAIN'

def test_validate_before_material_and_refuse_wrong_slice(env):
    e=env;c=cases(e);f,r=c[1]
    with pytest.raises(Held,match='scope'):
        read(e,(c[0],(f,e.Request(('wrong',)))))
    assert e.calls['options']==0
    with pytest.raises(Held,match='slice'):
        read(e,(c[0],(f,e.Request(f.scope,position=('1',)))))
    assert e.calls['options']==0

def test_refuse_changed_owner_or_material_scope(env):
    e=env;f=e.Field('change',change=True)
    with pytest.raises(Held,match='changed empirical owner'):
        read(e,((f,e.Request(f.scope)),))
    e.s.changed=False;f=e.Field('forged',forged=True)
    with pytest.raises(Held,match='material result changed scope'):
        read(e,((f,e.Request(f.scope)),))

def test_empty_and_invalid_prefix(env):
    e=env;assert read(e,())==()
    assert not any(e.calls.values())
    with pytest.raises(ValueError,match='invalid prefix'):
        read(e,cases(e),prefix=['0'])
