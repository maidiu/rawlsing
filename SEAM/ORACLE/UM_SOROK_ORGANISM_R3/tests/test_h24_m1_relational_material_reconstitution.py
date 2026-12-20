"""BG06: actual higher-order care/power relation, subsequent material alternative.

Reuse R65's sourcefree life, not an empirical household or a model of the
Other's private motives. Policy is a controlled content-sensitive callback.
"""
import shutil
import tempfile
import unittest
from copy import deepcopy
from pathlib import Path
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import CallbackLLMProvider, ValidatingSemanticService
from um_sorok_organism.constitution import materialize, actor_access, compose
from um_sorok_organism.relational_metabolism import qualified_relation_links
from um_sorok_organism.development import InvalidDevelopment
from test_contradictory_life_campaign_r65 import setup, options, selection, forms


class RelationalMaterialReconstitution(unittest.TestCase):
    def test_qualified_partition_materially_changes_further_activity(self):
        ctl={'stage':'care','mode':'none','formed':False,'blocked':False,'offers':[]}
        def policy(task,p):
            if task=='expression':return {'task':task,'surface':'Ordinary life.'}
            aid=p['actor']['id'];stage=ctl['stage']
            if task=='actor_attempt':
                if p.get('requesting_actor') is not None:return {'task':task,'action':'REFUSE'}
                if aid=='controller' and stage in ('sanction','second_sanction'):
                    return selection(task,options(p,'SANCTION_PANTRY_ACCESS','enforce')[0])
                if aid=='giver':
                    if stage=='care':return selection(task,options(p,'CARE','care_controller')[0])
                    if stage in ('blocked','feed'):return selection(task,options(p,'FEED','feed_child')[0])
                    if stage=='later':
                        # Same policy in all arms, reads the actual situated organization.
                        if 'frustrated' in forms(p['situated']):
                            return selection(task,options(p,'CONTRIBUTE_FOOD_COMMONS')[0])
                        return selection(task,options(p,'CARE','care_controller')[0])
                return {'task':task,'action':'WAIT'}
            out=[]
            if aid=='giver':
                if stage=='care':
                    if not ctl['formed']:
                        out.append({'kind':'ADD_FORM','form':{'id':'caring','kind':'RELATIONAL_INVESTMENT','cues':['controller'],'enables':['CARE']}})
                        ctl['formed']=True
                    out+=p.get('historically_possible_care_practices',[])
                if stage=='blocked' and not ctl['blocked']:
                    out.append({'kind':'ADD_FORM','form':{'id':'frustrated','kind':'RELATIONAL_INVESTMENT','cues':['performed_feed'],'enables':['ORIENT']}})
                    out.extend({'kind':'LINK_FORMS','source':'caring','target':'frustrated','relation':rel,'contexts':[]} for rel in ('RECRUITS','SUPPORTS'))
                    ctl['blocked']=True
                if stage=='sanction':
                    offers=p.get('historically_possible_care_authority_revaluations',[])
                    ctl['offers'].append(deepcopy(offers))
                    if ctl['mode'] in ('partition','forge','reopen','retain'):
                        q=deepcopy(next(x for x in offers if x['lived_care_authority_basis']['previous_situated_relation']=='RECRUITS'))
                        if ctl['mode']=='forge':q['lived_care_authority_basis']['earlier_blocked_event_ref']='invented'
                        out.append({'kind':'REVALUE_RELATION','relation_id':q['relation_id'],'lived_care_authority_basis':q['lived_care_authority_basis'],'new_relation':'QUARANTINES_FROM','interpretive_hypothesis':'The obstruction of feeding need not determine how I meet this person.'})
                if stage=='second_sanction' and ctl['mode']=='reopen':
                    q=next(x for x in p['historically_possible_care_authority_revaluations'] if x['lived_care_authority_basis']['previous_situated_relation']=='QUARANTINES_FROM')
                    out.append({'kind':'REVALUE_RELATION','relation_id':q['relation_id'],'lived_care_authority_basis':q['lived_care_authority_basis'],'new_relation':'RECRUITS','interpretive_hypothesis':'The renewed encounter makes the obstruction newly significant even while I can still care.'})
                if stage=='feed':out+=p.get('historically_possible_commons_provisioning_reorganizations',[])
            return {'task':task,'candidates':out}
        svc=ValidatingSemanticService(CallbackLLMProvider(policy))
        def runtime(db):return ConstitutiveRuntime(str(db),semantic=svc)
        def state(rt):return rt.ledger.actor('giver')[1]
        def read(rt,a):
            w=rt.ledger.world()[1];return compose(materialize(a,w),actor_access(a,w))
        def partitioned(s):return any(x.get('kind')=='CONTEXTUAL_ASSOCIATIVE_PARTITION' for x in s.currents)
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);base=root/'base.db';rt=runtime(base)
            try:
                src=setup(rt)
                for _ in range(2):
                    self.assertEqual(rt.step('giver')['status'],'PERFORMED');rt.step('giver',requested_action='REST')
                ctl['stage']='quiet';rt.step('controller',requested_action='INSPECT',object_ref=src['notice_ref'])
                self.assertEqual(rt.step('controller',requested_action='INSTALL_PANTRY_GATE')['status'],'PERFORMED')
                ctl['stage']='blocked';self.assertEqual(rt.step('giver')['status'],'BLOCKED')
                ctl['stage']='quiet';rt.step('giver',requested_action='MOVE',object_ref='workshop')
                self.assertEqual(rt.step('giver',requested_action='BUY_FOOD')['status'],'PERFORMED')
                rt.step('giver',requested_action='MOVE',object_ref='home');rt.step('giver',requested_action='REST')
                rt.step('controller',requested_action='REST')
                self.assertEqual(rt.step('controller',requested_action='MAINTAIN_PANTRY_GATE')['status'],'PERFORMED')
                self.assertEqual(rt.ledger.world()[1]['holdings']['giver']['food'],1.)
                self.assertTrue(rt.verify()['valid'])
            finally:rt.close()
            same=None;second_same=None
            for mode in ('none','partition','forge','reopen','retain'):
                with self.subTest(mode=mode):
                    db=root/(mode+'.db');shutil.copyfile(base,db);rt=runtime(db);ctl.update(mode=mode,stage='sanction')
                    try:
                        before=(rt.ledger.world(),rt.ledger.actors(),rt.verify()['events'])
                        if mode=='forge':
                            with self.assertRaisesRegex(InvalidDevelopment,'CARE_AUTHORITY_RELATION_UNQUALIFIED_HISTORY'):rt.step('controller')
                            self.assertEqual((rt.ledger.world(),rt.ledger.actors(),rt.verify()['events']),before);continue
                        self.assertEqual(rt.step('controller')['status'],'PERFORMED')
                        a=deepcopy(state(rt));world=rt.ledger.world()[1];matched=(world,a['body'])
                        if same is None:same=matched
                        else:self.assertEqual(matched,same)
                        part=mode in ('partition','reopen','retain');s=read(rt,a);self.assertEqual(partitioned(s),part)
                        self.assertEqual('frustrated' in {x['id'] for x in s.recruited},not part)
                        if part:
                            link,=[q for q in a['links'] if q.get('contextual_revaluations')]
                            rev=link['contextual_revaluations'][0];b=rev['basis'];enc=b['care_authority_encounter']
                            for event in (b['earlier_blocked_event_ref'],rev['event_ref'],*enc['earlier_care_event_refs']):
                                sever=deepcopy(a);sever['evidence_paths']=[p for p in sever['evidence_paths'] if p.get('event')!=event]
                                self.assertFalse(partitioned(read(rt,sever)))
                                self.assertIn('frustrated',{x['id'] for x in read(rt,sever).recruited})
                                self.assertEqual(sever['links'],a['links'])
                            # A changed source sign must not be an active partition either.
                            sever=deepcopy(a);path=next(p for p in sever['evidence_paths'] if p['event']==rev['event_ref']);path['received_enacted_food_power']['source_actor_ref']='third'
                            self.assertFalse(partitioned(read(rt,sever)))
                        self.assertEqual(a,state(rt)) # materialization pure
                        if mode in ('reopen','retain'):
                            ctl['stage']='quiet';rt.step('controller',requested_action='REST')
                            self.assertEqual(rt.step('controller',requested_action='MAINTAIN_PANTRY_GATE')['status'],'PERFORMED')
                            ctl['stage']='second_sanction';self.assertEqual(rt.step('controller')['status'],'PERFORMED')
                            a=state(rt);world=rt.ledger.world()[1];match=(world,a['body'])
                            if second_same is None:second_same=match
                            else:self.assertEqual(match,second_same)
                            part=mode=='retain'
                            link,=[q for q in a['links'] if q.get('contextual_revaluations')]
                            revisions=link['contextual_revaluations']
                            self.assertEqual(len(revisions),1 if part else 2)
                            self.assertEqual(revisions[0],rev)
                            self.assertEqual(partitioned(read(rt,a)),part)
                            if not part:
                                self.assertNotEqual(revisions[1]['event_ref'],rev['event_ref'])
                                self.assertEqual(revisions[1]['previous_relation'],'QUARANTINES_FROM')
                                self.assertEqual(revisions[1]['basis']['previous_contextual_revaluation_event_ref'],rev['event_ref'])
                                sever=deepcopy(a);sever['evidence_paths']=[p for p in sever['evidence_paths'] if p['event']!=revisions[1]['event_ref']]
                                self.assertTrue(partitioned(read(rt,sever)))
                                sever=deepcopy(a);sever['evidence_paths']=[p for p in sever['evidence_paths'] if p['event']!=rev['event_ref']]
                                self.assertFalse(any(q.get('contextual_revaluations') for q in qualified_relation_links(sever)))

                        snapshot=(rt.ledger.world(),rt.ledger.actors());rt.close();rt=runtime(db)
                        self.assertEqual(snapshot,(rt.ledger.world(),rt.ledger.actors()))
                        ctl['stage']='later';later=rt.step('giver');self.assertEqual((later['attempt'],later['status']),('CARE' if part else 'CONTRIBUTE_FOOD_COMMONS','PERFORMED'))
                        self.assertEqual(rt.ledger.world()[1]['sites']['home']['mutual_aid_food'],0. if part else 1.)
                        self.assertEqual(rt.ledger.world()[1]['holdings']['giver']['food'],1. if part else 0.)
                        ctl['stage']='quiet';rt.step('giver',requested_action='REST')
                        ctl['stage']='feed';feed=rt.step('giver');self.assertEqual((feed['attempt'],feed['status']),('FEED','PERFORMED'))
                        a=state(rt);p=next(q for q in a['projects'] if q['id']=='feed_child')
                        self.assertEqual('CONTRIBUTE_FOOD_COMMONS' in p['means'],not part)
                        self.assertEqual(bool(p.get('commons_provisioning_basis')),not part)
                        self.assertEqual(a['performed_feeding_events'][-1]['recipient'],'nadia')
                        self.assertTrue(rt.verify()['valid'])
                        print('H24 relation',mode,'later',later['attempt'],'feed source',a['performed_feeding_events'][-1]['material_food_source'],'means',p['means'],flush=True)
                    finally:rt.close()

if __name__=='__main__':unittest.main()
