"""Constructed component receipts; incumbent affect/episode authorities mocked.

Exercises actual candidate interactivity admission and annotation, not a full
native runtime, empirical psychology, or a settled FACSEAMILE history.
"""
import unittest
from copy import deepcopy
from unittest.mock import patch
from um_sorok_organism import particular_interactivity as h,activity,expectation_afterlife
from um_sorok_organism.types import stable_id


def owner():
    ctx={'recipient_ref':'b','project_ref':'talk'}
    aff={'id':'aff-b','actor':'a','expectation_ref':'exp','project_ref':'talk',
         'origin_event_ref':'past','basis':{h.KEY:ctx,'location':'home'},'personal_sense':'mixed desire'}
    return {'id':'a','projects':[{'id':'talk','status':'active','means':['SPEAK'],'priority':.6},
            {'id':'song','status':'active','means':['SING'],'priority':.4}],
            'expectations':[{'id':'exp',h.KEY:ctx,'affective_organizations':[aff]}],
            'evidence_paths':[{'event':'past'}],'lived_genesis_episodes':[],'participation_history':[]}


def option(a,op='SPEAK',other='b',project=None,token='0'):
    p=project or ('talk' if op=='SPEAK' else 'song')
    row={'operation':op,'project_id':p,'option_id':f'{p}-{op}-{other}-{token}','score':.5,
         'binding_status':'EXACT_CURRENT_VOLUNTARY_SPEECH_ADDRESS' if other else 'NO_ADDRESSED_PARTY',
         'world_request':{'operation':op,'addressed_party_ref':other,'material_object_ref':None}}
    if other:
        row['speech_address_presence_ref']='presence-'+other
        if other=='b' and p=='talk':row['particular_address_affective_organizations']=deepcopy(a['expectations'][0]['affective_organizations'])
    return row


def performed(a,q,event,clock,choice=None,relation=None):
    ex='ex-'+event;sign='sign-'+event;op=q['operation'];pid=q['project_id'];oid=q['option_id']
    p={'event':event,'experience_ref':ex,'purpose_status':'ACTOR_POLICY_SELECTED_PROJECT_COURSE',
       'selected_project_refs':[pid],'own_action':op,'practical_option_ref':oid,'received_cue_refs':[sign]}
    if choice:p['interactivity_deferral']=deepcopy(choice)
    if relation:p[h.EXERCISE]=deepcopy(relation)
    a['evidence_paths'].append(p)
    a['lived_genesis_episodes'].append({'id':stable_id('personally_lived_genesis_episode',{'actor':'a','event':event,'experience':ex}),
        'event_ref':event,'experience_ref':ex,'actor':'a','clock':clock,'location':'home',
        'selected_project_refs':[pid],'selected_practical_option_ref':oid,'actor_felt_attempt':op,
        'selected_addressed_party_ref':q['world_request']['addressed_party_ref'],
        'received_sign_refs':[sign],'personally_perceived_sign_sources':[{'cue_ref':sign,'kind':'performed_'+op.lower(),'source_actor':'a'}]})
    a['participation_history'].append({'event_ref':event,'experience_ref':ex,'own_status':'PERFORMED'})
    next(p for p in a['projects'] if p['id']==pid).setdefault('operational_history',[]).append(
        {'event':event,'project':pid,'operation':op,'performed_status':'PERFORMED','selected_at_actor_attempt':True})
    return {'actor':'a','ref':ex,'location':'home','own_action':op,'status':'PERFORMED','participated':True,
            'own_practical_selection':{'actor':'a','status':'ACTOR_POLICY_PRACTICAL_ATTEMPT','selected_project_refs':[pid],
                'interactivity_deferral':choice},'perceived_cues':[{'id':sign,'kind':'performed_'+op.lower(),'source_actor':'a'}]}


def allocation(a,event,clock,speech):
    talk=option(a,token=event);song=option(a,'SING',None,token=event)
    chosen,other=(talk,song) if speech else (song,talk)
    choice=activity.qualify_interactivity_deferral([talk,song],chosen,other['option_id'],'home')
    return performed(a,chosen,event,clock,choice),choice


class HBInteractivity(unittest.TestCase):
    def setUp(self):
        # These controlled upstream predicates are deliberately not evidence of
        # native affect/participation standing. Exercise the downstream cuts.
        p=patch.object(h,'particular_affect_stands',side_effect=lambda a,e,f:not f.get('source_cut'))
        p.start();self.addCleanup(p.stop)
        def receiving(a,ev,ex):
            rows=[e for e in a['lived_genesis_episodes'] if e['event_ref']==ev and e['experience_ref']==ex and e['actor']==a['id']]
            parts=[p for p in a['participation_history'] if p['event_ref']==ev and p['experience_ref']==ex and p['own_status']=='PERFORMED']
            return rows[0] if len(rows)==len(parts)==1 else None
        p=patch.object(expectation_afterlife,'_affect_receiving_episode',side_effect=receiving)
        p.start();self.addCleanup(p.stop)

    def acquire(self,reverse=False):
        a=owner();x,_=allocation(a,'one',1,not reverse)
        self.assertEqual(activity.possible_interactivity_relations(a,x,'one'),[])
        x,b=allocation(a,'two',2,reverse)
        before=deepcopy(a);basis,=activity.possible_interactivity_relations(a,x,'two')
        self.assertEqual(a,before);self.assertEqual(basis['earlier_reverse_allocation']['receipt']['event'],'one')
        with self.assertRaisesRegex(ValueError,'UNQUALIFIED_HISTORY'):
            activity.admit_interactivity_relation(a,x,'two',{'kind':'ACQUIRE_INTERACTIVITY_RELATION','basis':{**basis,'actor':'c'},'personal_sense':'forged'})
        self.assertEqual(a,before)
        receipt=activity.admit_interactivity_relation(a,x,'two',{'kind':'ACQUIRE_INTERACTIVITY_RELATION','basis':basis,'personal_sense':'Song can be my own space, not simply waiting for B.'})
        rec=next(p['interactivity_relations'][0] for p in a['projects'] if p.get('interactivity_relations'))
        self.assertEqual(rec['id'],receipt['relation_ref']);self.assertTrue(h.stands(a,rec,b['selected_project']))
        self.assertEqual(activity.possible_interactivity_relations(a,x,'two'),[])
        self.assertEqual([p['priority'] for p in a['projects']],[.6,.4])
        return a,rec

    def test_exact_deferral_and_legacy_conservation(self):
        a=owner();talk=option(a);song=option(a,'SING',None)
        for left,right in ((talk,song),(song,talk)):
            q=activity.qualify_interactivity_deferral([talk,song],left,right['option_id'],'home')
            self.assertEqual(q['course_relation_kind'],h.KIND)
            self.assertTrue(q['not_a_performed_alternative_or_abandoned_motive'])
        for cut in ('affect','presence','other','material','binding','project','duplicate'):
            t=deepcopy(talk)
            if cut=='affect':t.pop('particular_address_affective_organizations')
            if cut=='presence':t.pop('speech_address_presence_ref')
            if cut=='other':t['world_request']['addressed_party_ref']='c'
            if cut=='material':t['world_request']['material_object_ref']='object'
            if cut=='binding':t['binding_status']='UNBOUND_PARTY_NOT_PRESENT'
            if cut=='project':t['project_id']='song'
            if cut=='duplicate':t['particular_address_affective_organizations']*=2
            self.assertIsNone(h.pair_extra(song,t,'home'),cut)
        with self.assertRaisesRegex(ValueError,'UNISSUED_DEFERRED_COURSE'):
            activity.qualify_interactivity_deferral([talk,talk,song],song,talk['option_id'],'home')
        ordinary=option(a,'REST',None,'rest')
        self.assertNotIn('course_relation_kind',activity.qualify_interactivity_deferral([song,ordinary],song,ordinary['option_id'],'home'))

    def test_reverse_allocations_and_exact_cooffer(self):
        for reverse in (True,False):
            a,r=self.acquire(reverse);before=deepcopy(a)
            rows=[option(a),option(a,'SING',None),option(a,other='c'),option(a,'SPEAK',None),option(a,'WORK',None)]
            h.annotate(a,rows,'home');self.assertEqual(a,before)
            self.assertEqual([len(q.get('interactivity_currents',[])) for q in rows],[1,1,0,0,0])
            self.assertEqual(rows[0]['interactivity_currents'],rows[1]['interactivity_currents'])
            self.assertEqual(rows[0]['interactivity_currents'][0]['particular_current_kind'],'CO_OFFERED')
            self.assertEqual([q['score'] for q in rows],[.5]*5)
            h.annotate(a,rows,'home');self.assertEqual(len(rows[0]['interactivity_currents']),1)
            h.annotate(a,rows,'workshop');self.assertFalse(any(q.get('interactivity_currents') for q in rows))
            h.annotate(a,rows+[deepcopy(rows[0])],'home');self.assertFalse(any(q.get('interactivity_currents') for q in rows))

    def test_cold_source_severance(self):
        a,r=self.acquire()
        for cut in ('affect','meaning','prior_path','current_path','earlier_performance','later_performance','sign','other','clock','duplicate_path','project_history','option','source_actor'):
            b=deepcopy(a);rec=next(p['interactivity_relations'][0] for p in b['projects'] if p.get('interactivity_relations'))
            if cut=='affect':b['expectations'][0]['affective_organizations']=[]
            if cut=='meaning':b['expectations'][0]['affective_organizations'][0]['personal_sense']='replaced'
            if cut=='prior_path':b['evidence_paths'][1].pop('interactivity_deferral')
            if cut=='current_path':b['evidence_paths'][2].pop('interactivity_deferral')
            if cut=='earlier_performance':b['participation_history'][0]['own_status']='BLOCKED'
            if cut=='later_performance':b['participation_history'][1]['own_status']='PARTIAL'
            if cut=='sign':b['evidence_paths'][1]['received_cue_refs']=[]
            if cut=='other':b['lived_genesis_episodes'][0]['selected_addressed_party_ref']='c'
            if cut=='clock':b['lived_genesis_episodes'][0]['clock']=3
            if cut=='duplicate_path':b['evidence_paths'].append(deepcopy(b['evidence_paths'][1]))
            if cut=='project_history':b['projects'][0]['operational_history']=[]
            if cut=='option':b['lived_genesis_episodes'][0]['selected_practical_option_ref']='forged'
            if cut=='source_actor':b['lived_genesis_episodes'][0]['personally_perceived_sign_sources'][0]['source_actor']='c'
            self.assertFalse(h.stands(b,rec,rec['basis']['selected_project']),cut)
        self.assertTrue(h.stands(a,r,r['basis']['selected_project']))

    def test_ordinary_afterlife_requires_actual_elected_relation(self):
        for reverse in (True,False):
            a,r=self.acquire(reverse);song=option(a,'SING',None,token='three');talk=option(a,token='three')
            h.annotate(a,[song],'home');self.assertFalse(song.get('interactivity_currents'))
            h.annotate(a,[song,talk],'home');row=song['interactivity_currents'][0]
            # Actual ordinary act without explicit relation selection does not qualify.
            performed(a,song,'three',3)
            fresh=option(a,'SING',None,token='four');h.annotate(a,[fresh],'home')
            self.assertFalse(fresh.get('interactivity_currents'))
            song=option(a,'SING',None,token='four');talk=option(a,token='four')
            h.annotate(a,[song,talk],'home');row=song['interactivity_currents'][0]
            performed(a,song,'four',4,relation=row)
            fresh=option(a,'SING',None,token='five');other=option(a,other='c',token='five')
            h.annotate(a,[fresh,other],'home');current,=fresh['interactivity_currents']
            self.assertEqual(current['particular_current_kind'],'ORDINARY_AFTERLIFE')
            self.assertEqual(current['prior_exercised_relation']['event'],'four')
            self.assertTrue(current['not_current_interpersonal_opportunity'])
            self.assertIn(None,[current['selected_option_ref'],current['deferred_option_ref']])
            self.assertFalse(other.get('interactivity_currents'));self.assertEqual(fresh['score'],.5)
            for cut in ('receipt','election','sign','wrong_option','scope'):
                b=deepcopy(a)
                if cut=='receipt':b['participation_history'][-1]['own_status']='BLOCKED'
                if cut=='election':b['evidence_paths'][-1].pop(h.EXERCISE)
                if cut=='sign':b['evidence_paths'][-1]['received_cue_refs']=[]
                if cut=='wrong_option':b['evidence_paths'][-1]['practical_option_ref']='forged'
                if cut=='scope':b['lived_genesis_episodes'][-1]['location']='workshop'
                h.annotate(b,[fresh],'home');self.assertFalse(fresh.get('interactivity_currents'),cut)
                self.assertTrue(h.stands(b,r,r['basis']['selected_project']),cut)
            h.annotate(a,[fresh],'home');self.assertTrue(fresh['interactivity_currents'])


if __name__=='__main__':unittest.main()
