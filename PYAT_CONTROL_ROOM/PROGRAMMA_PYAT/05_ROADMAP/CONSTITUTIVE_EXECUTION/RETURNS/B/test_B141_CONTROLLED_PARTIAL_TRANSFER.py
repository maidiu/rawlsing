"""Controlled owner court: actual transfer code, no retained Study or z3."""
from dataclasses import replace
from fractions import Fraction as F
import pytest
import B141_PARTIAL_CONTEXT_TRANSFER as transfer
from B85_RETAINED_CONTEXT_TRANSFER import Correspondence
from B125_SEMANTIC_ORIGINATION import compile_rivals, digest
from B126_SEMANTIC_CONTINUATION import _validate_history, _reopen
from B129_SEMANTIC_TRANSPORT import _assess
from mastra.families import Held


class ControlledStudy:
    def __init__(self, name, domains, panels, rows=()):
        self.basis_ref = name
        self.calls = 0
        self.cut = dict(cut=name+'-cut', basis=name+'-basis', domains=domains,
            pins=tuple((p,name+''.join(p)) for p in panels),
            meanings={a:'meaning-'+a for a in domains})
        self.rows = rows

    def _roles(self, roles):
        if len(roles)!=len(set(roles)) or not set(roles)<=set(self.cut['domains']):
            raise Held('unbound roles')

    def _scientific_panel(self, panel):
        if tuple(panel) not in [p[0] for p in self.cut['pins']]:
            raise Held('missing panel')
        return (self.basis_ref, tuple(panel)), self.rows


def source_history(s):
    g = dict(id='source-ground',scope=['X','Y'])
    def rival(name,cells):
        return dict(name=name,account='different relation '+name,grounds=[g['id']],unmeasured=['material mechanism'],
            claims=[dict(event=dict(axes=['X','Y'],cells=cells),given=dict(axes=[],cells=[[]]),lo='1',hi='1',min_n=1)])
    p = compile_rivals(dict(reason='test',rivals=[rival('concordant',[['a','c'],['b','d']]),
        rival('opposed',[['a','d'],['b','c']])]),s.cut['domains'],[g])
    r=dict(parent=None,basis=digest(s.cut['basis']),meanings=s.cut['meanings'],
        source_pin_ids=[digest(x) for x in s.cut['pins']],active=p['rivals'],active_signals=[g],
        model_receipt={'status':'controlled source callback'})
    return [dict(r,id=digest(r))]


@pytest.fixture
def inputs(monkeypatch):
    import mastra.inquiry as inquiry
    monkeypatch.setattr(inquiry,'Study',ControlledStudy)
    monkeypatch.setattr(transfer,'read_cut',lambda s:s.cut)
    def originate(s,**options):
        assert options==dict(budget=0,bridge_budget=0,higher_budget=0)
        return dict(cut=s.cut['cut'],signals=[],cursors={})
    monkeypatch.setattr(transfer,'originate',originate)
    source=ControlledStudy('source',{'X':('a','b'),'Y':('c','d')},[('X','Y')],((('a','c'),2),(('b','d'),2)))
    target=ControlledStudy('target',{'A':('u','v'),'B':('r','s')},[('A',),('B',)])
    corr=Correspondence(source._scientific_panel(('X','Y'))[0],transfer.target_pin(target),
        (('X','A',(('u','a'),('v','b'))),('Y','B',(('r','c'),('s','d')))), 'explicit generated premise')
    history=source_history(source)
    def adjudicate(s,rivals,**options):
        assert s is target
        # Independent finite integer-law oracle: both retained margins are
        # (2,2), so the diagonal cell can be 0, 1, or 2. Do not call this z3.
        laws=[{('u','r'):k,('u','s'):2-k,('v','r'):2-k,('v','s'):k} for k in range(3)]
        outcomes=[_assess(law,rivals,('A','B'),4) for law in laws]
        assert [r['status'] for r in outcomes[0]['rivals']]==['PREDICTION_CONTRADICTED','PREDICTION_SURVIVES']
        assert [r['status'] for r in outcomes[-1]['rivals']]==['PREDICTION_SURVIVES','PREDICTION_CONTRADICTED']
        return dict(cut=s.cut['cut'],grade='COMPATIBLE_FINITE_LAW_NOT_OBSERVATION',focus=['A','B'],
            rivals=[dict(id=r['id'],status='UNRESOLVED_COMPATIBLE_LAWS',claims=[dict(status='UNRESOLVED_COMPATIBLE_LAWS')]) for r in rivals],
            nomination=['A','B'],request=['A','B'] if ('A','B') in options['authorized_offers'] else None)
    monkeypatch.setattr(transfer,'adjudicate',adjudicate)
    return source,target,corr,history


def begin(inputs,**options):
    s,t,c,h=inputs
    return transfer.begin(s,('X','Y'),h,t,c,roles=('X','Y'),**options)


def test_partial_target_reopens_without_foreign_joint(inputs):
    s,t,c,h=inputs
    root=begin(inputs,authorized_offers=(('A','B'),))
    assert root['parent'] is None and root['basis']==digest(t.cut['basis'])
    assert root['assessment']['grade']=='COMPATIBLE_FINITE_LAW_NOT_OBSERVATION'
    assert root['assessment']['request']==['A','B'] and root['inquiry_selection']['kind']=='ACTIVE'
    assert 'observed_n' not in root['assessment'] and 'observed_pin' not in root['assessment']
    assert root['model_receipt'] is None and root['contextual_transfer']['source_model_receipt']==h[-1]['model_receipt']
    assert root['contextual_transfer']['source_assessment']['observed_n']==4
    assert [r['status'] for r in root['contextual_transfer']['source_assessment']['rivals']]==['PREDICTION_SURVIVES','PREDICTION_CONTRADICTED']
    assert root['active'][0]['claims'][0]['event']['cells']==[['u','r'],['v','s']]
    assert root['active'][0]['id']!=h[-1]['active'][0]['id']
    assert _validate_history([root])==root['id'] and _reopen(t,root,t.cut)[0]==root['active']
    assert t.calls==s.calls==0


def test_no_offer_does_not_authorize_nomination(inputs):
    root=begin(inputs)
    assert root['assessment']['nomination']==['A','B'] and root['assessment']['request'] is None
    assert root['inquiry_selection']==dict(kind='NONE',request=None)


@pytest.mark.parametrize('fault',['source_pin','target_pin','same_basis','same_handle','bad_history','bad_map','full_target'])
def test_refuse_changed_or_inapplicable_transfer(inputs,fault):
    s,t,c,h=inputs
    if fault=='source_pin':c=replace(c,source_pin=('wrong',))
    if fault=='target_pin':t.cut['cut']='new-target-cut'
    if fault=='same_basis':t.cut['basis']=s.cut['basis'];c=replace(c,target_pin=transfer.target_pin(t))
    if fault=='same_handle':t=s
    if fault=='bad_history':h[0]['active'][0]['account']='forged'
    if fault=='bad_map':c=replace(c,roles=(('X','A',(('u','a'),)),c.roles[1]))
    if fault=='full_target':
        t.cut['pins']+=((('A','B'),'full'),);c=replace(c,target_pin=transfer.target_pin(t))
    with pytest.raises(Held):begin((s,t,c,h))
    assert s.calls==t.calls==0


@pytest.mark.parametrize('fault',['observed_grade','observed_count','observed_pin','changed_source','changed_target','changed_calls'])
def test_refuse_bad_owner_output_or_changed_exit(inputs,monkeypatch,fault):
    s,t,c,h=inputs;original=transfer.adjudicate
    def faulty(target,rivals,**options):
        a=original(target,rivals,**options)
        if fault=='observed_grade':a['grade']='OBSERVED_FULL_CASE_DESCRIPTIVE_ONLY'
        if fault=='observed_count':a['observed_n']=4
        if fault=='observed_pin':a['observed_pin']='forged'
        if fault=='changed_source':s.cut=dict(s.cut,cut='new-source-cut')
        if fault=='changed_target':t.cut=dict(t.cut,cut='new-target-cut')
        if fault=='changed_calls':t.calls+=1
        return a
    monkeypatch.setattr(transfer,'adjudicate',faulty)
    with pytest.raises(Held):begin(inputs)
