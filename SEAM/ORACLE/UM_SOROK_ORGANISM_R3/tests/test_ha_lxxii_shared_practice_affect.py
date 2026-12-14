"""Shared practice mediation: receipt predicates and non-bootstrap projection.

Synthetic component witnesses, not a native end-to-end organism execution.
"""
from copy import deepcopy
from types import SimpleNamespace
import unittest
from unittest.mock import patch
from um_sorok_organism.types import stable_id,digest
from um_sorok_organism.relational_metabolism import _own_project_practice_receipt,_mediated_practice_course
from um_sorok_organism.expectation_afterlife import practice_affect_scope_available,annotate_mediated_practice_affects
from um_sorok_organism.constitution import _joint_qualified_recruitment


def fixture(op):
    aid='a';pid='ordinary';target='practice'
    formation={'event':'old','qualified_operations':[op]}
    link={'source':target,'target':pid,'relation':'RECRUITS_ACTIVITY','evidence':formation}
    project={'id':pid,'means':[op],'operational_history':[],'lived_attempt_history':[]}
    a={'id':aid,'projects':[project],'activity_links':[link],
       'forms':{target:{'id':target,'actor':aid,'origin':['old'],'enables':[op],'historical_formation':formation},
        'aff':{'id':'aff','lived_affect':{'basis':{'ensemble_affect_scope':{'project_ref':'choir'}}}}},
        'evidence_paths':[],'lived_genesis_episodes':[],'participation_history':[]}
    for clock in (2,8):
        ev=f'e{clock}';ex=f'x{clock}';sign=f's{clock}'
        option=stable_id('practical_option',{'actor':aid,'clock':clock-1,'action':op,'project_ref':pid,
                                             'expected_difference':None,'addressed_party_ref':None})
        p={'event':ev,'experience_ref':ex,'own_action':op,'purpose_status':'ACTOR_POLICY_SELECTED_PROJECT_COURSE',
           'selected_project_refs':[pid],'practical_option_ref':option,'received_cue_refs':[sign],
           'pre_event_affective_recruitment_analytic_only':[target],
           'pre_event_formed_course_sources_analytic_only':[{'actor':aid,'source_form_ref':target,
                'project_ref':pid,'operation':op,'formation_digest':digest(formation),
                'link_digest':digest(link),'at_choice_clock':clock-1,
                'not_policy_reason_or_self_knowledge':True}]}
        e={'id':stable_id('personally_lived_genesis_episode',{'actor':aid,'event':ev,'experience':ex}),
           'actor':aid,'event_ref':ev,'experience_ref':ex,'clock':clock,'location':'hall',
           'actor_felt_attempt':op,'selected_project_refs':[pid],'selected_practical_option_ref':option,
           'selection_source':'ACTOR_SITUATED_CANDIDATE_SELECTED_SOURCEFREE','received_sign_refs':[sign],
           'personally_perceived_sign_sources':[{'cue_ref':sign,'kind':'performed_'+op.lower(),'source_actor':aid}]}
        a['evidence_paths'].append(p);a['lived_genesis_episodes'].append(e)
        a['participation_history'].append({'actor':aid,'event_ref':ev,'experience_ref':ex,'own_attempted_operation':op,'own_status':'PERFORMED'})
        project['operational_history'].append({'event':ev,'project':pid,'operation':op,'performed_status':'PERFORMED',
            'selected_at_actor_attempt':True,'intent_attribution':'ACTOR_POLICY_SELECTED_PROJECT_COURSE'})
        project['lived_attempt_history'].append({'event':ev,'project':pid,'attempted_operation':op,
            'felt':'SOMATIC_ATTEMPT_ONLY','accessible_cue_refs':[sign]})
    motif={'affective_motif_origin':{'basis':{'clock':5}}}
    effect={'source':'aff','target':target,'mediated_action':op}
    return a,motif,effect


def read(a,m,effect):
    return _mediated_practice_course(a,a['evidence_paths'][-1],a['lived_genesis_episodes'][-1],m,effect)


class SharedPractice(unittest.TestCase):
    def test_general_course_and_actual_ancestry(self):
        for op in ('REST','WORK','PLAY','PRACTICE'):
            a,m,e=fixture(op);before=deepcopy(a);row=read(a,m,e)
            self.assertIsNotNone(row);self.assertEqual(row['scope']['operation'],op)
            self.assertEqual(row['independent_earlier_practice']['clock'],2)
            self.assertEqual(row['current_mediated_practice']['clock'],8);self.assertEqual(a,before)
            self.assertEqual(row['formed_course_receipts']['prior']['source_form_ref'],'practice')
            self.assertEqual(row['formed_course_receipts']['current']['event_ref'],'e8')
            for change in (
                lambda z:z['participation_history'][0].update(own_status='BLOCKED'),
                lambda z:z['participation_history'][-1].update(own_status='BLOCKED'),
                lambda z:z['evidence_paths'][0].update(pre_event_affective_recruitment_analytic_only=[]),
                lambda z:z['evidence_paths'][-1].update(pre_event_affective_recruitment_analytic_only=[]),
                lambda z:z['lived_genesis_episodes'][0].update(location='away'),
                lambda z:z['lived_genesis_episodes'][-1].update(selected_addressed_party_ref='b'),
                lambda z:z['lived_genesis_episodes'][-1].update(selected_practical_option_ref='forged'),
                lambda z:z['projects'][0]['operational_history'][0].update(selected_at_actor_attempt=False),
                lambda z:z['projects'][0]['operational_history'][-1].update(performed_status='BLOCKED'),
                lambda z:z['evidence_paths'][-1].update(received_cue_refs=[]),
                lambda z:z['forms']['aff']['lived_affect']['basis']['ensemble_affect_scope'].update(project_ref='ordinary'),
                lambda z:z['forms']['practice'].update(enables=[]),
                lambda z:z['evidence_paths'][0].update(pre_event_formed_course_sources_analytic_only=[]),
                lambda z:z['evidence_paths'][-1].update(pre_event_formed_course_sources_analytic_only=[]),
                lambda z:z.update(activity_links=[]),
                lambda z:z['projects'][0]['lived_attempt_history'][0].update(accessible_cue_refs=[]),
                lambda z:z['projects'][0]['lived_attempt_history'][-1].update(felt='NOT_PERFORMED')):
                z=deepcopy(a);change(z);self.assertIsNone(read(z,m,e))
                self.assertEqual(read(a,m,e),row)
            # Current means are not proof of past execution or required to
            # preserve historical receipt. They matter at new recruitment.
            z=deepcopy(a);z['projects'][0]['means']=[]
            self.assertEqual(read(z,m,e),row)
            self.assertIsNone(read(a,{'affective_motif_origin':{'basis':{'clock':1}}},e))

    def test_independent_seed_and_exact_current_option(self):
        a,m,e=fixture('PLAY');scope=read(a,m,e)['scope'];forms=a['forms']
        for fid,ori in [('new1','APPROACH'),('new2','WITHHOLD')]:
            forms[fid]={'id':fid,'lived_affect':{'basis':{'mediated_practice_scope':scope},
                       'course_orientation':ori,'personal_sense':fid,'depth':2}}
        c=SimpleNamespace(actor='a',clock=10,projects=a['projects'])
        access=SimpleNamespace(location='hall')
        for seed,projects,expected in [({'practice'},a['projects'],True),(set(),a['projects'],False),
                ({'practice'},[],False),({'new1'},a['projects'],False)]:
            def available(support):
                return {fid for fid in ('new1','new2') if practice_affect_scope_available(
                    forms[fid]['lived_affect']['basis'],'hall',projects,support,forms)}
            result=_joint_qualified_recruitment(seed,set(forms),[],[],
                lambda reached,blocked:{'recruitment_candidates':[]},{'new1','new2'},available)
            self.assertEqual('new1' in result[0],expected);self.assertEqual('new2' in result[0],expected)
        alt={'actor':'a','as_of_clock':10,'project_id':'ordinary','operation':'PLAY','option_id':'o',
             'binding_status':'NO_ADDRESSED_PARTY','grounds_status':'AVAILABLE_SINGLE_PROJECT_COURSE',
             'world_request':{'operation':'PLAY','addressed_party_ref':None,'material_object_ref':None}}
        opts=[{'practical_alternatives':[deepcopy(alt),{**alt,'project_id':'other'},
               {**alt,'world_request':{**alt['world_request'],'material_object_ref':'thing'}}]}]
        annotate_mediated_practice_affects(c,access,opts,forms)
        x,y,z=opts[0]['practical_alternatives']
        self.assertEqual([r['orientation'] for r in x['mediated_practice_affective_organizations']],['APPROACH','WITHHOLD'])
        self.assertNotIn('mediated_practice_affective_organizations',y)
        self.assertNotIn('mediated_practice_affective_organizations',z)
        self.assertEqual(len(opts[0]['practical_alternatives']),3)
