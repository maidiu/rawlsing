"""The public sign enters before composition, not as a late inhibition bypass."""
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from um_sorok_organism.types import adult,blank_world
from um_sorok_organism.constitution import actor_access,materialize,compose
from um_sorok_organism.world import general_visible_notice_alternatives
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService


class PublicNoticeComposition(unittest.TestCase):
    def test_actual_optional_inspection_respects_acquired_opposition(self):
        for arm in ('open','withheld','contradictory'):
            with self.subTest(arm=arm),TemporaryDirectory() as d:
                packets=[]
                def cb(task,p):
                    if task=='actor_attempt':
                        rows=[q for q in p['practical_options']
                              if q.get('grounds_status')=='ACTOR_ACCESSIBLE_UNREAD_PUBLIC_NOTICE']
                        packets.append(rows)
                        return {'task':task,'practical_option_id':rows[0]['option_id']} if rows else {'task':task,'action':'WAIT'}
                    if task=='development':return {'task':task,'candidates':[]}
                    if task=='expression':return {'task':task,'surface':'Ordinary life.'}
                    raise AssertionError(task)
                r=ConstitutiveRuntime(str(Path(d)/'life'),
                    semantic=ValidatingSemanticService(CallbackLLMProvider(cb)))
                try:
                    w=blank_world()
                    w['public_notices']=[{'id':'ordinary-post','location':'home','public':True,
                        'effective_from':0,'public_terms':['WORK'],'public_text':'A new work session.'}]
                    a=adult('a','A')
                    for pol in (('WITHHOLD','APPROACH') if arm=='contradictory' else
                                ('WITHHOLD',) if arm=='withheld' else ()):
                        ref='fixture-'+pol
                        a['forms'][ref]={'id':ref,'actor':'a','kind':'MEDIATOR',
                            'origin':['fixture-'+pol],'content':'controlled inherited standing',
                            'cues':['public_notice'],'enables':[],'strength':.65,'body_min':0.,
                            'lifecycle':'ACTIVE','scope':{},'access':'tacit',
                            'tendencies':[{'polarity':pol,'action':'INSPECT','cue_terms':['public_notice']}]}
                    r.ledger.initialize(w,[a])
                    w=r.ledger.world()[1];a=r.ledger.actor('a')[1]
                    e=actor_access(a,w);s=compose(materialize(a,w),e)
                    self.assertEqual(len(general_visible_notice_alternatives(w,a,e)),1)
                    self.assertIn('INSPECT',e.affordances)
                    self.assertEqual(any(x['action']=='INSPECT' for x in s.candidate_actions),arm!='withheld')
                    self.assertEqual('action:INSPECT' in s.inhibited,arm=='withheld')
                    x=r.step('a')
                    self.assertEqual((x['attempt'],x['status']),('WAIT' if arm=='withheld' else 'INSPECT','PERFORMED'))
                    self.assertEqual(bool(packets[-1]),arm!='withheld')
                    self.assertEqual(bool(r.ledger.actor('a')[1].get('notice_exposures')),arm!='withheld')
                    self.assertTrue(r.verify()['valid'])
                finally:r.close()

if __name__=='__main__':unittest.main()
