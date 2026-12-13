"""H209–210: material artifact circulation can reproduce earned cultural livelihood.

The optional employer policy is neither a new wage claim nor the buyer's
choice to support the worker. Preserve actual title and earlier wage signs.
"""
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from tests.test_h179_compensated_cultural_contribution import paid_habitat,neutral
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.types import adult
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.ordinary_occasions import history,drop_in_ref
from um_sorok_organism.material_objects import PRODUCT_FORM_POLICY
from um_sorok_organism.material_succession import POLICY,title_state
from um_sorok_organism.labor_dependency import (TITLE_ARREARS_POLICY,service_wage_statement_at,
    historical_service_wage_sign_matches,settle_arrears_from_sale)

class ArtifactSaleCulturalLivelihood(unittest.TestCase):
    def test_actual_title_sale_repaying_cultural_wage_is_opt_in_and_not_private_resale(self):
        for opt_in in (False,True):
            with self.subTest(opt_in=opt_in),TemporaryDirectory() as d:
                db=Path(d)/'life';svc=ValidatingSemanticService(CallbackLLMProvider(neutral))
                r=ConstitutiveRuntime(str(db),semantic=svc)
                try:
                    w,spec=paid_habitat(.1)
                    w['accounts'].update(a=0.,b=0.,c=.25,d=.25)
                    site=w['sites']['workshop'];site.update(material_use_grants=['b'],ordinary_surfaces=['table'])
                    site['ordinary_product_forms']={'worked-piece':{'id':'worked-piece','source_ref':'fictional worked piece',
                        'policy':PRODUCT_FORM_POLICY,'controller':'workshop_steward','surface':'table',
                        'faces':[{'hue':'red','contour':'round'},{'hue':'blue','contour':'round'}],
                        'participants':['a','b','c','d'],'destinations':['workshop']}}
                    w['ordinary_title_charters']={'worked-piece':{'id':'piece-title','policy':POLICY,
                        'source_ref':'fictional title charter','initial_owner':'workshop_steward',
                        'delegates':['b'],'buyers':['c','d'],'common_users':[],'price':.25,'offer_ticks':5}}
                    if opt_in:spec['title_sale_arrears_policy']=TITLE_ARREARS_POLICY
                    r.ledger.initialize(w,[adult(a,a.upper(),'workshop') for a in ('a','b','c','d')])
                    refs=r.register_sourcefree_work_regime(spec);desk=refs['wage_inquiry_notice_ref']
                    def step(who,op,obj=None,target=None):
                        return r.step(who,requested_action=op,object_ref=obj,target=target)
                    for n in (refs['terms_notice_ref'],'song-notice'):
                        self.assertEqual(step('a','INSPECT',n)['status'],'PERFORMED')
                    self.assertEqual(step('a','ACCEPT_WORK_TERMS')['status'],'PERFORMED')
                    self.assertEqual(step('a','SING',drop_in_ref('song',2))['status'],'PERFORMED')
                    self.assertEqual(step('a','INSPECT',desk)['status'],'PERFORMED')
                    w=r.ledger.world()[1];original=deepcopy(history(w)[4][drop_in_ref('song',2)]['a'])
                    first_sign=deepcopy(next(c for c in w['cues'] if c.get('clock')==w['clock'] and 'own_wage_statement' in c.get('tags',[])))
                    self.assertEqual(first_sign['own_service_wage_statement']['outstanding_arrears'],'0.15000')
                    cash=sum(w['accounts'].values())
                    stock=w['sites']['workshop']['stock']
                    self.assertEqual(step('b','MAKE_OBJECT','worked-piece')['status'],'PERFORMED')
                    w=r.ledger.world()[1];obj,=[o for o in w['material_objects'].values() if o.get('ordinary_product_origin',{}).get('form_ref')=='worked-piece']
                    ref=obj['id'];origin=deepcopy(obj['ordinary_product_origin'])
                    self.assertEqual(w['sites']['workshop']['stock'],stock-2)
                    self.assertEqual(step('b','OFFER_OBJECT_TITLE',ref,'c')['status'],'PERFORMED')
                    w=r.ledger.world()[1];self.assertEqual(w['accounts']['a'],.1)
                    self.assertFalse(w.get('wage_arrears_settlements'))
                    self.assertEqual(step('c','ACCEPT_OBJECT_TITLE',ref,'b')['status'],'PERFORMED')
                    w=r.ledger.world()[1];self.assertAlmostEqual(sum(w['accounts'].values()),cash)
                    self.assertEqual(title_state(w,w['material_objects'][ref])['owner'],'c')
                    self.assertEqual(w['accounts']['c'],0.)
                    self.assertEqual(w['accounts']['a'],.25 if opt_in else .1)
                    self.assertEqual(w['accounts']['workshop_steward'],.1 if opt_in else .25)
                    self.assertEqual(len(w.get('wage_arrears_settlements',[])),int(opt_in))
                    sale_index=len(w['material_claims'])
                    if opt_in:
                        settlement=w['wage_arrears_settlements'][-1]
                        self.assertEqual(settlement['micro_claim_index'],sale_index)
                        self.assertEqual(settlement['paid_total'],.15)
                        self.assertEqual(settlement['actual_sale_revenue'],.25)
                        trial=deepcopy(w)
                        with self.assertRaisesRegex(ValueError,'R19_ARREARS_SALE_ALREADY_SETTLED'):
                            settle_arrears_from_sale(trial,micro_claim_index=sale_index)
                        self.assertEqual(trial,w)
                        for kind in ('source','policy'):
                            bad=deepcopy(w)
                            if kind=='source':bad['material_claims'][sale_index-1]['title_act']['price']=.5
                            else:bad['work_regimes']['workshop'].pop('title_sale_arrears_policy')
                            with self.assertRaises(ValueError):
                                service_wage_statement_at(bad,bad['work_regimes']['workshop'],'a',bad['clock'])
                    # A private resale is neither employer income nor additional service.
                    self.assertEqual(step('c','OFFER_OBJECT_TITLE',ref,'d')['status'],'PERFORMED')
                    self.assertEqual(step('d','ACCEPT_OBJECT_TITLE',ref,'c')['status'],'PERFORMED')
                    w=r.ledger.world()[1]
                    self.assertEqual(title_state(w,w['material_objects'][ref])['owner'],'d')
                    self.assertEqual(w['material_objects'][ref]['ordinary_product_origin'],origin)
                    self.assertEqual(w['accounts']['c'],.25);self.assertEqual(w['accounts']['d'],0.)
                    self.assertEqual(len(w.get('wage_arrears_settlements',[])),int(opt_in))
                    self.assertEqual(history(w)[4][drop_in_ref('song',2)]['a'],original)
                    self.assertTrue(historical_service_wage_sign_matches(w,'a',first_sign,'workshop'))
                    self.assertFalse(historical_service_wage_sign_matches(w,'c',first_sign,'workshop'))
                    self.assertEqual(step('a','INSPECT',desk)['status'],'PERFORMED')
                    w=r.ledger.world()[1];later=next(c for c in w['cues'] if c.get('clock')==w['clock'] and 'own_wage_statement' in c.get('tags',[]))
                    self.assertEqual(later['own_service_wage_statement']['received_service_wage_total'],'0.25000' if opt_in else '0.10000')
                    self.assertEqual(later['own_service_wage_statement']['performed_service_count'],1)
                    self.assertEqual(later['own_service_wage_statement']['outstanding_arrears'],'0.00000' if opt_in else '0.15000')
                    self.assertAlmostEqual(sum(w['accounts'].values()),cash)
                    self.assertTrue(r.verify()['valid']);snap=(r.ledger.world(),r.ledger.actors())
                finally:r.close()
                r=ConstitutiveRuntime(str(db),semantic=svc)
                try:
                    self.assertEqual((r.ledger.world(),r.ledger.actors()),snap)
                    self.assertTrue(r.verify()['valid'])
                finally:r.close()
