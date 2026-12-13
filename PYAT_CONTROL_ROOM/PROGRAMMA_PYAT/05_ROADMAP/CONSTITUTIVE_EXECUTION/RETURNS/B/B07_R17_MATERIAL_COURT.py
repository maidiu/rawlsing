"""Actual generated retained I03→R16→R17→current SOROK material gate.
No original-source/actor authorization or native N10W claim. The material
premises are deliberately fictional and varied independently.
"""
from copy import deepcopy
from types import SimpleNamespace
from pathlib import Path
import pytest
from B07_GENERATED_FIXTURE import retained,run
from authored_world_handoff import (formation_repertoire_offers,prepare_formation_authored_history,
    verify_handoff,repertoire_source_seals)
from um_sorok_organism.types import blank_world
from um_sorok_organism.material_conjunction import (admit_authored_structural_history,evaluate_material_conjunction)
from um_sorok_organism.historical_parent_bridge import historically_conditioned_entrances

@pytest.fixture(scope='module')
def concepts(tmp_path_factory):
    out={}
    for mode in (False,'REBALANCED',True):
        cold,menu,_,_=retained.__wrapped__(tmp_path_factory.mktemp('generated'),SimpleNamespace(param=mode))
        concept,stats=run(cold,menu,diagnostics=True)
        out[mode]=concept,stats
        if mode is False:
            out['partial']=run(cold,menu,budget=1,diagnostics=True)
    return out

def select_slice(out):
    # Match the actual full position slice with a stable response motif in both worlds.
    sl=next(s for s in out['slices'] if s['inquiry']=='entitlement' and len(s['position_axes'])==2
            and [v['value'] for v in s['conditions']]==['0','0'])
    return sl,[x for x in out['offers'] if x['id'] in sl['offer_ids']]

def premises(access):
    return dict(scenario_id='B07-fictional-relief',rationale='Separate generated empirical alternatives from independently authored subsistence control.',
        positions=[] if access is None else [{'id':'pos','actor':'worker','field':'relief_access','value':access,'effective_from':0,'effective_until':1}],
        rules=[{'id':'gate','operation':'EAT','location':'home','effective_from':0,'effective_until':1,'all_of':[{'kind':'RECORDED_POSITION','field':'relief_access','equals':'admitted'}]}])

def packet(c,access):
    offers=formation_repertoire_offers(c);sl,opts=select_slice(offers)
    assert len(opts)==2
    notices=[{'id':'food_notice','public':True,'location':'home','public_terms':['eat','available'],'public_text':'Food is available here.','effective_from':0,'effective_until':20}]
    choices=[]
    for o,name,control in zip(opts,('patron','mutual-aid'),('employer','collective')):
        choices.append({'id':name,'arena':'relief provision','carrier_roles':['worker','household'],'offer_ids':[o['id']],
          'public_notice_ids':['food_notice'],'interpretation':'Fictional rival institutional practice',
          'reproduction_channels':[{'resource':'food','provider_role':'provision group','controller_role':control,'beneficiary_role':'household','cost_bearer_role':'worker','renewal_condition':'authored renewal','rule_id':'gate'}]})
    return prepare_formation_authored_history(c,formation_choices=choices,public_notices=notices,**premises(access))

def gate(p):
    assert verify_handoff(p)
    w=blank_world();w['public_notices']=deepcopy(p['evidence']['public_notices']);w['positions']['worker']='home'
    admit_authored_structural_history(w,{'worker'},p['authored_structural_history'])
    assert w['structural_history_origin']['native_structural_authority'] is False
    return w,evaluate_material_conjunction(w,'worker','home','EAT')

def test_actual_two_factor_material_conjunction(concepts):
    base,shift=concepts[False][0],concepts['REBALANCED'][0]
    expected=[{('0','0'):2,('1','1'):2},{('0','0'):1,('1','1'):3}]
    for c,counts in zip((base,shift),expected):
        o=formation_repertoire_offers(c);sl,opts=select_slice(o)
        assert {tuple(v['motif']):v['raw_count'] for v in opts}==counts
        assert all(v['raw_selected_n']==4 for v in opts)
        a,b=packet(c,'admitted'),packet(c,'excluded')
        assert a['evidence']==b['evidence'] and a['content_hash']!=b['content_hash']
        for p,decision in [(a,'PERMITTED_BY_ALL_RULES'),(b,'BLOCKED')]:
            w,result=gate(p);assert result['decision']==decision
            assert result['readset']==[p['authored_structural_history']['source_ref']]
            assert w['sites']['home']['food']==12  # gate is not settlement
            assert result['actor_explanation_not_inferred']
        for f in a['evidence']['formations']:
            assert len(f['retained_alternatives'])==2
            assert f['grade']=='EXPLICIT_FICTIONAL_FORMATION_PROPOSAL_NOT_ACTUAL_MEMBERSHIP'
        assert a['evidence']['relations'][0]['actual_membership_or_conflict']=='NOT_INFERRED'
        print('actual R17 offer counts',counts,'gate PERMITTED / BLOCKED')
    pa,pb=packet(base,'admitted'),packet(shift,'admitted')
    assert pa['fictional_choice']==pb['fictional_choice']
    assert pa['evidence']['repertoire_offers']!=pb['evidence']['repertoire_offers']
    assert gate(pa)[1]['decision']==gate(pb)[1]['decision']

def test_unknown_conflict_expiry_and_wrong_actor(concepts):
    c=concepts[False][0];p=packet(c,None);w,r=gate(p);assert r['decision']=='UNRESOLVED'
    p=packet(c,'admitted');w,r=gate(p);conflict=deepcopy(p['fictional_choice']);conflict['positions'].append(dict(conflict['positions'][0],id='contradiction',value='excluded'))
    q=prepare_formation_authored_history(c,formation_choices=p['evidence']['formation_choices'],public_notices=p['evidence']['public_notices'],**conflict)
    w,r=gate(q);assert r['decision']=='UNRESOLVED';w['clock']=2
    assert evaluate_material_conjunction(w,'worker','home','EAT')['decision']=='NO_ADDITIONAL_RULE'
    w=blank_world();before=deepcopy(w)
    with pytest.raises(ValueError,match='INVALID_POSITION'):admit_authored_structural_history(w,{'other'},p['authored_structural_history'])
    assert w==before

def test_source_scope_unknowns_and_seals(concepts):
    partial=concepts['partial'][0];o=formation_repertoire_offers(partial)
    assert o['unexamined']==[{'id':'authority','state':'UNKNOWN_NOT_SELECTED'},{'id':'property','state':'UNKNOWN_SCHEDULED'}]
    assert {s['inquiry'] for s in o['slices']}=={'entitlement'}
    c=concepts[True][0];o=formation_repertoire_offers(c)
    assert 'property' not in {s['inquiry'] for s in o['slices']}
    assert o['pooled_joint'] is None
    c=concepts[False][0];p=packet(c,'admitted');assert verify_handoff(p)
    seals=repertoire_source_seals(p);assert seals[1][2]==p
    assert seals[1][1]=='FICTIONAL_FF_REPERTOIRE_CONDITIONING_NOT_NATIVE_ISSUANCE'
    bad=deepcopy(c);bad['records'][0]['local_discovery']['records'][0]['candidates'][0]['baseline_n']+=1
    with pytest.raises(ValueError,match='sealed record'):formation_repertoire_offers(bad)
    bad=deepcopy(p);bad['authored_structural_history']['positions'][0]['value']='excluded'
    assert not verify_handoff(bad)

def test_separate_adult_reader_not_native_or_biography(concepts):
    for c in (concepts[False][0],concepts['REBALANCED'][0]):
        p=packet(c,'admitted');sl,offers=select_slice(p['evidence']['repertoire_offers']);assert len(offers)==2
        # R17 is not an adult packet. Separate explicit fictional entrance remains lawful.
        with pytest.raises(ValueError,match='NO_OBSERVED_INSTRUMENT'):historically_conditioned_entrances(p)
        supplied={'input_kind':'SUPPLIED_SURVEY_CONFIGURATION','source_ref':sl['projection_ref']['object_id'],
            'answers':{'position0':'0','position1':'0','repertoire0':offers[0]['motif'][0],'repertoire1':offers[0]['motif'][1]},
            'conditional_support':{'denominators':{'position_slice':sl['raw_selected_n']},'alternatives':deepcopy(offers)}}
        out=historically_conditioned_entrances(supplied)
        assert out['survey_conditioning_state']=='SUPPLIED_NOT_INDEPENDENTLY_QUALIFIED'
        assert out['alternative_support']==offers and out['observed_instrument_size']==4
        assert out['historical_specificity_loss']=='MISSING_HISTORICAL_BRIDGE'
        assert out['requires_authorized_PYAT_conditioning'] and out['native_PYAT_authority_not_issued_here']
        assert out['sampled_answers_not_an_adult_motive_algorithm']
    non_survey={'input_kind':'THIN_BIOGRAPHY','source_grade':'EXPLICIT_FICTIONAL_HISTORICAL_INPUT','source_ref':'fictional:B07','biographical_context':{'arena':'relief provision'}}
    assert historically_conditioned_entrances(non_survey)['survey_conditioning_state']=='NO_SURVEY_SUPPLIED'

def test_actual_current_world_resolution_material_effect(concepts):
    # Direct solo world resolution: no runtime, LLM, ledger or imposed actor belief.
    from um_sorok_organism.types import adult,Attempt
    from um_sorok_organism.world import resolve
    for c in (concepts[False][0],concepts['REBALANCED'][0]):
        for access,status,delta in [('admitted','PERFORMED',-1),('excluded','BLOCKED',0),(None,'PARTIAL',0)]:
            p=packet(c,access);w,r=gate(p);a=adult('worker','Mara');before=w['sites']['home']['food']
            outcome=resolve(w,{'worker':a},Attempt('worker','EAT'))
            assert outcome.status==status and w['sites']['home']['food']-before==delta
            assert w['clock']==1
            audit=w['material_gate_audit'][-1]['objective_rule_evaluation']
            assert audit==r and w['material_gate_audit'][-1]['not_actor_self_knowledge'] is True
            assert w['public_history'][-1]['outcome']==('ATE_SHARED_HOUSEHOLD_FOOD' if status=='PERFORMED' else 'ATTEMPT_NOT_COMPLETED')
            assert w['public_notices']==p['evidence']['public_notices']
            print('actual solo world effect:',access,status,delta,'food units')
