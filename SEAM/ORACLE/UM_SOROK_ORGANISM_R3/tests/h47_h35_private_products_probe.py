from pathlib import Path
import tempfile,shutil,json,unittest
from copy import deepcopy
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.types import adult,blank_world,canonical
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.reflective_regulation import offer_private_comparisons,private_comparison_standing,private_product_memory_standing
from um_sorok_organism.historical_formation import historical_form_standing
from um_sorok_organism.constitution import actor_access
from neighbor_runtime import NeighborEncounter
import mii
OBJECT='The worked object was interesting to look at, without needing to use it.'
HUMAN='The visitor spoke of a doorway in a story.'
IMAGINED='I imagine the old object as a doorway to an invented garden, not a real place.'
SECOND='The imagined garden might become an entire invented place, without anyone having to visit.'
THIRD='The invented place could have paths that change with the weather.'
FOURTH='Imagining this place can connect differently to the worked object.'
class Court(unittest.TestCase):
 def test_course(self):
  ctl={'phase':'idle','mode':'none','object':None,'offers':[]}
  def model(task,p):
   aid=p.get('actor',{}).get('id');phase=ctl['phase'];mode=ctl['mode']
   if task=='expression':
    for s in (OBJECT,HUMAN,IMAGINED,SECOND,THIRD,FOURTH):self.assertNotIn(s,canonical(p))
    return {'task':task,'surface':'Ordinary life.'}
   if task=='actor_attempt':
    if aid=='maker' and phase=='make':return {'task':task,'action':'MAKE_OBJECT','project_id':'make'}
    if aid!='person':return {'task':task,'action':'WAIT'}
    if phase=='inspect':
     q=[q for q in p['practical_options'] if q['operation']=='INSPECT' and q['world_request'].get('material_object_ref')==ctl['object'] and q.get('project_id') is None];self.assertEqual(len(q),1,q);return {'task':task,'practical_option_id':q[0]['option_id']}
    if phase=='receive':
     q=[q for q in p.get('focal_encounter_options',[]) if q['encounter_kind']=='DIRECTED_VISITOR_SPEECH'];self.assertEqual(len(q),1,q);return {'task':task,'action':'ORIENT','focal_encounter_id':q[0]['attention_id']}
    if phase in ('imagine','reimagine','third','fourth'):
     q=p.get('private_comparison_options',[]);ctl['offers']=deepcopy(q)
     if phase=='imagine' and mode in ('plain','forge_plain'):return {'task':task,'action':'WAIT'}
     prior={'imagine':HUMAN,'reimagine':IMAGINED,'third':SECOND,'fourth':THIRD}[phase]
     a=[x for x in q if x['remembered_content_hypothesis']==prior and x['affect_ref'] is None and not any(k in x for k in ('relation_object','lived_affect_object','affective_motif_object'))];b=[x for x in q if x['remembered_content_hypothesis']==OBJECT and x['affect_ref'] is None and not any(k in x for k in ('relation_object','lived_affect_object','affective_motif_object'))]
     if phase!='imagine' and not a:return {'task':task,'action':'WAIT'}
     self.assertEqual((len(a),len(b)),(1,1),q)
     if phase!='imagine' and mode.startswith('typed'):self.assertTrue(a[0]['private_product_memory'])
     content={'imagine':IMAGINED,'reimagine':SECOND,'third':THIRD,'fourth':FOURTH}[phase]
     return {'task':task,'action':'WAIT','private_rehearsal_id':a[0]['rehearsal_id'],'private_rehearsal_companion_id':b[0]['rehearsal_id'],'private_rehearsal_content':content}
    return {'task':task,'action':'WAIT'}
   self.assertEqual(task,'development');ex=p['experience'];cs=[]
   if aid=='person':
    if phase=='inspect' and ex['own_action']=='INSPECT':
     cue=next(q for q in ex['perceived_cues'] if q.get('material_object_ref')==ctl['object'] and q['kind']=='performed_inspect');ctl['object_cue']=cue['id'];ctl['object_episode']=next(q['id'] for q in p['recent_personally_lived_genesis_witnesses_analyst_only'] if q['experience_ref']==ex['ref']);cs=[{'kind':'MEMORY','content':OBJECT,'cue_terms':['material_object']},{'kind':'ADD_FORM','form':{'id':'origin','kind':'MEDIATOR','content':'Particular old object significance','cues':['inspect'],'enables':['INSPECT'],'scope':{'locations':['home']},'access':'tacit'},'formation_basis':{'experience_ref':ex['ref'],'cue_refs':[cue['id']],'prior_episode_refs':[],'source_form_refs':[]}}]
    if phase=='receive':
     q=p.get('historically_possible_focal_encounter_memory');self.assertTrue(q);cs=[{'kind':'MEMORY','focal_encounter_ref':q['focal_encounter_ref'],'content':HUMAN,'cue_terms':['speech']}]
    if phase in ('imagine','reimagine','third','fourth'):
     rec=p.get('actual_private_rehearsal_analyst_only');off=p.get('historically_possible_private_product_memory')
     if phase=='imagine' and mode in ('generic','plain'):cs=[{'kind':'MEMORY','content':IMAGINED,'cue_terms':['wait']}]
     elif phase=='imagine' and mode=='forge_plain':self.assertIsNone(off);cs=[{'kind':'MEMORY','private_product_ref':'absent','content':IMAGINED,'cue_terms':['wait']}]
     elif mode.startswith('typed') or (phase=='imagine' and mode in ('forge_ref','forge_content','forge_reuse','forge_trace')):
      self.assertTrue(off);self.assertEqual(off['private_product_ref'],rec['id']);ctl['last_product']=off['private_product_ref'];cs=[{**off,'cue_terms':['wait']}]
      if mode=='forge_ref':cs[0]['private_product_ref']='foreign'
      if mode=='forge_content':cs[0]['content']='not actually imagined'
      if mode=='forge_trace':cs[0]['kind']='TRACE'
      if mode=='typed' and phase=='fourth':
       cur=[q for q in p['recent_personally_lived_genesis_witnesses_analyst_only'] if q['event_ref']==rec['comparison_sources'][0]['option']['memory_event_ref']];self.assertEqual(len(cur),1)
       cs.append({'kind':'ADD_FORM','form':{'id':'new','kind':'MEDIATOR','content':'Imaginative revaluation of the old object','cues':['inspect'],'enables':[],'scope':{'locations':['workshop']},'access':'tacit'},'formation_basis':{'experience_ref':ex['ref'],'cue_refs':[],'prior_episode_refs':[ctl['object_episode'],cur[0]['id']],'source_form_refs':['origin'],'private_comparison_ref':rec['id']},'source_links':[{'source_form_ref':'origin','relation':'RECRUITS','direction':'FROM_NEW_FORM'}]})
    if phase=='forge_reuse':cs=[{'kind':'MEMORY','private_product_ref':ctl['last_product'],'content':IMAGINED,'cue_terms':['wait']}]
   return {'task':task,'candidates':cs}
  svc=ValidatingSemanticService(CallbackLLMProvider(model))
  def rt(db):return ConstitutiveRuntime(str(db),semantic=svc)
  def recs(a):return [x for m in a['memories'] for x in m.get('private_rehearsals',[])]
  with tempfile.TemporaryDirectory() as d:
   seed=Path(d)/'seed.db';r=rt(seed)
   try:
    a=adult('person','Mara');a['projects']=[];a['body'].update(rest=.99,nutrition=.95);m=adult('maker','Maker');m['projects']=[{'id':'make','object':'ordinary worked things','means':['MAKE_OBJECT'],'status':'active'}];r.ledger.initialize(blank_world(),[a,m]);ctl['phase']='make';out=r.step('maker');self.assertEqual((out['attempt'],out['status']),('MAKE_OBJECT','PERFORMED'));ctl['object']=next(iter(r.ledger.world()[1]['material_objects']));ctl['phase']='inspect';out=r.step('person');self.assertEqual((out['attempt'],out['status']),('INSPECT','PERFORMED'))
    ctl['phase']='idle';self.assertEqual(r.step('person',requested_action='MOVE',object_ref='workshop')['status'],'PERFORMED');r.step('person',requested_action='REST');n=NeighborEncounter(r,'visitor',mii_module=mii);n.install_sourcefree_conditions({'grade':'SOURCEFREE_TEST_ONLY','user_conditions':{'workshop':{'light':'lit','sightline':'unobstructed','hearing':True,'sound_path':'audible','legibility':'readable'}},'actor_conditions':{who:{'facing':'entrance','visual':True,'light':'lit','sightline':'unobstructed','hearing':True,'sound_path':'audible'} for who in ('person','maker')}},request_id='geometry');self.assertEqual(n.contribute('arrive','MOVE',destination='workshop')['status'],'PERFORMED');before=r.ledger.actors();self.assertEqual(n.contribute('remark','SAY',text='Imagine a doorway in a story.',target_actor_ref='person')['status'],'PERFORMED');self.assertEqual(before,r.ledger.actors());ctl['phase']='receive';self.assertEqual(n.independent_actor_beat('person')['attempt'],'ORIENT');profile=n.new_private_profile();self.assertEqual(n.contribute('leave','LEAVE')['status'],'PERFORMED');ctl['phase']='idle';r.step('person',requested_action='REST');self.assertEqual(len(r.ledger.actor('person')[1]['memories']),2);self.assertTrue(r.verify()['valid']);snap=(r.ledger.world(),r.ledger.actors())
   finally:r.close()
   results=[]
   for mode in ('typed','typed_no_formation','generic','plain','no_memory','forge_plain','forge_ref','forge_content','forge_reuse','forge_trace'):
    db=Path(d)/(mode+'.db');shutil.copyfile(seed,db);r=rt(db);ctl.update(phase='imagine',mode=mode,offers=[],last_product=None)
    try:
     self.assertEqual(snap,(r.ledger.world(),r.ledger.actors()));world0=r.ledger.world()[1];a0=r.ledger.actor('person')[1]
     self.assertFalse(any(q.get('material_object_ref')==ctl['object'] for q in actor_access(a0,world0).cues))
     if mode.startswith('forge_') and mode!='forge_reuse':
      before=(r.ledger.world(),r.ledger.actors(),r.verify()['events'])
      with self.assertRaisesRegex(ValueError,'PRIVATE_PRODUCT_MEMORY_UNQUALIFIED'):r.step('person')
      self.assertEqual(before,(r.ledger.world(),r.ledger.actors(),r.verify()['events']));results.append({'mode':mode,'atomic':True});continue
     self.assertEqual((r.step('person')['status']),'PERFORMED');a=r.ledger.actor('person')[1];first=recs(a);self.assertEqual(len(first),int(mode!='plain'))
     product=[m for m in a['memories'] if 'private_product_memory' in m]
     self.assertEqual(len(product),int(mode in ('typed','typed_no_formation','forge_reuse')))
     if product:self.assertTrue(private_product_memory_standing(a,'person',product[0]))
     self.assertEqual(a['projects'],[]);self.assertEqual(a['possible_ends'],[])
     st=(r.ledger.world(),r.ledger.actors());r.close();r=rt(db);self.assertEqual(st,(r.ledger.world(),r.ledger.actors()))
     if mode=='forge_reuse':
      ctl['phase']='forge_reuse';before=(r.ledger.world(),r.ledger.actors(),r.verify()['events'])
      with self.assertRaisesRegex(ValueError,'PRIVATE_PRODUCT_MEMORY_UNQUALIFIED'):r.step('person')
      self.assertEqual(before,(r.ledger.world(),r.ledger.actors(),r.verify()['events']));results.append({'mode':mode,'atomic':True});continue
     ctl['phase']='reimagine';out=r.step('person');self.assertEqual((out['attempt'],out['status']),('WAIT','PERFORMED'));a=r.ledger.actor('person')[1]
     offered=[q for q in ctl['offers'] if q['remembered_content_hypothesis']==IMAGINED];self.assertEqual(bool(offered),mode!='no_memory')
     self.assertEqual(bool(offered and offered[0].get('private_product_memory')),mode.startswith('typed'))
     self.assertEqual(len(recs(a)),1 if mode in ('plain','no_memory') else 2)
     if offered:
      second=next(q for q in recs(a) if q['imagined_content']==SECOND);self.assertTrue(private_comparison_standing(a,'person',second))
      bad=deepcopy(a)
      for m in bad['memories']:m['private_rehearsals']=[q for q in m.get('private_rehearsals',[]) if q['imagined_content']!=IMAGINED]
      self.assertEqual(private_comparison_standing(bad,'person',second),not mode.startswith('typed'))
     if mode.startswith('typed'):
      # Further actual product-dependent private activity; no fabricated material object or purpose.
      for phase in ('third','fourth'):
       st=(r.ledger.world(),r.ledger.actors());r.close();r=rt(db);self.assertEqual(st,(r.ledger.world(),r.ledger.actors()));ctl['phase']=phase;out=r.step('person');self.assertEqual((out['attempt'],out['status']),('WAIT','PERFORMED'))
      a=r.ledger.actor('person')[1];products=[m for m in a['memories'] if m.get('private_product_memory')];self.assertEqual(len(products),4)
      self.assertTrue(all(private_product_memory_standing(a,'person',m) for m in products));final=next(q for q in recs(a) if q['imagined_content']==FOURTH)
      self.assertTrue(private_comparison_standing(a,'person',final))
      for fault in ('receipt','source_content','participation','wrong_product_origin','access'):
       bad=deepcopy(a);first=next(m for m in bad['memories'] if m.get('content')==IMAGINED);ref=first['private_product_memory']['comparison_ref'];event=first['origin'][0]
       if fault=='receipt':
        for m in bad['memories']:m['private_rehearsals']=[q for q in m.get('private_rehearsals',[]) if q['id']!=ref]
       elif fault=='source_content':
        next(q for m in bad['memories'] for q in m.get('private_rehearsals',[]) if q['id']==ref)['imagined_content']='rewritten'
       elif fault=='participation':bad['participation_history']=[q for q in bad['participation_history'] if q['event_ref']!=event]
       elif fault=='wrong_product_origin':first['origin']=[next(q for q in bad['memories'] if q.get('content')==FOURTH)['origin'][0]]
       else:first['status']='INACCESSIBLE'
       self.assertEqual(private_comparison_standing(bad,'person',final),fault=='access')
       if fault=='access':self.assertFalse(any(q['memory_ref']==first['id'] for q in offer_private_comparisons(bad,r.ledger.world()[1]['clock'],bad['location'],['WAIT','ORIENT'])))
       else:self.assertFalse(private_product_memory_standing(bad,'person',next(m for m in bad['memories'] if m.get('content')==FOURTH)))
       if mode=='typed':self.assertEqual(historical_form_standing(bad,bad['forms']['new']),fault=='access')
      self.assertEqual(a,r.ledger.actor('person')[1]);self.assertEqual('new' in a['forms'],mode=='typed')
      if mode=='typed':
       self.assertTrue(historical_form_standing(a,a['forms']['new']));self.assertEqual(a['forms']['new']['historical_formation']['reconstitutive_current_witness']['comparison_ref'],final['id'])
     self.assertEqual(a['projects'],[]);self.assertEqual(a['possible_ends'],[]);self.assertEqual(r.ledger.world()[1]['material_objects'],world0['material_objects']);self.assertTrue(r.verify()['valid'])
     ctl['phase']='idle';n=NeighborEncounter(r,'visitor',mii_module=mii);self.assertEqual(n.contribute('return','MOVE',destination='workshop')['status'],'PERFORMED');view=n.private_surface(n.new_private_profile());self.assertTrue(view['return_context']['intervening_life_not_disclosed']);
     for secret in (IMAGINED,SECOND,THIRD,FOURTH):
      for surface in (view,r.ledger.world()[1],r.ledger.actor('maker')[1]):self.assertNotIn(secret,canonical(surface))
     results.append({'mode':mode,'first_product_typed':bool(product),'comparison_products':len([m for m in a['memories'] if m.get('private_product_memory')]),'private_operations':len(recs(a)),'new_formation':('new' in a['forms']),'ends':0,'projects':0,'private':True})
    finally:r.close()
   print('H35_RESULT',json.dumps(results,sort_keys=True),flush=True)
if __name__=='__main__':unittest.main()
