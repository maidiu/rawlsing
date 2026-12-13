"""HA LXIX: independently acquired collective affect; synthetic local receipts."""
from copy import deepcopy
import unittest
from um_sorok_organism.types import stable_id
from um_sorok_organism.expectation_afterlife import (
    _own_ensemble_affect_source,ensemble_affect_solicited,
    _lived_affect_basis,admit_lived_affect,lived_affect_standing,prospective_ensemble_affects)


class ParticularEnsembleAffect(unittest.TestCase):
    def fixture(self):
        a={'id':'a','forms':{},'projects':[],'evidence_paths':[],
           'lived_genesis_episodes':[],'participation_history':[]}
        def add(i,group):
            event=f'e{i}';ex=f'x{i}';others=sorted(set(group)-{'a'})
            signs=[{'ref':f'{m}{i}','kind':'performed_sing','source_actor':m,'tags':['sing']} for m in others]
            x={'actor':'a','project_ref':'p','operation':'SING','location':'hall','clock':i,
               'event_ref':event,'experience_ref':ex,'coactivity_group':group,
               'ensemble_occurrence_ref':f'group{i}'}
            p={'event':event,'experience_ref':ex,'own_action':'SING','routine_exercise_analytic_only':x,
               'received_cue_refs':[s['ref'] for s in signs],'lived_affect_signs_analytic_only':signs,
               'pre_event_affective_recruitment_analytic_only':list(a['forms'])}
            e={'id':stable_id('personally_lived_genesis_episode',{'actor':'a','event':event,'experience':ex}),
               'actor':'a','event_ref':event,'experience_ref':ex,'clock':i,'location':'hall',
               'actor_felt_attempt':'SING','selected_project_refs':['p'],
               'selection_source':'ACTOR_SITUATED_CANDIDATE_SELECTED_SOURCEFREE',
               'received_sign_refs':p['received_cue_refs'],
               'personally_perceived_sign_sources':[{'cue_ref':s['ref'],'kind':s['kind'],'source_actor':s['source_actor']} for s in signs]}
            a['evidence_paths'].append(p);a['lived_genesis_episodes'].append(e)
            a['participation_history'].append({'actor':'a','event_ref':event,'experience_ref':ex,
                'own_attempted_operation':'SING','own_status':'PERFORMED'})
            return p,e
        return a,add

    def admit(self,a,receipt,parent=None,orientation='APPROACH'):
        p,e=receipt;b=_lived_affect_basis(a,receipt,'OWN_PARTICULAR_ENSEMBLE',parent=parent)
        self.assertIsNotNone(b)
        c={'kind':'ACQUIRE_ACTIVITY_AFFECT','basis':b,'affect_name':'Particular significance',
           'personal_sense':'Being with this company matters differently now.','course_orientation':orientation}
        r=admit_lived_affect(a,{'ref':e['experience_ref']},e['event_ref'],c,[b])
        return a['forms'][r['form_ref']]

    def test_same_company_contradiction_and_changed_group(self):
        a,add=self.fixture();r=add(1,['a','b','c']);first=self.admit(a,r)
        later=add(2,['a','b','c']);second=self.admit(a,later,first['id'],'WITHHOLD')
        self.assertEqual(second['lived_affect']['depth'],2)
        self.assertTrue(lived_affect_standing(a,second))
        changed=add(3,['a','b','d'])
        self.assertIsNone(_lived_affect_basis(a,changed,'OWN_PARTICULAR_ENSEMBLE',parent=first['id']))
        other=self.admit(a,changed)
        course={'actor':'a','project_ref':'p','operation':'SING','location':'hall','known_company_refs':['b','c']}
        self.assertEqual({x['orientation'] for x in prospective_ensemble_affects(a,course)},{'APPROACH','WITHHOLD'})
        self.assertEqual([x['affect_ref'] for x in prospective_ensemble_affects(a,{**course,'known_company_refs':['b','d']})],[other['id']])
        cut=deepcopy(a);cut['evidence_paths'][0]['received_cue_refs']=[]
        self.assertFalse(lived_affect_standing(cut,first));self.assertFalse(lived_affect_standing(cut,second))
        self.assertTrue(lived_affect_standing(cut,other))

    def test_receipt_and_recruitment_are_distinct(self):
        a,add=self.fixture();p,e=add(1,['a','b','c']);f=self.admit(a,(p,e));scope=f['lived_affect']['basis']['ensemble_affect_scope']
        cues=[{'kind':'coactor_present','source_actor':m} for m in ('b','c')]
        self.assertTrue(ensemble_affect_solicited(scope,'hall',cues))
        self.assertFalse(ensemble_affect_solicited(scope,'hall',cues[:1]))
        self.assertFalse(ensemble_affect_solicited(scope,'elsewhere',cues))
        self.assertTrue(lived_affect_standing(a,f))
        before=deepcopy(a);bad=deepcopy(e);bad['personally_perceived_sign_sources'].pop()
        self.assertIsNone(_own_ensemble_affect_source(a,p,bad))
        self.assertEqual(a,before)
