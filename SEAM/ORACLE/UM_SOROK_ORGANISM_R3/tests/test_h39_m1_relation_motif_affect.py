"""Continuing adult/child actual affect, motif, private comparison, and activity.
Controlled semantic proposals; no live-provider or human trial claim."""
import tempfile,unittest,json,hashlib,sys
from pathlib import Path
root=Path(__file__).resolve().parents[4]
sys.path.insert(0,str(root/'WORKER_RETURNS'/'SOROK-P6-ONE-LIVING-HOUSE-R1'))
sys.path.insert(0,str(root/'SEAM'/'NEIGHBORMULCH'))
from pathlib import Path
from copy import deepcopy
from um_sorok_organism.types import adult,newborn,blank_world,canonical
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.expectation_afterlife import lived_affect_standing
from um_sorok_organism.relational_metabolism import project_affective_motif,affective_motif_origin_standing
from um_sorok_organism.historical_formation import historical_form_standing
from um_sorok_organism.reflective_regulation import private_comparison_standing
from neighbor_runtime import NeighborEncounter
import mii

class RelationMotifAsAffect(unittest.TestCase):
 def arm(self,db,child,mode):
  aid='nadia' if child else 'parent';op='ORIENT' if child else 'SPEAK';ctl={'phase':'origin'}
  secret='Private affect of ordinary welcome';motifsecret='Private comparison of welcome and earlier experience'
  def generic(q):return q.get('affect_ref') is None and not any(q.get(k) for k in ('relation_object','lived_affect_object','affective_motif_object'))
  def cb(task,p):
   who=p.get('actor',{}).get('id');phase=ctl['phase']
   if task=='expression':
    self.assertNotIn(secret,canonical(p));self.assertNotIn(motifsecret,canonical(p));self.assertNotIn('Unease about how company changes activity',canonical(p));self.assertNotIn('I feel differently about my earlier relation to company',canonical(p));return {'task':task,'surface':'An ordinary moment.'}
   if task=='actor_attempt':
    if who!=aid:return {'task':task,'action':'WAIT'}
    if phase in ('receive','motif'):
     rows=[q for q in p.get('focal_encounter_options',[]) if q['encounter_kind']=='DIRECTED_VISITOR_SPEECH'];self.assertEqual(len(rows),1,rows);return {'task':task,'action':'ORIENT','focal_encounter_id':rows[0]['attention_id']}
    if phase in ('compare-affect','compare-motif','compare-again','compare-relation'):
     rows=p.get('private_comparison_options',[])
     if phase=='compare-relation':prim=[q for q in rows if q.get('relation_object',{}).get('source_form_ref')=='meaning']
     elif phase=='compare-affect':prim=[q for q in rows if q.get('lived_affect_object',{}).get('form_ref')==ctl['aff']]
     else:prim=[q for q in rows if q.get('affective_motif_object',{}).get('motif_ref')==ctl['motif']]
     self.assertEqual(len(prim),1,(phase,rows));comp=[q for q in rows if generic(q) and q['remembered_content_hypothesis']=='earlier own activity'];self.assertEqual(len(comp),1,rows)
     if phase in ('compare-motif','compare-again') and mode=='no_comparison':return {'task':task,'action':'WAIT'}
     if phase in ('compare-motif','compare-again') and mode=='generic':
      prim=[q for q in rows if generic(q) and q['remembered_content_hypothesis']=='motif occasion'];self.assertEqual(len(prim),1,rows)
     return {'task':task,'action':'WAIT','private_rehearsal_id':prim[0]['rehearsal_id'],'private_rehearsal_companion_id':comp[0]['rehearsal_id'],'private_rehearsal_content':motifsecret}
    if phase in ('origin','exercise'):
     rows=[q for q in p.get('practical_options',[]) if q.get('project_id')=='ordinary' and q['operation']==op]
     if rows:return {'task':task,'practical_option_id':rows[0]['option_id']}
    return {'task':task,'action':'WAIT'}
   self.assertEqual(task,'development');ex=p['experience'];own=ex.get('own_action');cs=[]
   if who!=aid:return {'task':task,'candidates':[]}
   if phase=='origin' and own==op:
    signs=[q for q in ex['perceived_cues'] if op.lower() in q['tags']];self.assertTrue(signs)
    ep=[q for q in p['recent_personally_lived_genesis_witnesses_analyst_only'] if q['experience_ref']==ex['ref']];self.assertEqual(len(ep),1);ctl['origin']=ep[0]['id']
    cs=[{'kind':'ADD_FORM','form':{'id':'origin','kind':'MEDIATOR','content':'An ordinary occasion','cues':[op.lower()],'enables':[op],'scope':{'locations':['home']},'access':'tacit'},'formation_basis':{'experience_ref':ex['ref'],'cue_refs':[q['id'] for q in signs],'prior_episode_refs':[],'source_form_refs':[]},'activity_refs':['ordinary']},{'kind':'MEMORY','content':'earlier own activity','cue_terms':[op.lower()]}]
   elif phase in ('receive','motif') and own=='ORIENT':
    signs=[q for q in ex['perceived_cues'] if q.get('kind')=='visitor_speech' and 'speech' in q['tags']];self.assertTrue(signs)
    offers=[b for b in p['historically_possible_lived_affects'] if (phase=='motif' or b['current_cue_ref'] in {q['id'] for q in signs}) and b['object_affect_ref']==(None if phase=='receive' else ctl['aff'])];self.assertEqual(len(offers),1,(phase,p['historically_possible_lived_affects'],[q['id'] for q in p['selected_constitution']['recruited']]))
    cs=[{'kind':'ACQUIRE_ACTIVITY_AFFECT','basis':offers[0],'affect_name':'welcome' if phase=='receive' else 'ambivalent welcome','personal_sense':secret if phase=='receive' else 'Feeling differently about that welcome','course_orientation':'APPROACH' if phase=='receive' else 'WITHHOLD'}]
    if phase=='receive':
     cs.append({'kind':'ADD_FORM','form':{'id':'meaning','kind':'MEDIATOR','content':'Company makes room for activity','cues':['speech'],'enables':[],'scope':{'locations':['home']},'access':'tacit'},'formation_basis':{'experience_ref':ex['ref'],'cue_refs':[q['id'] for q in signs],'prior_episode_refs':[ctl['origin']],'source_form_refs':['origin']},'source_links':[{'source_form_ref':'origin','relation':'RECRUITS','direction':'FROM_NEW_FORM'}]})
    else:
     ms=[q for q in p['historically_possible_affective_motifs'] if q['kind']=='ACQUIRE_RELATIONAL_MOTIF' and q['basis']['source_forms']==[ctl['aff'],'origin'] and q['basis']['mediated_action']==op];self.assertEqual(len(ms),1,p['historically_possible_affective_motifs']);b=ms[0]
     cs.append({'kind':'ACQUIRE_RELATIONAL_MOTIF','affective_motif_basis_ref':b['basis_ref'],'motif':{'source_forms':b['basis']['source_forms'],'locations':['home'],'cue_terms':[],'effects':[{'kind':'RELATION_MEDIATION','source':ctl['aff'],'target':'origin','relation':'SUPPORTS','mediated_action':op,'polarity':'APPROACH'}]}})
    q=p.get('historically_possible_focal_encounter_memory');self.assertTrue(q);cs.append({'kind':'MEMORY','content':'affect occasion' if phase=='receive' else 'motif occasion','cue_terms':['speech'],'focal_encounter_ref':q['focal_encounter_ref']})
   elif phase=='compare-relation':
    offers=[b for b in p['historically_possible_lived_affects'] if b['source_kind']=='PRIVATE_COMPARISON' and (b.get('relation_object') or {}).get('source_form_ref')=='meaning'];self.assertEqual(len(offers),1,p['historically_possible_lived_affects']);cs=[{'kind':'ACQUIRE_ACTIVITY_AFFECT','basis':offers[0],'affect_name':'uneasy welcome','personal_sense':'Unease about how company changes activity','course_orientation':'NO_DIRECT_TENDENCY'}]
   elif phase=='compare-affect':
    offers=[b for b in p['historically_possible_lived_affects'] if b['source_kind']=='PRIVATE_COMPARISON' and b['object_affect_ref']==ctl['aff']];self.assertEqual(len(offers),1,p['historically_possible_lived_affects']);cs=[{'kind':'ACQUIRE_ACTIVITY_AFFECT','basis':offers[0],'affect_name':'concern about welcome','personal_sense':'Ambivalence about earlier welcome','course_orientation':'NO_DIRECT_TENDENCY'}]
   elif phase in ('compare-motif','compare-again'):
    ms=[q for q in p['historically_possible_affective_motifs'] if q['kind']=='REORGANIZE_RELATIONAL_MOTIF'];self.assertEqual(len(ms),int(mode not in ('generic','no_comparison')),ms)
    if mode in ('change','twice','revision_only'):
     cs=[{'kind':'REORGANIZE_RELATIONAL_MOTIF','motif_id':ctl['motif'],'affective_motif_revision_basis_ref':'forged' if ctl.get('forge') else ms[0]['basis_ref'],'new_relation':'INHIBITS' if phase=='compare-motif' else 'SUPPORTS','new_polarity':'WITHHOLD' if phase=='compare-motif' else 'APPROACH'}]
    if mode not in ('generic','no_comparison'):
     affs=[b for b in p.get('historically_possible_lived_affects',[]) if b['source_kind']=='PRIVATE_COMPARISON' and (b.get('affective_motif_object') or {}).get('motif_ref')==ctl['motif']];self.assertEqual(len(affs),1,p.get('historically_possible_lived_affects',[]))
     if mode in ('change','twice','value_only'):
      basis=deepcopy(affs[0]);
      if ctl.get('forge_affect'):basis['affective_motif_object']['motif_ref']='forged-motif'
      cs.append({'kind':'ACQUIRE_ACTIVITY_AFFECT','basis':basis,'affect_name':'Concern about this relational pattern','personal_sense':'I feel differently about my earlier relation to company','course_orientation':'WITHHOLD'})
   return {'task':task,'candidates':cs}
  svc=ValidatingSemanticService(CallbackLLMProvider(cb));r=ConstitutiveRuntime(str(db),semantic=svc)
  def a():return r.ledger.actor(aid)[1]
  def forms():return [f for f in a()['forms'].values() if f.get('lived_affect')]
  def cold():
   nonlocal r,n
   snap=(r.ledger.world(),r.ledger.actors());r.close();r=ConstitutiveRuntime(str(db),semantic=svc);self.assertEqual(snap,(r.ledger.world(),r.ledger.actors()));n=NeighborEncounter(r,'visitor',mii_module=mii)
  try:
   person=newborn(aid,'Nadia') if child else adult(aid,'Parent')
   if child:person['age_days']=4*365;person['body'].update(language=.65,motor=.65,sensor=.7)
   person['projects']=[{'id':'ordinary','object':'ordinary expression or exploration','means':[op],'cue_terms':['first_occasion'],'contextual_only':True,'status':'active'}]
   r.ledger.initialize(blank_world(),[person,adult('other','Other')]);r.cue(kind='ordinary_occasion',tags=['first_occasion'],lasting_ticks=2);self.assertEqual(r.step(aid)['attempt'],op)
   ctl['phase']='quiet';r.step('other');r.step('other');n=NeighborEncounter(r,'visitor',mii_module=mii);n.install_sourcefree_conditions({'grade':'SOURCEFREE_TEST_ONLY','user_conditions':{'home':{'light':'lit','sightline':'unobstructed','hearing':True,'sound_path':'audible','legibility':'readable'}},'actor_conditions':{who:{'facing':'entrance','visual':True,'light':'lit','sightline':'unobstructed','hearing':True,'sound_path':'audible'} for who in (aid,'other')}},request_id='geometry')
   self.assertEqual(n.contribute('enter','MOVE',destination='home')['status'],'PERFORMED')
   def speech(k):self.assertEqual(n.contribute(k,'SAY',text='There is time for an ordinary moment.',target_actor_ref=aid)['status'],'PERFORMED')
   speech('first');ctl['phase']='receive';self.assertEqual(n.independent_actor_beat(aid)['attempt'],'ORIENT');self.assertEqual(len(forms()),1);ctl['aff']=forms()[0]['id'];self.assertTrue(lived_affect_standing(a(),forms()[0]));self.assertEqual(forms()[0]['enables'],[])
   speech('second');print('PRE',[(q['id'],q.get('cues')) for q in r.situated(aid)['recruited']],flush=True);ctl['phase']='motif';self.assertEqual(n.independent_actor_beat(aid)['attempt'],'ORIENT');self.assertEqual(sorted(f['lived_affect']['depth'] for f in forms()),[1,2]);m,=a()['relational_motifs'];ctl['motif']=m['id'];self.assertTrue(affective_motif_origin_standing(a(),m))
   ctl['phase']='quiet';self.assertEqual(n.contribute('leave','LEAVE')['status'],'PERFORMED');r.step('other');r.step('other');cold()
   ctl['phase']='compare-affect';self.assertEqual(r.step(aid)['attempt'],'WAIT');self.assertEqual(sorted(f['lived_affect']['depth'] for f in forms()),[1,2,2]);self.assertTrue(all(lived_affect_standing(a(),f) for f in forms()))
   ctl['phase']='compare-relation';self.assertEqual(r.step(aid)['attempt'],'WAIT');relation_forms=[f for f in forms() if f['lived_affect']['basis'].get('relation_object')];self.assertEqual(len(relation_forms),1);self.assertTrue(lived_affect_standing(a(),relation_forms[0]));self.assertFalse(relation_forms[0]['enables']);bad=deepcopy(a());bad['links']=[l for l in bad['links'] if l.get('source')!='meaning'];self.assertFalse(lived_affect_standing(bad,relation_forms[0]))
   # Inactive affect can be compared with separate lived experience without current cue.
   pre=hashlib.sha256(canonical(r.ledger.world()[1]).encode()).hexdigest();body=deepcopy(a()['body']);before_forms=deepcopy(a()['forms']);before_projects=deepcopy(a()['projects']);ctl['phase']='compare-motif'
   if mode in ('change','twice','revision_only'):
    ctl['forge']=True;snap=(r.ledger.world(),r.ledger.actors(),r.verify()['events'])
    with self.assertRaisesRegex(ValueError,'AFFECTIVE_MOTIF_REVISION_UNISSUED'):r.step(aid)
    self.assertEqual(snap,(r.ledger.world(),r.ledger.actors(),r.verify()['events']));ctl['forge']=False
   if mode in ('change','twice','value_only'):
    ctl['forge_affect']=True;snap=(r.ledger.world(),r.ledger.actors(),r.verify()['events'])
    with self.assertRaisesRegex(ValueError,'LIVED_AFFECT_UNISSUED_HISTORY'):r.step(aid)
    self.assertEqual(snap,(r.ledger.world(),r.ledger.actors(),r.verify()['events']));ctl['forge_affect']=False
   self.assertEqual(r.step(aid)['attempt'],'WAIT');self.assertTrue(all(a()['forms'][k]==v for k,v in before_forms.items()));self.assertEqual(a()['projects'],before_projects);mf=[f for f in forms() if f['lived_affect']['basis'].get('affective_motif_object')];self.assertEqual(len(mf),int(mode in ('change','twice','value_only')));
   if mf:
    self.assertTrue(lived_affect_standing(a(),mf[0]));bad=deepcopy(a());bad['relational_motifs']=[];self.assertFalse(lived_affect_standing(bad,mf[0]));self.assertTrue(lived_affect_standing(a(),relation_forms[0]))
   m,=a()['relational_motifs'];p=project_affective_motif(a(),m);self.assertEqual(p['effects'][0]['polarity'],'WITHHOLD' if mode in ('change','twice','revision_only') else 'APPROACH')
   if mode in ('change','twice','revision_only'):
    rev=m['motif_history'][-1]['affective_motif_revision'];bad=deepcopy(a());bad['evidence_paths']=[x for x in bad['evidence_paths'] if x.get('event')!=rev['basis']['event_ref']];self.assertEqual(project_affective_motif(bad,m)['effects'][0]['polarity'],'APPROACH')
   cold();self.assertEqual(n.contribute('return','MOVE',destination='home')['status'],'PERFORMED');speech('later');ctl['phase']='exercise';currents=r.situated(aid)['currents'];self.assertTrue(any(q.get('kind')=='LIVED_AFFECT_CURRENT' and q.get('relation_object') for q in currents));self.assertEqual(any(q.get('kind')=='LIVED_AFFECT_CURRENT' and q.get('affective_motif_object') for q in currents),bool(mf));later=r.step(aid)['attempt'];self.assertEqual(later,'WAIT' if mode in ('change','twice','revision_only') else op)
   if mode=='twice':
    ctl['phase']='quiet';n.contribute('leave-again','LEAVE');r.step('other');r.step('other');ctl['phase']='compare-again';self.assertEqual(r.step(aid)['attempt'],'WAIT');m,=a()['relational_motifs'];self.assertEqual(project_affective_motif(a(),m)['effects'][0]['polarity'],'APPROACH');rev=m['motif_history'][-1]['affective_motif_revision'];bad=deepcopy(a());bad['evidence_paths']=[x for x in bad['evidence_paths'] if x.get('event')!=rev['basis']['event_ref']];self.assertEqual(project_affective_motif(bad,m)['effects'][0]['polarity'],'WITHHOLD');cold();n.contribute('return-again','MOVE',destination='home');speech('later-again');ctl['phase']='exercise';self.assertEqual(r.step(aid)['attempt'],op)
   self.assertTrue(all(lived_affect_standing(a(),f) for f in forms()));self.assertNotIn('Unease about how company changes activity',canonical(r.ledger.world()));self.assertNotIn('I feel differently about my earlier relation to company',canonical(r.ledger.actor('other')));self.assertNotIn(secret,canonical(r.ledger.world()));self.assertNotIn(motifsecret,canonical(r.ledger.actor('other')));self.assertTrue(r.verify()['valid'])
   print('RESULT',json.dumps({'actor':aid,'mode':mode,'later':later,'depths':sorted(f['lived_affect']['depth'] for f in forms()),'motif_revisions':len(a()['relational_motifs'][0].get('motif_history',[])),'pre_comparison_world':pre,'pre_comparison_body':body},sort_keys=True),flush=True)
  finally:r.close()
 def test_relation_and_motif_become_affective_objects(self):
  with tempfile.TemporaryDirectory() as d:
   for child in (False,True):
    for mode in ('change','twice','value_only','revision_only','abstain','generic','no_comparison'):
     with self.subTest(child=child,mode=mode):self.arm(Path(d)/f'{child}-{mode}',child,mode)
if __name__=='__main__':unittest.main()
