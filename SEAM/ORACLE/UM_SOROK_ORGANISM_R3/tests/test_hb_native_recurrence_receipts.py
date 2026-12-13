"""Synthetic native-receipt fixture, not an executed developmental life."""
import unittest
from copy import deepcopy
from um_sorok_organism.types import adult, stable_id
from um_sorok_organism.relational_metabolism import freeze_situated_coactivation
from um_sorok_organism.historical_self_organization import (
    acquire_orientation, freeze_historical_pressure_context)
from um_sorok_organism.slow_recurrence import situated_recurrence_context


def episode(actor, clock, *, reached=None, company=None, orientation=None):
    aid=actor['id'];event=f'e{clock}';ex=f'x{clock}';sign=f's{clock}'
    cues=[{'id':sign,'kind':'performed_rest','source_actor':aid,'tags':['rest'],'modality':'present'}]
    if company is not None:
        cues.append({'id':sign+'other','kind':'coactor_present','source_actor':company,
                     'tags':['other'],'modality':'present'})
    option='option'+event
    selection={'actor':aid,'status':'ACTOR_POLICY_PRACTICAL_ATTEMPT','option_id':option,
               'as_of_clock':clock-1,'selected_project_refs':[],
               'world_request':{'operation':'REST','addressed_party_ref':None,'material_object_ref':None}}
    experience={'actor':aid,'ref':ex,'clock':clock,'location':'home','own_action':'REST',
                'status':'PERFORMED','participated':True,'perceived_cues':cues,
                'own_practical_selection':selection,'felt_enactment':{'attempted_operation':'REST'}}
    path={'event':event,'experience_ref':ex,'own_action':'REST','practical_option_ref':option,
          'purpose_status':'ACTOR_POLICY_NO_ATTESTED_PROJECT_PURPOSE','selected_project_refs':[],
          'received_cue_refs':[c['id'] for c in cues],
          'lived_affect_signs_analytic_only':[{'ref':c['id'],'kind':c['kind'],'source_actor':c['source_actor'],
                                             'tags':c['tags']} for c in cues]}
    ep={'actor':aid,'event_ref':event,'experience_ref':ex,'clock':clock,'location':'home',
        'id':stable_id('personally_lived_genesis_episode',{'actor':aid,'event':event,'experience':ex}),
        'actor_felt_attempt':'REST','selection_source':'ACTOR_SITUATED_CANDIDATE_SELECTED_SOURCEFREE',
        'selected_practical_option_ref':option,'selected_project_refs':[],
        'received_sign_refs':[c['id'] for c in cues],
        'personally_perceived_sign_sources':[{'cue_ref':c['id'],'kind':c['kind'],'source_actor':c['source_actor']}
                                             for c in cues]}
    if reached is not None:
        prior={'clock':clock-1,'location':'home','recruited_form_refs':list(reached),
               'reached_inhibited_form_refs':sorted(set(actor['forms'])-set(reached)), 'currents':[]}
        if orientation is not None:
            prior['currents'].append({'kind':'HISTORICALLY_RECRUITED_PRE_CUE_PRESSURE',
                  'source_family':'NONDECLARATIVE_PRACTICE','ref':orientation,
                  'action':'REST','origin_event':'e1','polarity':'APPROACH'})
            pressure=freeze_historical_pressure_context(actor,prior,experience,event)
            if pressure is None:
                raise AssertionError('fixture failed native pressure producer')
            path['historical_pressure_context_analytic_only']=pressure
        co=freeze_situated_coactivation(actor,prior,experience,event)
        if co is None:
            raise AssertionError('fixture failed native coactivation producer')
        path['situated_coactivation_analytic_only']=co
        path['pre_event_affective_recruitment_analytic_only']=co['direct_form_refs']
    actor['evidence_paths'].append(path)
    actor['lived_genesis_episodes'].append(ep)
    actor['participation_history'].append({'actor':aid,'event_ref':event,'experience_ref':ex,
            'own_attempted_operation':'REST','own_status':'PERFORMED'})
    return experience


def fixture(company=None):
    a=adult('a','A');a['location']='home'
    a['forms']={};a['evidence_paths']=[];a['lived_genesis_episodes']=[];a['participation_history']=[]
    a['historical_orientations']=[]
    ex=episode(a,1)
    orientation=acquire_orientation(a,ex,'e1',{'kind':'ACQUIRE_HISTORICAL_ORIENTATION',
                       'operation':'REST','orientation_mode':'APPROACH'})['ref']
    episode(a,2)
    for i in (1,2):
        ident='f'+str(i)
        a['forms'][ident]={'id':ident,'actor':'a','kind':'MEDIATOR','content':'fixture acquired significance',
                           'origin':['e'+str(i)],'enables':[],'lifecycle':'ACTIVE','access':'tacit',
                           'scope':{'locations':['home']},'cues':[]}
    for clock in (4,8,13):
        episode(a,clock,reached=['f1','f2'],orientation=orientation)
    x=episode(a,14,reached=['f1'],company=company,orientation=orientation)
    return a,x


class NativeRecurrenceReceiptCourt(unittest.TestCase):
    def test_join_and_current_contrast(self):
        a,x=fixture();before=deepcopy(a)
        r,=situated_recurrence_context(a,x,'e14')
        self.assertEqual(r['sampled_prior_support_count'],3)
        self.assertFalse(r['current_matches'])
        self.assertEqual({s['family'] for s in r['recurring_configuration']},{'COACTIVATION','PRESSURE'})
        self.assertEqual(a,before)
        self.assertEqual(situated_recurrence_context(a,x,'e14'),[r])

    def test_native_source_cuts_and_scope(self):
        a,x=fixture()
        for cut in ('origin','pressure','coactivation','participation','duplicate','company','blocked'):
            b=deepcopy(a);y=deepcopy(x)
            if cut=='origin':b['evidence_paths'].pop(0)
            if cut=='pressure':b['historical_orientations']=[]
            if cut=='coactivation':b['evidence_paths'][3]['situated_coactivation_analytic_only']['id']='forged'
            if cut=='participation':b['participation_history'][3]['own_status']='BLOCKED'
            if cut=='duplicate':b['evidence_paths'].insert(3,deepcopy(b['evidence_paths'][3]))
            if cut=='company':b['lived_genesis_episodes'][-1]['personally_perceived_sign_sources']=[]
            if cut=='blocked':y['status']='BLOCKED'
            self.assertEqual(situated_recurrence_context(b,y,'e14'),[],cut)
        b,y=fixture('other')
        self.assertEqual(situated_recurrence_context(b,y,'e14'),[])

if __name__=='__main__':unittest.main()
