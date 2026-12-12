"""HB XXIX: one place, different personally sensed social fields.

Source-shaped receipts exercise native owners without an actual runtime.
"""
import unittest
from copy import deepcopy
from types import SimpleNamespace
from um_sorok_organism.types import stable_id
from um_sorok_organism.historical_self_organization import (
    freeze_historical_pressure_context,possible_cross_context_self_organizations,
    acquire_operative_self,project_qualified_self_model,pre_cue_pressures,
    _received_pressure_social_field)

BODY={k:.8 for k in ('nutrition','rest','comfort','pain','arousal','motor',
    'sensor','language','illness','regulation')}
BODY.update(pain=0,illness=0)

def actor():
    return {'id':'a','body':deepcopy(BODY),'historical_orientations':[],
        'evidence_paths':[],'lived_genesis_episodes':[],'participation_history':[],
        'self_model':{'operative':[]}}

def visit(a,i,company,location='home',origin=False):
    event='event'+str(i);ex='ex'+str(i);option='opt'+str(i)
    signs=[{'id':'rest'+str(i),'kind':'performed_rest','source_actor':'a'}]
    signs += [{'id':'presence-'+b+'-'+str(i),'kind':'coactor_present','source_actor':b}
              for b in company]
    refs=[c['id'] for c in signs]
    e={'actor':'a','ref':ex,'clock':i,'location':location,'own_action':'REST',
       'status':'PERFORMED','participated':True,'perceived_cues':signs,
       'own_practical_selection':{'actor':'a','status':'ACTOR_POLICY_PRACTICAL_ATTEMPT',
           'option_id':option,'as_of_clock':i-1,'world_request':{'operation':'REST'}}}
    path={'event':event,'experience_ref':ex,'own_action':'REST','practical_option_ref':option,
          'received_cue_refs':refs,'lived_affect_signs_analytic_only':[
              {'ref':c['id'],'kind':c['kind'],'source_actor':c['source_actor']} for c in signs]}
    ep={'id':stable_id('personally_lived_genesis_episode',{'actor':'a','event':event,'experience':ex}),
        'actor':'a','event_ref':event,'experience_ref':ex,'clock':i,'location':location,
        'actor_felt_attempt':'REST','selection_source':'ACTOR_SITUATED_CANDIDATE_SELECTED_SOURCEFREE',
        'selected_practical_option_ref':option,'received_sign_refs':refs,
        'personally_perceived_sign_sources':[{'cue_ref':c['id'],'kind':c['kind'],'source_actor':c['source_actor']} for c in signs]}
    if origin:
        a['historical_orientations'].append({'id':stable_id('historical_orientation',
            {'actor':'a','event':event,'operation':'REST'}),'actor':'a','origin_event':event,
            'origin_experience_ref':ex,'origin_clock':i,'location':location,'operation':'REST',
            'orientation_mode':'APPROACH','acquisition':'LIVED_SOURCEFREE_PRACTICAL_ORIENTATION',
            'source':{'kind':'ACTOR_FELT_OPERATION','operation':'REST'},'revisions':[]})
    else:
        currents=[{'kind':'HISTORICALLY_RECRUITED_PRE_CUE_PRESSURE','source_family':'NONDECLARATIVE_PRACTICE',
                   'ref':r['id'],'action':'REST','origin_event':r['origin_event'],'polarity':'APPROACH'}
                  for r in a['historical_orientations'] if r['location']==location]
        frozen=freeze_historical_pressure_context(a,{'clock':i-1,'location':location,'currents':currents},e,event)
        if frozen is None:raise AssertionError('fixture receipt not qualified')
        path['historical_pressure_context_analytic_only']=frozen
    a['evidence_paths'].append(path);a['lived_genesis_episodes'].append(ep)
    a['participation_history'].append({'actor':'a','event_ref':event,'experience_ref':ex,
        'own_attempted_operation':'REST','own_status':'PERFORMED'})
    return e,event

def scene(company=('b',)):
    a=actor();visit(a,1,(),origin=True);visit(a,3,())
    e,ev=visit(a,5,company)
    return a,e,ev

def recruit(a,company):
    c=SimpleNamespace(actor='a',body=a['body'],historical_orientations=a['historical_orientations'],
        self_model=project_qualified_self_model(a))
    access=SimpleNamespace(actor='a',location='home',cues=[
        {'kind':'coactor_present','source_actor':b} for b in company])
    return pre_cue_pressures(c,access)['currents']

class HBSamePlaceSocialSelf(unittest.TestCase):
    def test_history_receipt_and_local_consumer(self):
        a,e,ev=scene();offers=possible_cross_context_self_organizations(a,e,ev)
        self.assertEqual(len(offers),1);basis=offers[0]
        self.assertTrue(basis['same_place_distinct_perceived_company'])
        self.assertEqual(basis['earlier_context']['received_social_field']['perceived_other_refs'],[])
        self.assertEqual(basis['receiving_context']['received_social_field']['perceived_other_refs'],['b'])
        self.assertEqual(basis['earlier_context']['particular_pressure']['orientation_ref'],
                         basis['receiving_context']['particular_pressure']['orientation_ref'])
        acquire_operative_self(a,e,ev,{'kind':'ACTOR_SELF_MODEL','operative_action':'REST','operation':'REST',
            'orientation_mode':'WITHHOLD','claim':'Resting here feels different when B is around.',
            'cross_context_self_basis':basis})
        ref=a['self_model']['operative'][0]['id'];ordinary=a['historical_orientations'][0]['id']
        for company in ((),('b',),('c',),('b','c')):
            with self.subTest(company=company):
                rows=recruit(a,company)
                self.assertEqual([r['polarity'] for r in rows if r['ref']==ref],['WITHHOLD'] if company==('b',) else [])
                self.assertEqual([r['polarity'] for r in rows if r['ref']==ordinary],['APPROACH'])
        for i in (1,2):
            for cut in ('path_presence','episode_presence','no_episode','no_performance','incomplete_roster'):
                with self.subTest(index=i,cut=cut):
                    bad=deepcopy(a);p=bad['evidence_paths'][i];ep=bad['lived_genesis_episodes'][i]
                    if cut=='path_presence':p['lived_affect_signs_analytic_only'][0]['source_actor']='foreign'
                    elif cut=='episode_presence':ep['personally_perceived_sign_sources'][0]['kind']='coactor_present'
                    elif cut=='no_episode':bad['lived_genesis_episodes'].pop(i)
                    elif cut=='no_performance':bad['participation_history'][i]['own_status']='BLOCKED'
                    else:p.pop('received_cue_refs')
                    self.assertFalse(project_qualified_self_model(bad)['operative'])
                    self.assertEqual(bad['self_model'],a['self_model'])
        self.assertEqual(project_qualified_self_model(a),a['self_model'])

    def test_same_field_unknown_field_and_long_repetition(self):
        a,e,ev=scene(())
        self.assertFalse(possible_cross_context_self_organizations(a,e,ev))
        a,e,ev=scene();a['evidence_paths'][1].pop('lived_affect_signs_analytic_only')
        self.assertFalse(possible_cross_context_self_organizations(a,e,ev))
        a=actor();visit(a,1,(),origin=True);visit(a,3,())
        for i in range(5,85,2):visit(a,i,('b',))
        e,ev=visit(a,85,('b',));offers=possible_cross_context_self_organizations(a,e,ev)
        self.assertEqual(len(offers),1)
        self.assertEqual(offers[0]['earlier_context']['clock'],3)
        self.assertEqual(offers[0]['receiving_context']['clock'],85)

    def test_incumbent_distinct_place_shape_conserved(self):
        a=actor();visit(a,1,(),origin=True);visit(a,3,())
        visit(a,5,('b',),location='workshop',origin=True)
        e,ev=visit(a,7,('b',),location='workshop')
        b=possible_cross_context_self_organizations(a,e,ev)[0]
        self.assertNotIn('same_place_distinct_perceived_company',b)
        self.assertNotIn('received_social_field',b['earlier_context'])
        self.assertNotIn('received_social_field',b['receiving_context'])

if __name__=='__main__':unittest.main()
