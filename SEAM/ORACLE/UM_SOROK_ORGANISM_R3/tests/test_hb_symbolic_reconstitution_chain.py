"""Controlled multi-hop source court, using native symbolic edge and ancestry readers."""
from copy import deepcopy
from unittest import TestCase
from unittest.mock import patch
from um_sorok_organism.types import GRADE,stable_id
from um_sorok_organism.historical_symbolic_means import (
    _portable_rows_from_project,_portable_basis_rows,symbolic_basis_standing)


def root_ingredient():
    return {'actor':'nadia','location':'home','object_ref':'artifact','operation':'SPEAK','source_event_refs':['demo','solo'],'grade':GRADE}


def root_rows(actor,loc,clock,obj):
    if actor.get('root_retained') and (loc,clock,obj)==('home',10,'artifact'):yield root_ingredient()


def seal(a,b,i):
    ev,ex,sign=f'formation{i}',f'inspect{i}',f'inspectsig{i}'
    b={**b,'formation_event_ref':ev,'formation_experience_ref':ex,'formation_sign_ref':sign,'formation_clock':10+3*i,'not_a_learned_word_or_other_consent':True}
    b['id']=stable_id('symbolic_means_formation_basis',b)
    option=f'inspect-opt{i}'
    a['evidence_paths'].append({'event':ev,'experience_ref':ex,'received_cue_refs':[sign],'own_action':'INSPECT',
                                'practical_option_ref':option,'selected_project_refs':[],
                                'lived_affect_signs_analytic_only':[{'ref':sign,'kind':'performed_inspect','source_actor':'nadia'}]})
    a['lived_genesis_episodes'].append({'id':stable_id('personally_lived_genesis_episode',{'actor':'nadia','event':ev,'experience':ex}),
         'actor':'nadia','event_ref':ev,'experience_ref':ex,'clock':b['formation_clock'],'location':b['location'],
         'actor_felt_attempt':'INSPECT','selection_source':'ACTOR_SITUATED_CANDIDATE_SELECTED_SOURCEFREE',
         'selected_practical_option_ref':option,'selected_project_refs':[],'received_sign_refs':[sign],
         'personally_perceived_sign_sources':[{'cue_ref':sign,'kind':'performed_inspect','source_actor':'nadia'}]})
    a['participation_history'].append({'id':stable_id('participation',{'actor':'nadia','event':ev,'experience':ex,'operation':'INSPECT'}),
         'actor':'nadia','event_ref':ev,'experience_ref':ex,'own_attempted_operation':'INSPECT','own_status':'PERFORMED',
         'experienced_clock':b['formation_clock'],'received_cue_refs':[sign]})
    a['object_encounters'].append({'id':stable_id('object_experience',{'actor':'nadia','event':ev,'cue':sign,'object':'artifact'}),
         'actor':'nadia','event_ref':ev,'experience_ref':ex,'perceived_cue_ref':sign,
         'material_object_ref':'artifact','source_kind':'performed_inspect','personally_attempted_operation':'INSPECT'})
    f,p=f'f{i}',f'p{i}'
    a['forms'][f]={'actor':'nadia','origin':[ev],'historical_formation':{'symbolic_means_basis':b}}
    a['activity_links'].append({'source':f,'target':p,'relation':'RECRUITS_ACTIVITY','origin':[ev]})
    project={'id':p,'origin':[ev],'historical_undertaking_basis':{'form_ref':f},'symbolic_means_basis':b,'material_object_ref':'artifact','means':['SPEAK'],'operational_history':[]}
    a['projects'].append(project)
    return b,project


def exercise(a,b,p,i):
    ev,ex,sign,opt=f'speak{i}',f'ex{i}',f'sig{i}',f'opt{i}'
    a['lived_genesis_episodes'].append({'id':stable_id('personally_lived_genesis_episode',{'actor':'nadia','event':ev,'experience':ex}),
        'actor':'nadia','location':b['location'],'actor_felt_attempt':'SPEAK','selection_source':'ACTOR_SITUATED_CANDIDATE_SELECTED_SOURCEFREE','selected_project_refs':[p['id']],
        'clock':b['formation_clock']+1,'event_ref':ev,'experience_ref':ex,'selected_practical_option_ref':opt,'received_sign_refs':[sign],
        'personally_perceived_sign_sources':[{'kind':'performed_speak','source_actor':'nadia','cue_ref':sign}]})
    a['evidence_paths'].append({'event':ev,'experience_ref':ex,'selected_project_refs':[p['id']],'purpose_status':'ACTOR_POLICY_SELECTED_PROJECT_COURSE','practical_option_ref':opt,'received_cue_refs':[sign],'own_action':'SPEAK',
        'lived_affect_signs_analytic_only':[{'ref':sign,'kind':'performed_speak','source_actor':'nadia'}]})
    a['participation_history'].append({'id':stable_id('participation',{'actor':'nadia','event':ev,'experience':ex,'operation':'SPEAK'}),
        'actor':'nadia','event_ref':ev,'experience_ref':ex,'own_attempted_operation':'SPEAK','own_status':'PERFORMED',
        'experienced_clock':b['formation_clock']+1,'received_cue_refs':[sign]})
    a['object_encounters'].append({'id':stable_id('object_experience',{'actor':'nadia','event':ev,'cue':sign,'object':'artifact'}),
        'actor':'nadia','event_ref':ev,'experience_ref':ex,'perceived_cue_ref':sign,
        'material_object_ref':'artifact','source_kind':'performed_speak','personally_attempted_operation':'SPEAK'})
    p['operational_history'].append({'event':ev,'project':p['id'],'operation':'SPEAK','performed_status':'PERFORMED','objective_outcome':'SPEECH_WITH_PRESENT_MATERIAL_OBJECT','selected_at_actor_attempt':True})


def chain(n):
    a={'id':'nadia','root_retained':True,'projects':[],'forms':{},'activity_links':[],'evidence_paths':[],'lived_genesis_episodes':[],'participation_history':[],'object_encounters':[]}
    b,p=seal(a,root_ingredient(),0);bases=[b]
    for i in range(1,n):
        exercise(a,b,p,i-1)
        loc='workshop' if i%2 else 'home'
        row,=list(_portable_rows_from_project(a,p,loc,10+3*i,'artifact'))
        b,p=seal(a,row,i);bases.append(b)
    return a,bases


@patch('um_sorok_organism.historical_symbolic_means._basis_rows',side_effect=root_rows)
class SymbolicChain(TestCase):
    def test_repeated_reconstitution_returns_to_prior_location(self,_root):
        a,b=chain(4);saved=deepcopy(a)
        self.assertTrue(all(symbolic_basis_standing(a,x) for x in b))
        self.assertEqual(b[-1]['source_symbolic_basis_ref'],b[-2]['id'])
        self.assertEqual(a,saved)
        self.assertFalse(any(r['source_project_ref']=='p3' for r in _portable_basis_rows(a,'home',40,'artifact')))
        exercise(a,b[-1],a['projects'][-1],3)
        self.assertTrue(any(r['source_project_ref']=='p3' for r in _portable_basis_rows(a,'home',40,'artifact')))

    def test_only_descendants_of_exact_broken_edge_fail(self,_root):
        for kind in ('participation','project','form','link','inspection','selected','root','duplicate','foreign','sign','inspection_participation','inspection_object','inspection_selection','speech_object','speech_sign','speech_clock'):
            a,b=chain(4)
            if kind=='participation':next(q for q in a['participation_history'] if q['event_ref']=='speak1')['own_status']='PARTIAL'
            elif kind=='project':a['projects'][1]['operational_history']=[]
            elif kind=='form':a['forms'].pop('f1')
            elif kind=='link':a['activity_links'].pop(1)
            elif kind=='inspection':a['evidence_paths']=[p for p in a['evidence_paths'] if p['event']!='formation1']
            elif kind=='selected':next(q for q in a['lived_genesis_episodes'] if q['event_ref']=='speak1')['selected_project_refs']=[]
            elif kind=='root':a['root_retained']=False
            elif kind=='duplicate':a['projects'].append(deepcopy(a['projects'][1]))
            elif kind=='foreign':a['projects'][1]['symbolic_means_basis']={**b[1],'actor':'other'}
            elif kind=='sign':next(q for q in a['lived_genesis_episodes'] if q['event_ref']=='speak1')['received_sign_refs']=[]
            elif kind=='inspection_participation':next(q for q in a['participation_history'] if q['event_ref']=='formation1')['own_status']='PARTIAL'
            elif kind=='inspection_object':a['object_encounters']=[q for q in a['object_encounters'] if q['event_ref']!='formation1']
            elif kind=='inspection_selection':next(q for q in a['lived_genesis_episodes'] if q['event_ref']=='formation1')['selection_source']='REQUESTED_CONTROL'
            elif kind=='speech_object':next(q for q in a['object_encounters'] if q['event_ref']=='speak1')['material_object_ref']='unrelated'
            elif kind=='speech_sign':next(q for q in a['participation_history'] if q['event_ref']=='speak1')['received_cue_refs']=[]
            elif kind=='speech_clock':next(q for q in a['participation_history'] if q['event_ref']=='speak1')['experienced_clock']+=1
            self.assertFalse(symbolic_basis_standing(a,b[-1]),kind)
            if kind!='root':self.assertTrue(symbolic_basis_standing(a,b[0]),kind)

    def test_long_chain_and_no_time_reversal(self,_root):
        a,b=chain(301)
        self.assertTrue(symbolic_basis_standing(a,b[-1]))
        self.assertFalse(list(_portable_rows_from_project(a,a['projects'][-2],'home',b[-2]['formation_clock'],'artifact')))
        next(q for q in a['participation_history'] if q['event_ref']=='speak150')['own_status']='BLOCKED'
        self.assertFalse(symbolic_basis_standing(a,b[-1]))
        self.assertTrue(symbolic_basis_standing(a,b[150]))
