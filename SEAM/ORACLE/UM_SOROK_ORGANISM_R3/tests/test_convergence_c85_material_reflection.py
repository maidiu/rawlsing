"""Current convergence: real material history -> private valuation -> situated affect."""
import copy
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from test_pod52_joined_material_concern import JoinedMaterialConcern
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import CallbackLLMProvider, ValidatingSemanticService
from um_sorok_organism.expectation_afterlife import lived_affect_standing
from um_sorok_organism.constitution import materialize, actor_access, compose
from um_sorok_organism.inference_handoffs import expand_actor_attempt_selection, expand_development_decisions
from um_sorok_organism.types import canonical
from modern_generation_port_r28 import ConditionalPolicy, policy_check

OLD='The earlier material arrangement was interesting.'
MEM='I looked at the repaired object again.'
PRODUCT='I am not sure whether I want to keep caring for it.'

class MaterialReflection(unittest.TestCase):
    def arm(self, db, mode):
        original=CallbackLLMProvider.propose
        def formative(provider,t,p):
            out=original(provider,t,p)
            if t=='development':
                cs=out.get('candidates',[])
                content=OLD if any(c['kind']=='NOTICE_POSSIBLE_END' for c in cs) else MEM if any(c.get('material_revision_basis_ref') for c in cs) else None
                if content:
                    sign=next(c for c in p['experience']['perceived_cues'] if c['kind']=='performed_inspect')
                    cs.append({'kind':'MEMORY','content':content,'cue_terms':list(sign['tags'])[:1]})
            return out
        with patch.object(CallbackLLMProvider,'propose',formative):
            JoinedMaterialConcern().arm(db,'revise')
        phase='compare'; target=None; root=None
        def model(t,p):
            if t=='actor_attempt':
                if phase=='compare':
                    rows=p['private_comparison_options']; typed=[x for x in rows if x.get('material_investment_object',{}).get('investment_ref')==target['id']]
                    self.assertEqual(len(typed),1)
                    plain=lambda x:not any(k in x for k in ('relation_object','lived_affect_object','affective_motif_object','material_investment_object')) and x.get('affect_ref') is None
                    old=[x for x in rows if plain(x) and x.get('remembered_content_hypothesis')==OLD];self.assertEqual(len(old),1)
                    row=typed[0];self.assertEqual(row['remembered_content_hypothesis'],MEM)
                    if mode=='plain':row=next(x for x in rows if plain(x) and x.get('memory_ref')==row['memory_ref'])
                    return expand_actor_attempt_selection(p,{'task':t,'selection':{'roster':'private_comparison_options','index':rows.index(row),'companion_index':rows.index(old[0])},'private_rehearsal_realization':'ACTOR_LIMITED_SELF_LANGUAGE'})
                if phase=='exercise' and root:
                    row=next(x for x in p['practical_options'] if x['operation']=='INSPECT' and x['world_request'].get('material_object_ref')==target['material_object_ref'] and x.get('project_id') is None)
                    return {'task':t,'practical_option_id':row['option_id']}
                return {'task':t,'action':'WAIT'}
            if t=='expression':
                if p.get('expression_phase')=='PRIVATE_SELF_LANGUAGE_AFTER_SETTLEMENT':
                    self.assertNotIn(target['id'],canonical(p));self.assertNotIn('material_investment_object',canonical(p))
                    return {'task':t,'private_self_language':None if mode=='silent' else PRODUCT}
                return {'task':t,'surface':'Ordinary life.'}
            self.assertEqual(t,'development'); rows=p.get('historically_possible_lived_affects',[])
            if phase=='compare':
                rows=[x for x in rows if x.get('material_investment_object')];self.assertEqual(len(rows),int(mode not in ('plain','silent')))
                if mode not in ('formed','forge'):return {'task':t,'candidates':[]}
            elif phase=='exercise' and root:
                rows=[x for x in rows if x.get('object_affect_ref')==root['id'] and x.get('material_affect_scope')];self.assertEqual(len(rows),1)
            else:return {'task':t,'candidates':[]}
            aug={'affect_name':'uneasy curiosity','personal_sense':'It matters in a different way.','course_orientation':'APPROACH' if phase=='compare' else 'WITHHOLD'}
            row=rows[0]; field='historically_possible_lived_affects';kind='LIVED_FORM_AFFECT';pol={'formation':{'base':'NONE','rules':[{'offer':field,'construct':kind,'match':row,'augment':aug}]}};policy_check(pol)
            result={'task':t,'candidates':[{'kind':'ACQUIRE_ACTIVITY_AFFECT','basis':row,**aug}]}
            self.assertEqual(ConditionalPolicy({'a':pol}).propose(t,p),result)
            self.assertEqual(expand_development_decisions(p,{'task':t,'decisions':[{'offer':field,'index':p[field].index(row),'construct':kind,'augment':aug}]}),result)
            if mode=='forge':result=copy.deepcopy(result);result['candidates'][0]['basis']['material_investment_object']['investment_ref']='forged'
            return result
        svc=ValidatingSemanticService(CallbackLLMProvider(model));rt=ConstitutiveRuntime(db,semantic=svc)
        try:
            actor=lambda:rt.ledger.actor('a')[1]; world=lambda:rt.ledger.world()[1]
            target=actor()['material_investments'][-1]; old=copy.deepcopy(actor());w=copy.deepcopy(world())
            if mode=='forge':
                with self.assertRaisesRegex(ValueError,'LIVED_AFFECT_UNISSUED_HISTORY'):rt.step('a')
                self.assertEqual(actor(),old);self.assertEqual(world(),w);return
            self.assertEqual(rt.step('a')['status'],'PERFORMED')
            roots=[f for f in actor()['forms'].values() if f.get('lived_affect',{}).get('basis',{}).get('material_investment_object')]
            self.assertEqual(len(roots),int(mode=='formed'))
            if roots:
                root=roots[0];self.assertTrue(lived_affect_standing(actor(),root));phase='exercise';self.assertEqual(rt.step('a')['attempt'],'INSPECT')
                child=[f for f in actor()['forms'].values() if f.get('lived_affect',{}).get('basis',{}).get('object_affect_ref')==root['id']];self.assertEqual(len(child),1);self.assertTrue(lived_affect_standing(actor(),child[0]))
                cut=copy.deepcopy(actor());cut['material_investments']=[x for x in cut['material_investments'] if x['id']!=target['id']]
                self.assertFalse(lived_affect_standing(cut,root));self.assertFalse(lived_affect_standing(cut,child[0]))
                def current():return {x['ref'] for x in compose(materialize(actor(),world()),actor_access(actor(),world())).currents if x.get('kind')=='LIVED_AFFECT_CURRENT'}
                ids={root['id'],child[0]['id']};self.assertTrue(ids<=current());phase='move';rt.step('a',requested_action='MOVE',object_ref='workshop');self.assertFalse(ids&current());self.assertTrue(lived_affect_standing(actor(),root));rt.step('a',requested_action='MOVE',object_ref='home');self.assertTrue(ids<=current())
                rt.close();rt=ConstitutiveRuntime(db,semantic=svc);self.assertTrue(ids<=current())
            self.assertEqual(actor()['material_investments'],old['material_investments']);self.assertNotIn(PRODUCT,canonical(world()));self.assertTrue(rt.verify()['valid'])
        finally:rt.close()
    def test_material_comparison_and_later_affect(self):
        with tempfile.TemporaryDirectory() as d:
            for mode in ('formed','decline','plain','silent','forge'):
                with self.subTest(mode=mode):self.arm(str(Path(d)/(mode+'.db')),mode)
