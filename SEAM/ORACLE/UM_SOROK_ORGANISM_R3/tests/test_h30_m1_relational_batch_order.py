"""MINE-B BG10 independent court, adopted as M1 regression.
Original evidence: #1461 comment 7465419461, archive SHA256
95574f0a966f8cb235955fd4749e9f9cf4878dbf9900583dd08d0741d674b90c.
Controlled sourcefree H24 court; actual history.
Uses R65 setup and H24 policy/history. No mutations of live ledger.
Detached severance only checks materialization; no scientific/live grade.
"""
import tempfile, shutil, json, sys, unittest
from pathlib import Path
from copy import deepcopy
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import CallbackLLMProvider, ValidatingSemanticService
from um_sorok_organism.constitution import materialize, actor_access, compose
from um_sorok_organism.relational_metabolism import qualified_relation_links, care_authority_revision_standing
from um_sorok_organism.development import InvalidDevelopment
from test_contradictory_life_campaign_r65 import setup, options, selection, forms

# Explicit checks remain operative under -O.
def need(ok, label):
    if not ok: raise RuntimeError(label)

def run():
    ctl={'stage':'care','mode':'none','formed':False,'blocked':False,'rid':None}
    def policy(task,p):
        if task=='expression':return {'task':task,'surface':'Ordinary life.'}
        aid=p['actor']['id'];stage=ctl['stage']; mode=ctl['mode']
        if task=='actor_attempt':
            if p.get('requesting_actor') is not None:return {'task':task,'action':'REFUSE'}
            if aid=='controller' and stage in ('sanction','second_sanction'):
                return selection(task,options(p,'SANCTION_PANTRY_ACCESS','enforce')[0])
            if aid=='giver':
                if stage=='care':return selection(task,options(p,'CARE','care_controller')[0])
                if stage in ('blocked','feed'):return selection(task,options(p,'FEED','feed_child')[0])
                if stage=='later':
                    if 'frustrated' in forms(p['situated']):return selection(task,options(p,'CONTRIBUTE_FOOD_COMMONS')[0])
                    return selection(task,options(p,'CARE','care_controller')[0])
            return {'task':task,'action':'WAIT'}
        out=[]
        if aid=='giver':
            if stage=='care':
                if not ctl['formed']:
                    out.append({'kind':'ADD_FORM','form':{'id':'caring','kind':'RELATIONAL_INVESTMENT','cues':['controller'],'enables':['CARE']}});ctl['formed']=True
                out+=p.get('historically_possible_care_practices',[])
            if stage=='blocked' and not ctl['blocked']:
                out.append({'kind':'ADD_FORM','form':{'id':'frustrated','kind':'RELATIONAL_INVESTMENT','cues':['performed_feed'],'enables':['ORIENT']}})
                out.extend({'kind':'LINK_FORMS','source':'caring','target':'frustrated','relation':rel,'contexts':[]} for rel in ('RECRUITS','SUPPORTS'));ctl['blocked']=True
            if stage=='sanction':
                q=deepcopy(next(x for x in p['historically_possible_care_authority_revaluations'] if x['lived_care_authority_basis']['previous_situated_relation']=='RECRUITS'))
                rid=q['relation_id'];ctl['rid']=rid
                local={'kind':'REVALUE_RELATION','relation_id':rid,'lived_care_authority_basis':q['lived_care_authority_basis'],'new_relation':'QUARANTINES_FROM','interpretive_hypothesis':'The obstruction of feeding need not determine how I meet this person.'}
                generic={'kind':'REVALUE_RELATION','relation_id':rid,'new_relation':'SUPPORTS'}
                if mode=='local_generic':out.extend([local,generic])
                elif mode=='generic_local_issued':out.extend([generic,local])
                elif mode=='generic_local_qualified':
                    # Propose expected prior relation after the earlier candidate in the same batch.
                    # Admission must independently qualify it; no direct state mutation.
                    local['lived_care_authority_basis']['previous_situated_relation']='SUPPORTS'
                    out.extend([generic,local])
                elif mode=='generic_only':out.append(generic)
                elif mode in ('local_only','local_then_later_generic','forge_local'):
                    if mode=='forge_local':local['lived_care_authority_basis']['earlier_blocked_event_ref']='invented'
                    out.append(local)
            if stage=='second_sanction' and mode=='local_then_later_generic':
                out.append({'kind':'REVALUE_RELATION','relation_id':ctl['rid'],'new_relation':'SUPPORTS'})
            if stage=='feed':out+=p.get('historically_possible_commons_provisioning_reorganizations',[])
        return {'task':task,'candidates':out}
    svc=ValidatingSemanticService(CallbackLLMProvider(policy))
    def rt(db):return ConstitutiveRuntime(str(db),semantic=svc)
    def state(r):return r.ledger.actor('giver')[1]
    def examine(r,a):
        w=r.ledger.world()[1];s=compose(materialize(a,w),actor_access(a,w));
        return {'partition':any(x.get('kind')=='CONTEXTUAL_ASSOCIATIVE_PARTITION' for x in s.currents),'frustrated':'frustrated' in {x['id'] for x in s.recruited}}
    def evidence(r):
        a=state(r);link=next(x for x in a['links'] if x.get('id')==ctl['rid']);revs=link.get('contextual_revaluations',[]);pr=next(x for x in qualified_relation_links(a) if x.get('id')==ctl['rid']);row={**examine(r,a),'raw_revisions':len(revs),'qualified_revisions':len(pr.get('contextual_revaluations',[])),'general_relation':link['relation'],'revision_previous':[x['previous_relation'] for x in revs],'general_history':[x['relation'] for x in link.get('relational_history',[])],'exact_same_event':bool(revs and any(x['event']==revs[-1]['event_ref'] for x in link.get('relational_history',[]))),'individual_source_standing':[care_authority_revision_standing(a,link,x) for x in revs]}
        if revs:
            # Only a detached read-side source cut, preserve raw history.
            b=deepcopy(a);b['evidence_paths']=[p for p in b['evidence_paths'] if p.get('event')!=revs[-1]['event_ref']];row['detached_source_severance']=examine(r,b);need(b['links']==a['links'],'raw history mutated');need(state(r)==a,'materialization mutated actor')
        return row
    rows={};matched1=None;matched2=None
    with tempfile.TemporaryDirectory() as d:
        root=Path(d);base=root/'base.db';r=rt(base)
        try:
            src=setup(r)
            for _ in range(2):
                need(r.step('giver')['status']=='PERFORMED','care');r.step('giver',requested_action='REST')
            ctl['stage']='quiet';r.step('controller',requested_action='INSPECT',object_ref=src['notice_ref']);need(r.step('controller',requested_action='INSTALL_PANTRY_GATE')['status']=='PERFORMED','gate')
            ctl['stage']='blocked';need(r.step('giver')['status']=='BLOCKED','block')
            ctl['stage']='quiet';r.step('giver',requested_action='MOVE',object_ref='workshop');need(r.step('giver',requested_action='BUY_FOOD')['status']=='PERFORMED','buy');r.step('giver',requested_action='MOVE',object_ref='home');r.step('giver',requested_action='REST');r.step('controller',requested_action='REST');need(r.step('controller',requested_action='MAINTAIN_PANTRY_GATE')['status']=='PERFORMED','maintain');need(r.ledger.world()[1]['holdings']['giver']['food']==1.,'food');need(r.verify()['valid'],'base ledger')
        finally:r.close()
        for mode in ('none','generic_only','local_only','local_generic','generic_local_issued','generic_local_qualified','local_then_later_generic','forge_local'):
            db=root/(mode+'.db');shutil.copyfile(base,db);r=rt(db);ctl.update(mode=mode,stage='sanction',rid=None);row={};rows[mode]=row
            try:
                before=(r.ledger.world(),r.ledger.actors(),r.verify()['events'])
                try:res=r.step('controller')
                except InvalidDevelopment as e:
                    row.update(admitted=False,refusal=str(e),atomic_rollback=(r.ledger.world(),r.ledger.actors(),r.verify()['events'])==before);need(row['atomic_rollback'],'non-atomic refusal');continue
                need(res['status']=='PERFORMED','sanction');row['admitted']=True
                match=(r.ledger.world()[1],state(r)['body']);
                if matched1 is None:matched1=match
                else:need(match==matched1,'first sanction world/body unmatched')
                row['first']=evidence(r)
                ctl['stage']='quiet';r.step('controller',requested_action='REST');need(r.step('controller',requested_action='MAINTAIN_PANTRY_GATE')['status']=='PERFORMED','maintain2');ctl['stage']='second_sanction';need(r.step('controller')['status']=='PERFORMED','sanction2')
                match=(r.ledger.world()[1],state(r)['body'])
                if matched2 is None:matched2=match
                else:need(match==matched2,'second sanction world/body unmatched')
                row['second']=evidence(r);snap=(r.ledger.world(),r.ledger.actors());r.close();r=rt(db);need(snap==(r.ledger.world(),r.ledger.actors()),'cold mismatch');row['cold']=evidence(r);need(row['cold']==row['second'],'cold projection mismatch')
                ctl['stage']='later';later=r.step('giver');row['actual_later']=[later['attempt'],later['status']];need(later['status']=='PERFORMED','later');row['food_after_later']={'commons':r.ledger.world()[1]['sites']['home']['mutual_aid_food'],'giver':r.ledger.world()[1]['holdings']['giver']['food']};ctl['stage']='quiet';r.step('giver',requested_action='REST');ctl['stage']='feed';feed=r.step('giver');need((feed['attempt'],feed['status'])==('FEED','PERFORMED'),'feed');a=state(r);row['feed_source']=a['performed_feeding_events'][-1]['material_food_source'];row['recipient']=a['performed_feeding_events'][-1]['recipient'];row['means']=next(q for q in a['projects'] if q['id']=='feed_child')['means'];need(r.verify()['valid'],'ledger integrity')
            finally:r.close()
    return rows

class RelationalBatchOrder(unittest.TestCase):
    def test_independent_bg10_ordering_conserved(self):
        rows=run()
        for mode in ('local_generic','local_only','local_then_later_generic','generic_local_qualified'):
            row=rows[mode]
            self.assertTrue(row['admitted']);self.assertTrue(row['cold']['partition'],mode)
            self.assertFalse(row['cold']['detached_source_severance']['partition'],mode)
            self.assertEqual(row['actual_later'],['CARE','PERFORMED'])
            self.assertEqual(row['feed_source'],'GIVER_HELD_FOOD')
        for mode in ('none','generic_only'):
            self.assertFalse(rows[mode]['cold']['partition'])
            self.assertEqual(rows[mode]['feed_source'],'MUTUAL_AID_FOOD')
        for mode in ('forge_local','generic_local_issued'):
            self.assertFalse(rows[mode]['admitted']);self.assertTrue(rows[mode]['atomic_rollback'])
        print('BG10 eight matched arms',json.dumps(rows,sort_keys=True),flush=True)

if __name__=='__main__':unittest.main()
