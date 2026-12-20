import unittest,tempfile,json
from pathlib import Path
from copy import deepcopy
from test_h04_m1_adult_backfill import AdultBackfill,source
from test_h33_m1_recursive_psychic_reconstitution import RecursiveReconstitution
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.historical_formation import historical_form_standing
from um_sorok_organism.constitution import compose,materialize,actor_access
from um_sorok_organism.types import canonical
from neighbor_runtime import NeighborEncounter
import mii
PRIVATE='The contribution can matter without taking all my available time.'
class Court(unittest.TestCase):
 def arm(self,db,mode):
  fallback=AdultBackfill().provider('formed',[]);ctl={'phase':'idle','origin':None}
  def model(task,p):
   aid=p.get('actor',{}).get('id');phase=ctl['phase']
   if task=='adult_constructor':return fallback.provider.propose(task,p)
   if task=='expression':self.assertNotIn(PRIVATE,canonical(p));return {'task':task,'surface':'An ordinary morning.'}
   if task=='actor_attempt':
    if aid!='parent':return {'task':task,'action':'WAIT'}
    if phase in ('work','later'):
     q=[q for q in p['practical_options'] if q.get('project_id')=='undertaking'];return {'task':task,'practical_option_id':q[0]['option_id']} if q else {'task':task,'action':'WAIT'}
    if phase=='receive':
     q=[q for q in p.get('focal_encounter_options',[]) if q['encounter_kind']=='DIRECTED_VISITOR_SPEECH'];self.assertEqual(len(q),1);return {'task':task,'action':'ORIENT','focal_encounter_id':q[0]['attention_id']}
    return {'task':task,'action':'WAIT'}
   self.assertEqual(task,'development');ex=p['experience'];cs=[]
   if aid=='parent' and phase=='work' and ex['own_action']=='WORK' and ex['status']=='PERFORMED':
    sign=next(c for c in ex['perceived_cues'] if c['kind']=='performed_work');ep=[q for q in p['recent_personally_lived_genesis_witnesses_analyst_only'] if q['experience_ref']==ex['ref']];self.assertEqual(len(ep),1);ctl['origin']=ep[0]['id'];
    direct=mode=='direct';cs=[{'kind':'ADD_FORM','form':{'id':'bridge','kind':'MEDIATOR','content':'A paid morning matters in present life.','cues':['performed_work'],'enables':[] if direct else ['WORK'],'scope':{'locations':['workshop']},'access':'tacit'},'formation_basis':{'experience_ref':ex['ref'],'cue_refs':[sign['id']],'prior_episode_refs':[],'source_form_refs':['formed']},**({'source_links':[{'source_form_ref':'formed','relation':'RECRUITS','direction':'FROM_NEW_FORM'}]} if direct else {'activity_refs':['undertaking']})}]
    if mode!='direct':cs=[]
   if aid=='parent' and phase=='receive' and mode not in ('abstain','direct'):
    sign=next(c for c in ex['perceived_cues'] if c['kind']=='performed_orient');target='formed';
    # Current orient receipt + earlier actual paid work, not a fabricated backfill episode.
    cs=[{'kind':'ADD_FORM','form':{'id':'revision','kind':'MEDIATOR','content':PRIVATE,'cues':['orient'],'enables':[],'scope':{'locations':['workshop']},'access':'tacit'},'formation_basis':{'experience_ref':ex['ref'],'cue_refs':[sign['id']],'prior_episode_refs':['forged-episode' if mode=='forged' else ctl['origin']],'source_form_refs':[target]},'source_links':[{'source_form_ref':target,'relation':'RECRUITS','direction':'FROM_NEW_FORM'}]}]
   return {'task':task,'candidates':cs}
  svc=ValidatingSemanticService(CallbackLLMProvider(model));r=ConstitutiveRuntime(str(db),semantic=svc)
  def actor():return r.ledger.actor('parent')[1]
  def snapshot():return (r.ledger.world(),r.ledger.actors(),r.verify()['events'])
  try:
   r.initialize([('parent','Parent',source())]);self.assertEqual(actor()['lived_genesis_episodes'],[]);self.assertEqual(actor()['practice_exposures'][0]['actual_individual_events'],'NOT_RECONSTRUCTED');self.assertTrue(historical_form_standing(actor(),actor()['forms']['formed']));self.assertEqual(r.step('parent',requested_action='MOVE',object_ref='workshop')['status'],'PERFORMED');r.cue(kind='morning',tags=['morning_arrangement'],location='workshop',lasting_ticks=0);ctl['phase']='work'
   if mode=='unexercised':
    self.assertEqual(r.step('parent',requested_action='WORK')['status'],'PERFORMED')
   else:self.assertEqual(r.step('parent')['status'],'PERFORMED')
   a=actor();self.assertEqual(a['forms']['formed']['origin'],['fictional_init:parent'])
   if mode=='direct':
    f=a['forms']['bridge'];self.assertTrue(historical_form_standing(a,f));self.assertEqual(f['historical_formation']['reconstitutive_target_witnesses'][0]['kind'],'BOUNDED_ADULT_EXERCISED_ORIGIN')
    return {'mode':mode,'direct_standing':True,'forms':len(a['forms']),'projects':len(a['projects'])}
   self.assertNotIn('bridge',a['forms']);ctl['phase']='idle'
   n=NeighborEncounter(r,'visitor',mii_module=mii);n.install_sourcefree_conditions({'grade':'SOURCEFREE_TEST_ONLY','user_conditions':{'workshop':{'light':'lit','sightline':'unobstructed','hearing':True,'sound_path':'audible','legibility':'readable'}},'actor_conditions':{'parent':{'facing':'entrance','visual':True,'light':'lit','sightline':'unobstructed','hearing':True,'sound_path':'audible'}}},request_id='geometry');self.assertEqual(n.contribute('arrive','MOVE',destination='workshop')['status'],'PERFORMED');self.assertEqual(n.contribute('remark','SAY',text='There is time for other things too.',target_actor_ref='parent')['status'],'PERFORMED');ctl['phase']='receive'
   if mode in ('forged','unexercised'):
    before=snapshot()
    with self.assertRaisesRegex(ValueError,'UNKNOWN_PRIOR_EPISODE|UNRELATED_SOURCE_FORM|RECONSTITUTION_TARGET_ORIGIN_NOT_CITED') as err:n.independent_actor_beat('parent')
    self.assertEqual(before,snapshot());return {'mode':mode,'atomic':True,'error':str(err.exception)}
   self.assertEqual(n.independent_actor_beat('parent')['attempt'],'ORIENT');a=actor();self.assertEqual('revision' in a['forms'],mode!='abstain')
   if mode!='abstain':
    f=a['forms']['revision'];self.assertTrue(historical_form_standing(a,f));w=f['historical_formation']['reconstitutive_target_witnesses'][0];self.assertEqual(w['kind'],'BOUNDED_ADULT_EXERCISED_ORIGIN');self.assertEqual(w['used_project_ref'],'undertaking');self.assertEqual(w['actual_use']['episode_ref'],ctl['origin']);self.assertEqual(w['actual_use']['own_status'],'PERFORMED')
    for cut in ('practice','link','path','settlement','option'):
     bad=deepcopy(a)
     if cut=='practice':bad['practice_exposures']=[]
     if cut=='link':bad['activity_links']=[l for l in bad['activity_links'] if not(l.get('source')=='formed' and l.get('target')=='undertaking')]
     if cut=='path':
      for path in bad['evidence_paths']:
       if 'formed' in path.get('pre_event_adult_historical_recruitment_analytic_only',[]):path['pre_event_adult_historical_recruitment_analytic_only']=[]
     if cut=='settlement':
      ev=next(e['event_ref'] for e in bad['lived_genesis_episodes'] if e['id']==ctl['origin']);bad['participation_history']=[p for p in bad['participation_history'] if p.get('event_ref')!=ev]
     if cut=='option':next(e for e in bad['lived_genesis_episodes'] if e['id']==ctl['origin'])['selected_practical_option_ref']='forged-option'
     self.assertFalse(historical_form_standing(bad,bad['forms']['revision']),cut)
   print('H31_SITUATED',mode,[(q['id'],q.get('cues')) for q in r.situated('parent')['recruited']],flush=True);ctl['phase']='later';later=r.step('parent');print('H31_LATER',mode,later['attempt'],later['status'],flush=True);self.assertEqual((later['attempt'],later['status']),('WORK' if mode=='late_direct' else 'WAIT','PERFORMED'));ctl['phase']='idle';self.assertNotIn(PRIVATE,canonical(n.private_surface(n.new_private_profile())));self.assertNotIn(PRIVATE,canonical(r.ledger.world()[1]));self.assertNotIn(PRIVATE,canonical(r.ledger.actor('nadia')[1]));ctl['phase']='idle';n.contribute('leave','LEAVE');s=snapshot();r.close();r=ConstitutiveRuntime(str(db),semantic=svc);self.assertEqual(s,snapshot());
   # Confirm adult backfill remains a distinct, nonreconstructed historical source.
   self.assertTrue(historical_form_standing(actor(),actor()['forms']['formed']));self.assertEqual(len(actor()['projects']),1);self.assertTrue(r.verify()['valid']);return {'mode':mode,'new_form':mode!='abstain','backfill_intact':True,'projects':len(actor()['projects']),'cold':True,'later':later['attempt'],'status':later['status']}
  finally:r.close()
 def test_entrances(self):
  with tempfile.TemporaryDirectory() as d:
   out=[self.arm(Path(d)/(m+'.db'),m) for m in ('direct','late_direct','abstain','forged','unexercised')];print('H31',json.dumps(out,sort_keys=True),flush=True)
if __name__=='__main__':unittest.main()
