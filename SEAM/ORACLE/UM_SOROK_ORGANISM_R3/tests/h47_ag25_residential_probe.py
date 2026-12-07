"""A-G23: plural historical motifs as a single private object without merging their agency.
Actual separately settled encounters and site changes. Controlled hypotheses, fictional actors.
"""
import tempfile,unittest,json,hashlib
from pathlib import Path
from copy import deepcopy
from um_sorok_organism.types import adult,newborn,blank_world,canonical
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.expectation_afterlife import lived_affect_standing
from um_sorok_organism.relational_metabolism import project_affective_motif,affective_motif_origin_standing
from um_sorok_organism.reflective_regulation import private_comparison_standing
from neighbor_runtime import NeighborEncounter
import mii
from test_h46_m2_residential_continuity import housing_world
from test_h40_m2_household_reproduction import act
from test_h43_m2_produced_cultural_life import geometry
from um_sorok_organism.residential_tenure import residence_history, residence_entry_allowed
PRIVATE='Historically distinct ways of relating to ordinary company.'
class DurableAccess(unittest.TestCase):
 def arm(self,db,child,mode,cross=False):
  loss=mode!='retain'; restore=mode in ('funded_restore','renew_restore'); repeat=False; mode0=mode; mode='value'
  aid='nadia' if child else 'mother';op='ORIENT' if child else 'SPEAK';ctl={'phase':'origin','site':'home','part':'A','aff':{},'origin':{},'motifs':{},'offers':[]}
  def cb(task,p):
   who=p.get('actor',{}).get('id');phase=ctl['phase'];site=ctl['site'];part=ctl['part'];origin='origin-'+site;meaning='meaning-'+site
   if task=='expression':
    self.assertNotIn(PRIVATE,canonical(p));return {'task':task,'surface':'An ordinary moment.'}
   if task=='actor_attempt':
    if who=='father' and phase in ('housing','work'):
     wanted='TAKE_RESIDENCE' if phase=='housing' else 'WORK'
     opts=[q for q in p.get('practical_options',[]) if q.get('operation')==wanted and q.get('project_id')==phase]
     self.assertEqual(len(opts),1,(phase,opts));return {'task':task,'practical_option_id':opts[0]['option_id']}
    if who!=aid:return {'task':task,'action':'WAIT'}
    if phase in ('receive','motif','recover','wrong_site'):
     rows=[q for q in p.get('focal_encounter_options',[]) if q['encounter_kind']=='DIRECTED_VISITOR_SPEECH'];
     if phase=='wrong_site' and child and not rows:return {'task':task,'action':'WAIT'}
     self.assertEqual(len(rows),1,(phase, p.get('actor'),p.get('situated',{}).get('attention_frame'),p.get('focal_encounter_options')));return {'task':task,'action':'ORIENT','focal_encounter_id':rows[0]['attention_id']}
    if phase in ('compare','again','last_compare'):
     if mode=='no_comparison':return {'task':task,'action':'WAIT'}
     rows=p.get('private_comparison_options',[]);selected=[]
     for k in ('A','B'):
      opts=[q for q in rows if q.get('affective_motif_object',{}).get('motif_ref')==ctl['motifs'][k]]
      self.assertEqual(len(opts),1,(k,rows));selected.append(opts[0])
     if mode=='generic':
      selected=[q for q in rows if q.get('remembered_content_hypothesis') in ('motif-A','motif-B') and not any(q.get(k) for k in ('affective_motif_object','relation_object','lived_affect_object','affect_ref'))];self.assertEqual(len(selected),2,rows)
     return {'task':task,'action':'WAIT','private_rehearsal_id':selected[0]['rehearsal_id'],'private_rehearsal_companion_id':selected[1]['rehearsal_id'],'private_rehearsal_content':PRIVATE}
    if phase in ('origin','exercise'):
     rows=[q for q in p.get('practical_options',[]) if q.get('project_id')=='ordinary-'+site and q['operation']==op]
     if rows:return {'task':task,'practical_option_id':rows[0]['option_id']}
    return {'task':task,'action':'WAIT'}
   self.assertEqual(task,'development');ex=p['experience'];own=ex.get('own_action');cs=[]
   if who!=aid:return {'task':task,'candidates':[]}
   if phase=='origin' and own==op:
    signs=[q for q in ex['perceived_cues'] if op.lower() in q['tags']];self.assertTrue(signs)
    ep=[q for q in p['recent_personally_lived_genesis_witnesses_analyst_only'] if q['experience_ref']==ex['ref']];self.assertEqual(len(ep),1);ctl['origin'][site]=ep[0]['id']
    cs=[{'kind':'ADD_FORM','form':{'id':origin,'kind':'MEDIATOR','content':'An ordinary occasion at '+site,'cues':[op.lower()],'enables':[op],'scope':{'locations':[site]},'access':'tacit'},'formation_basis':{'experience_ref':ex['ref'],'cue_refs':[q['id'] for q in signs],'prior_episode_refs':[],'source_form_refs':[]},'activity_refs':['ordinary-'+site]}]
   elif phase in ('receive','motif') and own=='ORIENT':
    signs=[q for q in ex['perceived_cues'] if q.get('kind')=='visitor_speech' and 'speech' in q['tags']];self.assertTrue(signs)
    if phase=='receive':
     offers=[b for b in p['historically_possible_lived_affects'] if b['source_kind']=='RECEIVED_SIGN' and b['current_cue_ref'] in {q['id'] for q in signs} and b['object_affect_ref'] is None];self.assertEqual(len(offers),1,offers)
     cs=[{'kind':'ACQUIRE_ACTIVITY_AFFECT','basis':offers[0],'affect_name':'Welcome at '+site,'personal_sense':'Ordinary company at '+site,'course_orientation':'APPROACH'}, {'kind':'ADD_FORM','form':{'id':meaning,'kind':'MEDIATOR','content':'Company makes room for activity at '+site,'cues':['speech'],'enables':[],'scope':{'locations':[site]},'access':'tacit'},'formation_basis':{'experience_ref':ex['ref'],'cue_refs':[q['id'] for q in signs],'prior_episode_refs':[ctl['origin'][site]],'source_form_refs':[origin]},'source_links':[{'source_form_ref':origin,'relation':'RECRUITS','direction':'FROM_NEW_FORM'}]}]
    else:
     ms=[q for q in p['historically_possible_affective_motifs'] if q['kind']=='ACQUIRE_RELATIONAL_MOTIF' and q['basis']['source_forms']==[ctl['aff'][site],origin] and q['basis']['mediated_action']==op];self.assertEqual(len(ms),1,ms);b=ms[0];pos=part=='A'
     cs=[{'kind':'ACQUIRE_RELATIONAL_MOTIF','affective_motif_basis_ref':b['basis_ref'],'motif':{'source_forms':b['basis']['source_forms'],'locations':[site],'cue_terms':[],'effects':[{'kind':'RELATION_MEDIATION','source':ctl['aff'][site],'target':origin,'relation':'SUPPORTS' if pos else 'INHIBITS','mediated_action':op,'polarity':'APPROACH' if pos else 'WITHHOLD'}]}}]
     q=p.get('historically_possible_focal_encounter_memory');self.assertTrue(q);cs.append({'kind':'MEMORY','content':'motif-'+part,'cue_terms':['speech'],'focal_encounter_ref':q['focal_encounter_ref']})
   elif phase=='compare':
    ms=[q for q in p.get('historically_possible_affective_motifs',[]) if q['kind']=='REORGANIZE_RELATIONAL_MOTIF'];affs=[b for b in p.get('historically_possible_lived_affects',[]) if b.get('affective_motif_objects')];expected=0 if mode in ('generic','no_comparison') else (1 if cross else 2);self.assertEqual(len(ms),expected,ms);self.assertEqual(len(affs),int(expected>0),affs);ctl['offers'].append(len(ms))
    if expected:
     self.assertEqual({q['basis']['motif_ref'] for q in ms},{ctl['motifs'][k] for k in (('A',) if cross and site=='home' else ('B',) if cross else ('A','B'))})
     if mode in ('value','both','revA','revB','swap'):
      if mode in ('value','both'):
       b=deepcopy(affs[0]);
       if ctl.get('forge_aff'):b['affective_motif_objects'][0]['motif_ref']='forged'
       cs.append({'kind':'ACQUIRE_ACTIVITY_AFFECT','basis':b,'affect_name':'Concern about opposed patterns','personal_sense':PRIVATE,'course_orientation':'NO_DIRECT_TENDENCY'})
      for q in ms:
       k=next(k for k,v in ctl['motifs'].items() if v==q['basis']['motif_ref'])
       if mode in ('both','swap') or mode=='rev'+k:
        pol='WITHHOLD' if k=='A' else 'APPROACH';cs.append({'kind':'REORGANIZE_RELATIONAL_MOTIF','motif_id':q['basis']['motif_ref'],'affective_motif_revision_basis_ref':'forged' if ctl.get('forge_rev') else q['basis_ref'],'new_relation':'INHIBITS' if pol=='WITHHOLD' else 'SUPPORTS','new_polarity':pol})
   if phase in ('compare','again','last_compare'):
    access=p.get('historically_possible_memory_access_decreases',[])
    self.assertEqual(len(access),0 if mode=='generic' else 2,(phase,access))
    if (phase=='compare' and loss) or (phase=='again' and repeat):
     q=[q for q in access if q['basis']['memory_ref']==ctl['memory_A']];self.assertEqual(len(q),1,q)
     q=deepcopy(q[0])
     if ctl.get('forge_loss'):q['basis']['comparison_ref']='invented'
     cs.append(q)
    # For subsequent comparisons only add a new typed pair affect when not
    # already present. Their independent historical standing is inspected below.
    if phase!='compare':cs=[x for x in cs if x['kind']!='REORGANIZE_RELATIONAL_MOTIF']
    if phase!='compare' and mode!='generic':
     affs=[b for b in p.get('historically_possible_lived_affects',[]) if b.get('affective_motif_objects')]
     self.assertEqual(len(affs),1);cs.append({'kind':'ACQUIRE_ACTIVITY_AFFECT','basis':affs[0],'affect_name':'Later concern about both configurations','personal_sense':PRIVATE+' Later.','course_orientation':'NO_DIRECT_TENDENCY'})
   if phase in ('recover','wrong_site'):
    access=p.get('historically_possible_memory_reaccess',[])
    self.assertEqual(len(access),int(loss and phase=='recover'),(phase,access))
    if access and restore:
     q=deepcopy(access[0]);self.assertEqual(q['basis']['memory_ref'],ctl['memory_A'])
     if ctl.get('forge_restore'):q['basis']['current_attention_id']='invented'
     cs.append(q)
   return {'task':task,'candidates':cs}
  svc=ValidatingSemanticService(CallbackLLMProvider(cb));r=ConstitutiveRuntime(str(db),semantic=svc)
  def a():return r.ledger.actor(aid)[1]
  def cold():
   nonlocal r,n
   snap=(r.ledger.world(),r.ledger.actors());r.close();r=ConstitutiveRuntime(str(db),semantic=svc);self.assertEqual(snap,(r.ledger.world(),r.ledger.actors()));n=NeighborEncounter(r,'visitor',mii_module=mii)
  def speech(k):self.assertEqual(n.contribute(k,'SAY',text='There is time for an ordinary moment.',target_actor_ref=aid)['status'],'PERFORMED')
  def quiet():
   ctl['phase']='quiet';self.assertEqual(n.contribute('leave-'+str(r.ledger.world()[1]['clock']),'LEAVE')['status'],'PERFORMED');r.step('neighbor');r.step('neighbor')
  def arrive():self.assertEqual(n.contribute('enter-'+str(r.ledger.world()[1]['clock']),'MOVE',destination=ctl['site'])['status'],'PERFORMED')
  def origin(site):
   ctl.update(phase='origin',site=site);r.cue(kind='ordinary_occasion',tags=['first_'+site],location=site,lasting_ticks=2);self.assertEqual(r.step(aid)['attempt'],op);ctl['phase']='quiet';r.step('neighbor');r.step('neighbor')
   arrive();speech('receive-'+site);ctl['phase']='receive';self.assertEqual(n.independent_actor_beat(aid)['attempt'],'ORIENT');fs=[f for f in a()['forms'].values() if f.get('lived_affect') and f['lived_affect']['basis']['location']==site];self.assertEqual(len(fs),1);ctl['aff'][site]=fs[0]['id']
  def acquire(k):
   ctl.update(phase='motif',part=k);speech('motif-'+k);self.assertEqual(n.independent_actor_beat(aid)['attempt'],'ORIENT');m=a()['relational_motifs'][-1];ctl['motifs'][k]=m['id'];self.assertTrue(affective_motif_origin_standing(a(),m))
  def travel(site):
   ctl.update(phase='quiet',site=site);self.assertEqual(r.step(aid,requested_action='MOVE',object_ref=site)['status'],'PERFORMED');cold()
  def situation():
   p=r.situated(aid);cur=[q for q in p['currents'] if q['kind']=='RELATIONALLY_MEDIATED_ACTION_CURRENT' and q.get('motif_ref') in ctl['motifs'].values()];return sorted((next(k for k,v in ctl['motifs'].items() if v==q['motif_ref']),q['polarity']) for q in cur),p
  def enact(k,exp):
   arrive();speech('exercise-'+k);ctl['phase']='exercise';cur,p=situation();actual=r.step(aid)['attempt'];self.assertEqual(actual,exp,(cur,p['antagonisms']));return cur,actual,p['antagonisms']
  try:
   world,people=housing_world();world['residential_tenure_terms']['home-tenure'].update(duration=90,interval=30)
   person=next(x for x in people if x['id']==aid)
   if child:person['age_days']=4*365;person['body'].update(language=.65,motor=.65,sensor=.7,nutrition=.99,rest=.99)
   else:person['body'].update(nutrition=.99,rest=.99)
   person['projects'] += [{'id':'ordinary-'+site,'object':'ordinary activity at '+site,'means':[op],'cue_terms':['first_'+site],'contextual_only':True,'status':'active'} for site in ('home','workshop')]
   father=next(x for x in people if x['id']=='father');father['projects'].append({'id':'housing','object':'secure household residence','means':['TAKE_RESIDENCE'],'residential_tenure_ref':'home-tenure','status':'active'})
   r.ledger.initialize(world,people);n=NeighborEncounter(r,'visitor',mii_module=mii);geometry(n,people)
   self.assertEqual(act(r,'mother','CONTRIBUTE_HOUSEHOLD_CASH')['status'],'PERFORMED');ctl['phase']='housing';self.assertEqual(r.step('father')['status'],'PERFORMED');lease=residence_history(r.ledger.world()[1])[1]['home-tenure']['lease'];cash=sum(r.ledger.world()[1]['accounts'].values());ctl['phase']='quiet'
   origin('home');acquire('A')
   if cross:quiet();travel('workshop');origin('workshop')
   acquire('B');quiet();cold();before=deepcopy(a());pre=hashlib.sha256(canonical(r.ledger.world()[1]).encode()).hexdigest();ctl['phase']='compare'
   ctl['memory_A']=next(m['id'] for m in a()['memories'] if m['content']=='motif-A')
   ctl['memory_B']=next(m['id'] for m in a()['memories'] if m['content']=='motif-B')
   def memory(k,actor=None):return next(m for m in (a() if actor is None else actor)['memories'] if m['id']==ctl['memory_'+k])
   def options(actor=None):
    from um_sorok_organism.reflective_regulation import offer_private_rehearsals
    return offer_private_rehearsals(a() if actor is None else actor,r.ledger.world()[1]['clock'],ctl['site'],['WAIT','ORIENT'],comparison=True)
   def offered(k,actor=None):return any(q['memory_ref']==ctl['memory_'+k] for q in options(actor))
   if loss:
    ctl['forge_loss']=True;snap=(r.ledger.world(),r.ledger.actors(),r.verify()['events'])
    with self.assertRaisesRegex(ValueError,'MEMORY_ACCESS_DECREASE_UNQUALIFIED_HISTORY'):r.step(aid)
    self.assertEqual(snap,(r.ledger.world(),r.ledger.actors(),r.verify()['events']));ctl['forge_loss']=False
   if mode in ('value','both'):
    ctl['forge_aff']=True;snap=(r.ledger.world(),r.ledger.actors(),r.verify()['events'])
    with self.assertRaisesRegex(ValueError,'LIVED_AFFECT_UNISSUED_HISTORY'):r.step(aid)
    self.assertEqual(snap,(r.ledger.world(),r.ledger.actors(),r.verify()['events']));ctl['forge_aff']=False
   if mode in ('both','revB') or mode=='revA' and not cross:
    ctl['forge_rev']=True;snap=(r.ledger.world(),r.ledger.actors(),r.verify()['events'])
    with self.assertRaisesRegex(ValueError,'AFFECTIVE_MOTIF_REVISION_UNISSUED'):r.step(aid)
    self.assertEqual(snap,(r.ledger.world(),r.ledger.actors(),r.verify()['events']));ctl['forge_rev']=False
   self.assertEqual(r.step(aid)['attempt'],'WAIT');after=a();self.assertEqual(before['projects'],after['projects']);self.assertTrue(all(after['forms'][k]==v for k,v in before['forms'].items()));fs=[f for f in after['forms'].values() if f.get('lived_affect',{}).get('basis',{}).get('affective_motif_objects')];self.assertEqual(len(fs),int(mode in ('value','both')))
   def polarity(k):return project_affective_motif(a(),next(m for m in a()['relational_motifs'] if m['id']==ctl['motifs'][k]))['effects'][0]['polarity']
   A='WITHHOLD' if mode in ('revA','both','swap') and not cross else 'APPROACH';B='APPROACH' if mode in ('revB','both','swap') else 'WITHHOLD';self.assertEqual((polarity('A'),polarity('B')),(A,B))
   if fs:
    self.assertTrue(lived_affect_standing(after,fs[0]));bad=deepcopy(after);bad['relational_motifs']=[m for m in bad['relational_motifs'] if m['id']!=ctl['motifs']['A']];self.assertFalse(lived_affect_standing(bad,fs[0]))
   for m in after['relational_motifs']:
    if m.get('motif_history'):
     rev=m['motif_history'][-1]['affective_motif_revision'];bad=deepcopy(after);bad['evidence_paths']=[q for q in bad['evidence_paths'] if q['event']!=rev['basis']['event_ref']];self.assertEqual(project_affective_motif(bad,m)['effects'][0]['polarity'],m['affective_motif_origin']['base']['effects'][0]['polarity'])
   self.assertEqual(memory('A')['status'],'ACTOR_INACCESSIBLE' if loss else 'ACTOR_ACCESSIBLE');self.assertEqual(offered('A'),not loss);self.assertTrue(offered('B'))
   first_pair=fs[0] if fs else None
   # Actual independent contribution from selected paid work supports or fails to support tenure.
   ctl['phase']='quiet';old=a();old_m=deepcopy(memory('A'));old_motifs=deepcopy(old['relational_motifs']);old_paths=deepcopy(old['evidence_paths']);old_episodes=deepcopy(old['lived_genesis_episodes'])
   funded=mode0 in ('funded_restore','retain');renew=mode0 in ('renew_restore','renew_decline')
   ctl['phase']='work';self.assertEqual(r.step('father')['attempt'],'WORK');ctl['phase']='quiet'
   if funded:
    self.assertEqual(r.step('father',requested_action='MOVE',object_ref='home')['status'],'PERFORMED');self.assertEqual(act(r,'father','CONTRIBUTE_HOUSEHOLD_CASH')['status'],'PERFORMED');self.assertEqual(r.step('father',requested_action='MOVE',object_ref='workshop')['status'],'PERFORMED')
   self.assertEqual(a()['evidence_paths'][:len(old_paths)],old_paths);self.assertEqual(a()['lived_genesis_episodes'][:len(old_episodes)],old_episodes);old_paths=deepcopy(a()['evidence_paths']);old_episodes=deepcopy(a()['lived_genesis_episodes']);due=residence_history(r.ledger.world()[1])[1]['home-tenure']['next_due'];self.assertLess(r.ledger.world()[1]['clock'],due)
   while r.ledger.world()[1]['clock']<due:r.advance_to_discontinuity(horizon=due-r.ledger.world()[1]['clock'],processes=[])
   state=residence_history(r.ledger.world()[1])[1]['home-tenure']['status'];self.assertEqual(state,'ACTIVE' if funded else 'UNFUNDED_LAPSE');self.assertEqual(a()['evidence_paths'],old_paths);self.assertEqual(a()['lived_genesis_episodes'],old_episodes);self.assertEqual(memory('A'),old_m);self.assertEqual(a()['relational_motifs'],old_motifs);self.assertTrue(lived_affect_standing(a(),first_pair));self.assertEqual(r.ledger.world()[1]['positions']['nadia'],'home')
   cold();self.assertEqual(offered('A'),not loss);self.assertTrue(offered('B'));self.assertEqual(residence_entry_allowed(r.ledger.world()[1],'visitor','home'),funded)
   # A blocked entrance creates neither a personally received speech nor automatic access.
   entry=n.contribute('initial-return','MOVE',destination='home');self.assertEqual(entry['status'],'PERFORMED' if funded else 'BLOCKED');self.assertEqual(offered('A'),not loss)
   if renew:
    self.assertEqual(act(r,'mother','CONTRIBUTE_HOUSEHOLD_CASH')['status'],'PERFORMED');ctl['phase']='housing';self.assertEqual(r.step('father')['status'],'PERFORMED');ctl['phase']='quiet';self.assertEqual(residence_history(r.ledger.world()[1])[1]['home-tenure']['status'],'ACTIVE');self.assertNotEqual(residence_history(r.ledger.world()[1])[1]['home-tenure']['lease']['id'],lease['id']);self.assertEqual(offered('A'),not loss);self.assertEqual(n.contribute('new-return','MOVE',destination='home')['status'],'PERFORMED')
   # Same location and revived access to dwelling are not revived access to a memory.
   self.assertEqual(offered('A'),not loss)
   if funded or renew:
    ctl['phase']='recover';speech('new-actual-receipt');self.assertEqual(n.independent_actor_beat(aid)['attempt'],'ORIENT');self.assertEqual(offered('A'),not loss or restore)
   else:
    ctl['phase']='quiet';self.assertFalse(r.ledger.world()[1]['neighbor_users']['visitor']['present']);self.assertFalse(offered('A'))
   self.assertTrue(lived_affect_standing(a(),first_pair));self.assertEqual(polarity('A'),A);self.assertEqual(polarity('B'),B);self.assertEqual(r.ledger.world()[1]['positions']['nadia'],'home');self.assertAlmostEqual(sum(r.ledger.world()[1]['accounts'].values()),cash);self.assertNotIn(PRIVATE,canonical(r.ledger.world()));self.assertNotIn(PRIVATE,canonical(r.ledger.actor('neighbor')));self.assertTrue(r.verify()['valid'])
   access_end=offered('A');tr=memory('A').get('accessibility_transitions',[])
   if restore:
    self.assertEqual([t['kind'] for t in tr],['ACCESS_DECREASE','ACCESS_RESTORE']);bad=deepcopy(a());bad['evidence_paths']=[p for p in bad['evidence_paths'] if p['event']!=tr[-1]['event_ref']];self.assertFalse(offered('A',bad));self.assertTrue(lived_affect_standing(bad,first_pair))
   cold();self.assertEqual(offered('A'),access_end);print('RESULT',json.dumps({'actor':aid,'mode':mode0,'prior_tenure':state,'renewed':renew,'entry':entry['status'],'access_end':access_end,'transitions':[t['kind'] for t in tr],'old_pair_standing':True,'polarities':[A,B],'pre_world':pre,'pre_body':before['body']},sort_keys=True),flush=True)
  finally:r.close()
 def test_plural(self):
  with tempfile.TemporaryDirectory() as d:
   for child in (False,True):
    for mode in ('funded_restore','lapse','renew_restore','renew_decline','retain'):
     with self.subTest(child=child,mode=mode):self.arm(Path(d)/f'{child}-{mode}',child,mode,mode=='cross')
if __name__=='__main__':unittest.main()
