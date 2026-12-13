"""HA XXXV–XXXVI: a lived cultural occasion, an independent arrival,
and later personal activity may constitute a new end in a different setting.

The source is not a transferred technique or an inferred shared motive.
The actual existing possible-end / trial / uptake owner remains authoritative.
"""
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from tests.test_h122_open_ordinary_life import habitat
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.types import adult
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.ordinary_occasions import drop_in_ref,DROP_IN_POLICY,occasion_terms
from um_sorok_organism.practical_inquiry import (
    PUBLIC_DESTINATION_GROUND,personally_lived_public_destination_arrivals,
    public_destination_arrival_standing)
from um_sorok_organism.ordinary_course_formation import (
    cross_setting_course_relation,ordinary_course_world_standing,ordinary_course_end_standing,
    projected_ordinary_course_ends,ordinary_project_world_available)

class CrossSettingRelationLocal(unittest.TestCase):
    def test_exact_temporal_and_spatial_relation(self):
        q={'source_kind':'PERSONALLY_LIVED_DROP_IN','location':'home','end_clock':4}
        a={'location':'hall','clock':6}
        def check(q=q,a=a,loc='hall',clock=8):
            return cross_setting_course_relation(q,a,loc,clock)
        self.assertTrue(check())
        self.assertTrue(check(clock=9))
        for k,v in [('source_kind',None),('location','hall'),('end_clock',6),('end_clock',7),('end_clock',True)]:
            self.assertFalse(check(q={**q,k:v}))
        for k,v in [('location','home'),('clock',4),('clock',8),('clock',9),('clock',True)]:
            self.assertFalse(check(a={**a,k:v}))
        self.assertFalse(check(a=None))
        self.assertFalse(check(clock=True))
        self.assertFalse(check(loc='workshop'))

class CrossSettingCulturalEnd(unittest.TestCase):
    def test_actual_course_arrival_and_new_local_end(self):
        for mode in ('accept','decline','injected','unreceived','no_prior'):
            with self.subTest(mode=mode),TemporaryDirectory() as d:
                self.arm(Path(d)/'life',mode)

    def arm(self,db,mode):
        s={'stage':'WAIT','offers':[],'takeups':[]}
        def cb(task,p):
            if task=='expression':return {'task':task,'surface':'Ordinary life.'}
            if task=='development':
                if p['actor']['id']!='a':return {'task':task,'candidates':[]}
                if s['stage']=='focal':
                    rows=[q for q in p.get('historically_possible_ordinary_course_ends',[]) if q.get('cross_setting_arrival')]
                    s['offers'].extend(deepcopy(rows))
                    if mode=='accept' and rows:
                        q=rows[0]
                        return {'task':task,'candidates':[{'kind':'NOTICE_POSSIBLE_END',
                            'possible_object':'Explore singing in this new setting',
                            'possible_means':['SING'],'cue_terms':[],
                            'perceived_cue_ref':q['perceived_cue_ref'],'ordinary_course_end_basis':q}]}
                if s['stage']=='takeup':
                    rows=p.get('historically_possible_ordinary_course_takeups',[])
                    s['takeups'].extend(deepcopy(rows))
                    if mode=='accept' and rows:return {'task':task,'candidates':[rows[0]]}
                return {'task':task,'candidates':[]}
            if task!='actor_attempt':raise AssertionError(task)
            if s['stage']=='read':
                rows=[q for q in p['practical_options'] if q.get('grounds_status')=='ACTOR_ACCESSIBLE_UNREAD_PUBLIC_NOTICE'
                      and q['world_request']['material_object_ref']=='direction']
            elif s['stage']=='read_local':
                rows=[q for q in p['practical_options'] if q.get('operation')=='INSPECT'
                      and q.get('grounds_status')=='ACTOR_LOCAL_PREPROJECT_ORDINARY_OCCASION'
                      and q.get('occasion_basis')=='VISIBLE_PUBLIC_NOTICE_NOT_YET_READ'
                      and q['world_request']['material_object_ref']=='hall-song-poster']
            elif s['stage']=='move':
                rows=[q for q in p['practical_options'] if q.get('grounds_status')==PUBLIC_DESTINATION_GROUND]
            elif s['stage']=='trial':
                rows=[q for q in p.get('possible_end_trials',[]) if q.get('ordinary_course_basis_ref')]
                self.assertLessEqual(len(rows),1)
                return {'task':task,'possible_end_trial_id':rows[0]['trial_id']} if rows else {'task':task,'action':'WAIT'}
            elif s['stage'] in ('focal','takeup'):
                rows=[q for q in p['practical_options'] if q.get('operation')=='SING'
                      and q.get('project_id') is None and q.get('grounds_status')=='EXPLORATORY_OR_UNRESOLVED_PROJECT_END'
                      and q.get('world_request')=={'operation':'SING','addressed_party_ref':None,'material_object_ref':None}]
                self.assertEqual(len(rows),1,'No independently available local solo vocal course')

            else:return {'task':task,'action':'WAIT'}
            self.assertLessEqual(len(rows),1)
            return {'task':task,'practical_option_id':rows[0]['option_id']} if rows else {'task':task,'action':'WAIT'}
        svc=ValidatingSemanticService(CallbackLLMProvider(cb))
        r=ConstitutiveRuntime(str(db),semantic=svc)
        def a():return r.ledger.actor('a')[1]
        def w():return r.ledger.world()[1]
        try:
            world=habitat();world['sites']['hall']['access']='public'
            world['public_notices'].append({'id':'direction','location':'home','public':True,
                'effective_from':0,'public_terms':['destination:hall'],'public_text':'The hall is a named destination.'})
            # An independent local cultural occasion opens a current vocal
            # possibility only after this actor has personally read its terms.
            # Earlier singing elsewhere is NOT portable skill or present access.
            charter={'id':'hall-song','policy':DROP_IN_POLICY,'source_ref':'fictional hall singing',
                'site':'hall','activity':'SING','participants':['a','b','c'],'places':2,
                'start':12,'end':40,'public_notice_ref':'hall-song-poster'}
            world['ordinary_occasion_charters']['hall-song']=charter
            world['public_notices'].append({'id':'hall-song-poster','location':'hall','public':True,
                'effective_from':0,'effective_until':11,'public_text':'Local singing from 12 to 40.',
                'public_terms':['singing','open participation'],'ordinary_occasion_terms':occasion_terms(charter)})
            if mode=='unreceived':world['sites']['hall']['ordinary_environment']={
                'source_ref':'dark hall','origin_clock':0,'phases':[{'ticks':8,'light':'dark','sound_path':'audible'},
                    {'ticks':200,'light':'lit','sound_path':'audible'}]}
            r.ledger.initialize(world,[adult(x,x.upper()) for x in ('a','b','c')])
            r.background(4)
            self.assertEqual(r.step('a',requested_action='SING',
                object_ref=drop_in_ref('evening') if mode!='no_prior' else None)['status'],'PERFORMED')
            s['stage']='read';self.assertEqual((r.step('a')['attempt'],len(a()['notice_exposures'])),('INSPECT',1))
            s['stage']='move'
            x=r.step('a',requested_action='MOVE',object_ref='hall') if mode=='injected' else r.step('a')
            self.assertEqual((x['attempt'],x['status']),('MOVE','PERFORMED'))
            self.assertEqual(w()['positions']['a'],'hall')
            arrivals=personally_lived_public_destination_arrivals(w(),a(),'hall')
            self.assertEqual(len(arrivals),int(mode not in ('injected','unreceived')))
            # The earlier cross-setting source alone never issues SING.
            self.assertFalse(any(o['action']=='SING' for o in r.situated('a')['candidate_actions']))
            s['stage']='WAIT';self.assertEqual(r.step('a')['attempt'],'WAIT')
            s['stage']='read_local';self.assertEqual(r.step('a')['attempt'],'INSPECT')
            self.assertTrue(any(n.get('public_notice_ref')=='hall-song-poster' for n in a()['notice_exposures']))
            self.assertLess(w()['clock'],12);r.background(12-w()['clock'])
            s['stage']='focal';self.assertEqual(r.step('a')['status'],'PERFORMED')
            positive=mode in ('accept','decline')
            self.assertEqual(len(s['offers']),int(positive))
            ends=[e for e in a()['possible_ends'] if e.get('ordinary_course_end_basis')]
            self.assertEqual(len(ends),int(mode=='accept'))
            self.assertFalse(a()['projects'])
            if ends:
                b=ends[0]['ordinary_course_end_basis'];arr=b['cross_setting_arrival']
                self.assertEqual((b['source']['location'],b['location']),('home','hall'))
                self.assertTrue(public_destination_arrival_standing(a(),arr))
                self.assertTrue(ordinary_course_world_standing(w(),a(),b))
                self.assertTrue(ordinary_course_end_standing(a(),b))
                for key,ref in [('evidence_paths',arr['arrival_receipt']['event_ref']),
                                ('notice_exposures',arr['selection']['received_destination_source']['exposure_ref']),
                                ('lived_genesis_episodes',arr['arrival_receipt']['episode_ref']),
                                ('participation_history',arr['arrival_receipt']['participation_ref'])]:
                    actor=deepcopy(a())
                    actor[key]=[q for q in actor[key] if q.get('id')!=ref and q.get('event')!=ref]
                    self.assertFalse(ordinary_course_end_standing(actor,b),key)
                world=deepcopy(w());world['cues']=[q for q in world['cues']
                    if q['id']!=arr['arrival_receipt']['perceived_cue_ref']]
                self.assertTrue(ordinary_course_end_standing(a(),b))
                self.assertFalse(ordinary_course_world_standing(world,a(),b))
                self.assertTrue(projected_ordinary_course_ends(world,a())[0]['ordinary_course_source_unavailable'])
            self.assertTrue(r.verify()['valid']);snap=(w(),r.ledger.actors())
        finally:r.close()
        r=ConstitutiveRuntime(str(db),semantic=svc)
        try:
            self.assertEqual(snap,(w(),r.ledger.actors()))
            s['stage']='WAIT';self.assertEqual(r.step('a')['attempt'],'WAIT')
            s['stage']='trial';x=r.step('a')
            self.assertEqual(x['attempt'],'SING' if mode=='accept' else 'WAIT')
            self.assertFalse(a()['projects'])
            if mode=='accept':
                s['stage']='takeup';x=r.step('a');self.assertEqual((x['attempt'],x['status']),('SING','PERFORMED'))
                self.assertEqual(len(s['takeups']),1)
                self.assertEqual(len(a()['projects']),1);project=a()['projects'][0]
                self.assertTrue(ordinary_project_world_available(w(),a(),project,'hall',w()['clock']))
                self.assertFalse(ordinary_project_world_available(w(),a(),project,'home',w()['clock']))
            self.assertTrue(r.verify()['valid'])
        finally:r.close()

if __name__=='__main__':unittest.main()
