"""Component court; controlled upstream formation/episode standing.

Exact particular interactivity and new source bridge, constructed receipts.
Not native runtime execution or a settled biography.
"""
import unittest
from copy import deepcopy
from unittest.mock import patch
from um_sorok_organism import particular_practice_affect as h, particular_interactivity as pi, historical_formation as hf
from um_sorok_organism import activity, expectation_afterlife
from test_hb_lviii_lix_particular_interactivity import owner, option, performed, allocation
from um_sorok_organism.types import digest, stable_id


class HBPracticeAffect(unittest.TestCase):
    def setUp(self):
        def receiving(a,ev,ex):
            rows=[e for e in a['lived_genesis_episodes'] if e['event_ref']==ev and e['experience_ref']==ex and e['actor']==a['id']]
            parts=[p for p in a['participation_history'] if p['event_ref']==ev and p['experience_ref']==ex and p['own_status']=='PERFORMED']
            return rows[0] if len(rows)==len(parts)==1 else None
        def formed_uses(a,f,site,clock,episode_refs=None):
            out=[]
            for e in a['lived_genesis_episodes']:
                if (e['clock']>=clock or e['location']!=site or e['selected_project_refs']!=['song'] or e['actor_felt_attempt']!='SING'
                    or (episode_refs is not None and e['id'] not in episode_refs) or not receiving(a,e['event_ref'],e['experience_ref'])):continue
                p=next(p for p in a['evidence_paths'] if p['event']==e['event_ref'])
                if f['id'] not in p.get('formed_use_fixture',[]):continue
                b={'actor':a['id'],'source_form_ref':f['id'],'project_ref':'song','operation':'SING','location':site,
                   'as_of_clock':clock,'episode_ref':e['id'],'event_ref':e['event_ref'],'experience_ref':e['experience_ref'],
                   'received_sign_refs':p['received_cue_refs'],'episode_digest':digest(e)}
                out.append({'id':stable_id('exercised_formation_source',b),**b})
            return list(reversed(out))
        for obj,k,fn in ((pi,'particular_affect_stands',lambda a,e,f:not f.get('source_cut')),
                         (expectation_afterlife,'_affect_receiving_episode',receiving),
                         (hf,'historical_form_standing',lambda a,f:not f.get('source_cut')),
                         (hf,'exercised_formation_source_rows',formed_uses)):
            p=patch.object(obj,k,side_effect=fn);p.start();self.addCleanup(p.stop)

    def scenario(self,reverse=False):
        a=owner();a['forms']={'practice':{'id':'practice','actor':'a','historical_formation':{'event':'formation'},'enables':['SING']}}
        performed(a,option(a,'SING',None,token='old'),'old',1)
        a['evidence_paths'][-1]['formed_use_fixture']=['practice']
        allocation(a,'one',2,not reverse)
        x,_=allocation(a,'two',3,reverse)
        b,=activity.possible_interactivity_relations(a,x,'two')
        activity.admit_interactivity_relation(a,x,'two',{'kind':'ACQUIRE_INTERACTIVITY_RELATION','basis':b,'personal_sense':'Song can be my own time.'})
        return a

    def use(self,a,event,clock,cooffered=True,elect=True):
        song=option(a,'SING',None,token=event);talk=option(a,token=event)
        pi.annotate(a,[song,talk] if cooffered else [song],'home')
        row,=song['interactivity_currents']
        performed(a,song,event,clock,relation=row if elect else None)
        p=a['evidence_paths'][-1];p['formed_use_fixture']=['practice'];p['pre_event_affective_recruitment_analytic_only']=['practice']
        return p,a['lived_genesis_episodes'][-1]

    def test_distinct_source_and_both_allocation_directions(self):
        for reverse in (False,True):
            a=self.scenario(reverse);receipt=self.use(a,'use',4)
            before=deepcopy(a);s,=h.sources(a,receipt)
            self.assertEqual(a,before)
            self.assertEqual(s['prior_independent_practice']['event_ref'],'old')
            self.assertEqual(s['current_practice']['event_ref'],'use')
            self.assertEqual(s['current_relation_exercise']['own_sign_ref'],'sign-use')
            self.assertEqual(h.sources(a,receipt,expected=s),[s])
            self.assertNotEqual(s['id'],a['expectations'][0]['affective_organizations'][0]['id'])
            self.assertEqual(h.scope(s),{'practice_form_ref':'practice','project_ref':'song','operation':'SING','location':'home'})
            self.use(a,'later',5)
            self.assertEqual(h.sources(a,receipt,expected=s),[s])

    def test_source_cuts_and_no_election(self):
        a=self.scenario();self.use(a,'use',4);s,=h.sources(a,(a['evidence_paths'][-1],a['lived_genesis_episodes'][-1]))
        for cut in ('earlier_use','current_use','current_recruitment','relation','affect','form','formation','current_receipt','prior_receipt','wrong_sign','wrong_site'):
            b=deepcopy(a)
            if cut=='earlier_use':b['evidence_paths'][1].pop('formed_use_fixture')
            if cut=='current_use':b['evidence_paths'][-1].pop('formed_use_fixture')
            if cut=='current_recruitment':b['evidence_paths'][-1]['pre_event_affective_recruitment_analytic_only']=[]
            if cut=='relation':b['evidence_paths'][-1].pop(pi.EXERCISE)
            if cut=='affect':b['expectations'][0]['affective_organizations']=[]
            if cut=='form':b['forms']['practice']['source_cut']=True
            if cut=='formation':b['forms']['practice']['historical_formation']['event']='replacement'
            if cut=='current_receipt':b['participation_history'][-1]['own_status']='BLOCKED'
            if cut=='prior_receipt':b['participation_history'][0]['own_status']='PARTIAL'
            if cut=='wrong_sign':b['evidence_paths'][-1]['received_cue_refs']=[]
            if cut=='wrong_site':b['lived_genesis_episodes'][-1]['location']='workshop'
            self.assertEqual(h.sources(b,(b['evidence_paths'][-1],b['lived_genesis_episodes'][-1]),expected=s),[],cut)
        b=self.scenario();self.assertEqual(h.sources(b,self.use(b,'not-elected',4,elect=False)),[])

    def test_independent_afterlife_keeps_exact_earlier_exercise(self):
        a=self.scenario();self.use(a,'first-use',4)
        receipt=self.use(a,'independent',5,False);s,=h.sources(a,receipt)
        self.assertEqual(s['prior_cooffered_exercise']['event'],'first-use')
        self.use(a,'newer-use',6)
        self.assertEqual(h.sources(a,receipt,expected=s),[s])
        b=deepcopy(a);b['evidence_paths'][-3].pop(pi.EXERCISE)
        self.assertEqual(h.sources(b,(b['evidence_paths'][-2],b['lived_genesis_episodes'][-2]),expected=s),[])

    def test_scope_and_motif_target_not_transferable(self):
        a=self.scenario();s,=h.sources(a,self.use(a,'use',4));v=h.scope(s)
        self.assertTrue(h.scope_available(v,'home',a['projects'],{'practice'}))
        self.assertFalse(h.scope_available(v,'shop',a['projects'],{'practice'}))
        self.assertFalse(h.scope_available(v,'home',a['projects'],{'other-practice'}))
        self.assertFalse(h.scope_available(v,'home',[a['projects'][0]],{'practice'}))
        f={'lived_affect':{'basis':{h.SCOPE:v}}}
        self.assertTrue(h.motif_target_allowed(f,'practice'))
        self.assertFalse(h.motif_target_allowed(f,'another-song'))
        self.assertTrue(h.motif_target_allowed({'lived_affect':{'basis':{}}},'another-song'))


if __name__=='__main__':unittest.main()
