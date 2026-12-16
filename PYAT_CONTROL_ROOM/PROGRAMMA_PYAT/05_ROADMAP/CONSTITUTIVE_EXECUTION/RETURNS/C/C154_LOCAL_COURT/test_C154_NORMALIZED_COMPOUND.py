"""Exact owner compiler, B142 incidence, and C143 physical recipient projection."""
from copy import deepcopy
from dataclasses import replace
from types import SimpleNamespace as N
import json
import pytest
import C117_COMPOUND_FORMATION_INQUIRY as m
import C143_SCREENED_FORMATION_RECIPIENT as recipient
from B142_FORMATION_ASSOCIATIONS import Association,compile_relation
from C67_MATERIAL_DISCOVERY import DiscoveryHold
from mastra.families import Held
from test_C143_SCREENED_FORMATION_RECIPIENT import fixture
from test_C150_CONTEXT_PROMPT import prompt_args


def menu(monkeypatch):
    monkeypatch.setattr(m,'episode_id',lambda e:e.id)
    def edit(amount):
        return dict(account='controlled physical alternative',carry=[],retire=[],
                    additions=[dict(key='labor',yields={'voucher':amount})],new_resources=[],
                    claims={},trigger={},relations=[],lineage=[])
    science=dict(rivals=[dict(name='first',id='R1'),dict(name='second',id='R2')])
    packet=dict(formations=[dict(name='F1',edit=edit(1)),dict(name='F2',edit=edit(2))],
                associations=[dict(rival_id=r,formation_name=f,rationale='independent '+r+f)
                              for r,f in (('R1','F1'),('R2','F1'),('R1','F2'))])
    return N(id='parent'),packet,science


def test_independent_formation_menu_and_exact_scoped_edges(monkeypatch):
    parent,packet,science=menu(monkeypatch)
    triples,forms,edges=m._compile_formations(parent,packet,science,normalized=True,frozen=True)
    assert not triples and len(forms)==2 and len(edges)==3 and all(not x.warrant for x in edges)
    assert all(not p.warrant for _,p in forms)
    j=m.JointProposal('parent','cut','science','discovery',(),normalized=True,formations=forms,associations=edges)
    assert m._formation_rows(j)==forms
    accepted=tuple(m.ScopedAssociation(j,replace(e,warrant='independent grant')) for e in edges)
    proposals=tuple(replace(p,warrant='material premise') for _,p in forms)
    relation=m._relation(j,science,proposals,accepted,accepted)
    mids=tuple(m.key(p.packet) for p in proposals)
    assert relation.material_ids==mids and len(relation.edges)==3
    assert relation.unsearched==(('R2',mids[1]),) and not relation.unadmitted
    revoked=m._relation(j,science,proposals,accepted,accepted[1:])
    assert revoked.material_ids==mids and revoked.unadmitted==(('R1',mids[0]),)
    assert len(revoked.edges)==2
    foreign=replace(j,empirical_cut='different')
    with pytest.raises(DiscoveryHold):m._relation(foreign,science,proposals,accepted,accepted)
    class Foreign:
        def __eq__(self,other):raise AssertionError('unrelated receipt equality consulted')
    assert not m._relation(j,science,proposals,accepted,(Foreign(),)).edges
    # Same exact formation packets in the legacy bijective adapter.
    legacy=dict(formations=[dict(row,name=r['name']) for row,r in zip(packet['formations'],science['rivals'])])
    legacy_rows,_,_=m._compile_formations(parent,legacy,science,normalized=False,frozen=True)
    assert tuple(p.packet for _,_,p in legacy_rows)==tuple(p.packet for p in proposals)
    bad=deepcopy(packet);bad['formations'][1]['edit']=deepcopy(bad['formations'][0]['edit'])
    bad['formations'][1]['edit']['account']='mere relabeling'
    with pytest.raises(DiscoveryHold):m._compile_formations(parent,bad,science,normalized=True,frozen=True)
    bad=deepcopy(packet);bad['associations'].append(bad['associations'][0])
    with pytest.raises(Held):m._compile_formations(parent,bad,science,normalized=True,frozen=True)


def test_fresh_rival_names_resolve_only_to_compiled_ids(monkeypatch):
    parent,packet,science=menu(monkeypatch)
    frozen=m._compile_formations(parent,packet,science,normalized=True,frozen=True)
    names={'R1':'first','R2':'second'}
    packet['associations']=[dict(rival_name=names[e['rival_id']],formation_name=e['formation_name'],rationale=e['rationale'])
                            for e in packet['associations']]
    assert m._compile_formations(parent,packet,science,normalized=True,frozen=False)==frozen
    packet['associations'][0]['rival_name']=[]
    with pytest.raises(DiscoveryHold):m._compile_formations(parent,packet,science,normalized=True,frozen=False)
    args=list(prompt_args());args[-2]=None;args[-1]=None
    p,_=m._prompt(*args,None,normalized=True)
    contract=json.loads(p)['output_contract']
    assert 'independently compiled' in contract['empirical'] and 'rival_name' in contract['associations']
    assert 'one material edit per rival name' not in contract['empirical']


def normalized_screen(monkeypatch,pairs):
    req,s,l=fixture(monkeypatch)
    s.formations=tuple({k:v for k,v in r.items() if k not in ('empirical_id','empirical','joint')}
                       for r in s.rivals)
    s.rivals=()
    science={'R1':dict(id='R1',status='PREDICTION_SURVIVES'),
             'R2':dict(id='R2',status='PREDICTION_CONTRADICTED')}
    s.empirical=dict(rivals=list(science.values()))
    offers=tuple(Association(r,f,'independent '+r+f) for r,f in pairs)
    grants=tuple(replace(e,warrant='independent premise') for e in offers)
    s.relation=compile_relation(tuple(science),('p','q'),offers,grants,admitted=grants)
    s.accounts=m._account_reports(s.relation,s.formations,science)
    return req,s,l,science,offers,grants


def test_one_physical_episode_multiple_accounts_and_revocation(monkeypatch):
    req,s,l,science,offers,grants=normalized_screen(monkeypatch,(('R1','p'),('R2','p'),('R1','q')))
    out=recipient._associate(req,s,l)
    a,b,c=out.episodes
    assert len(out.episodes)==3 and len(a.accounts)==len(b.accounts)==2 and len(c.accounts)==1
    assert a.profile_witnesses==((0,(0,)),) and b.profile_witnesses==()
    assert [x[1:] for x in a.accounts]==[
        ('PREDICTION_SURVIVES','COMPOUND_ACCOUNT_NOT_ESTABLISHED'),
        ('PREDICTION_CONTRADICTED','COMPOUND_ACCOUNT_CONTRADICTED')]
    assert c.unsearched_rivals==('R2',)
    assert b.independent_material_evaluation[0]=='CONTRADICTED'
    def physical(o):
        return tuple((v.episode,v.proposal_id,v.profile_witnesses,v.independent_material_evaluation,v.material_history)
                     for v in o.episodes)
    s.relation=compile_relation(tuple(science),('p','q'),offers,grants,admitted=grants[1:])
    s.accounts=m._account_reports(s.relation,s.formations,science)
    revoked=recipient._associate(req,s,l)
    assert physical(revoked)==physical(out) and revoked.episodes[0].unadmitted_rivals==('R1',)
    assert revoked.episodes[0].accounts==(a.accounts[1],)
    # Independent material challenge changes only the F2 conjunction; the
    # actual scientific assessment and F1 report remain identical.
    changed=tuple(dict(f,material='MATERIAL_PREDICTION_CONTRADICTED') if f['material_id']=='q' else f
                  for f in s.formations)
    accounts=m._account_reports(s.relation,changed,science)
    assert accounts[0]['joint']=='COMPOUND_ACCOUNT_CONTRADICTED'
    assert all(x['empirical']==science[x['empirical_id']] for x in accounts)
    assert next(x for x in accounts if x['material_id']=='p')==next(x for x in s.accounts if x['material_id']=='p')


def test_legacy_bijective_adapter_and_bad_account_census(monkeypatch):
    req,s,l,science,offers,grants=normalized_screen(monkeypatch,(('R1','p'),('R2','q')))
    out=recipient._associate(req,s,l)
    s.rivals=tuple(dict(f,empirical_id=a['empirical_id'],empirical=a['empirical'],joint=a['joint'])
                   for f,a in zip(s.formations,s.accounts))
    saved=(s.relation,s.formations,s.accounts)
    s.relation=None;s.formations=();s.accounts=()
    legacy=recipient._associate(req,s,l)
    for a,b in zip(out.episodes,legacy.episodes):
        assert a.profile_witnesses==b.profile_witnesses and a.material_history==b.material_history
        edge,emp,joint=a.accounts[0]
        assert (edge.rival_id,emp,joint)==(b.rival_id,b.empirical_status,b.compound_status)
    s.relation,s.formations,s.accounts=saved;s.rivals=()
    s.accounts=(dict(s.accounts[0],joint='forged'),*s.accounts[1:])
    with pytest.raises(DiscoveryHold):recipient._associate(req,s,l)
    s.accounts=saved[2];s.relation=replace(s.relation,unsearched=())
    with pytest.raises(DiscoveryHold):recipient._associate(req,s,l)
