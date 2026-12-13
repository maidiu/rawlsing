"""H213–214: simultaneous independent institution purchases reproduce cultural wages.

One aggregate seller boundary budget, not one invented actor sale per delivery.
Same-boundary supply allocation is complete before payroll disposition.
"""
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from tests.test_h179_compensated_cultural_contribution import paid_habitat,neutral
from tests.test_h38_m2_institutional_supply import contract,HALL,WORK,MARKET
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.types import adult
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.ordinary_occasions import history,drop_in_ref
from um_sorok_organism.material_provisioning import settle_institutional_supply
from um_sorok_organism.labor_dependency import (SUPPLY_ARREARS_POLICY,settle_arrears_from_sale,
    service_wage_statement_at,historical_service_wage_sign_matches)

class IndependentSupplyCulturalLivelihood(unittest.TestCase):
    def test_actual_simultaneous_revenue_repayment_and_lived_wage_receipts(self):
        results={}
        for opt_in in (False,True):
            for reverse in (False,True):
                with self.subTest(opt_in=opt_in,reverse=reverse),TemporaryDirectory() as d:
                    db=Path(d)/'life';svc=ValidatingSemanticService(CallbackLLMProvider(neutral))
                    r=ConstitutiveRuntime(str(db),semantic=svc)
                    try:
                        w,spec=paid_habitat(.1);spec['eligible_workers']=['a','d']
                        w['accounts'].update(a=0.,d=0.,hall_board=.1,market_board=.1)
                        w['sites']['market']={'food':0,'stock':0,'access':'public','controller':'market_board'}
                        w['institutions']['market_board']={'controls':'market','wage':.25,'claims_output':True}
                        w['sites']['hall']['stock']=0
                        if opt_in:spec['institutional_supply_arrears_policy']=SUPPLY_ARREARS_POLICY
                        w['institutional_supply_contracts']=[contract('hall-input',WORK,HALL,first=12,last=12,units=1,price=.1),
                            contract('market-input',WORK,MARKET,first=12,last=12,units=1,price=.1)]
                        if reverse:w['institutional_supply_contracts'].reverse()
                        r.ledger.initialize(w,[adult(a,a.upper(),'workshop') for a in ('a','b','d')])
                        refs=r.register_sourcefree_work_regime(spec);desk=refs['wage_inquiry_notice_ref'];window=drop_in_ref('song',2)
                        def step(who,op,obj=None):
                            return r.step(who,requested_action=op,object_ref=obj)
                        for who in ('a','d'):
                            for n in (refs['terms_notice_ref'],'song-notice'):
                                self.assertEqual(step(who,'INSPECT',n)['status'],'PERFORMED')
                            self.assertEqual(step(who,'ACCEPT_WORK_TERMS')['status'],'PERFORMED')
                            self.assertEqual(step(who,'SING',window)['status'],'PERFORMED')
                        w=r.ledger.world()[1];original=deepcopy(history(w)[4][window]);cash=sum(w['accounts'].values())
                        self.assertEqual(w['accounts']['a'],.1);self.assertEqual(w['accounts']['d'],0.)
                        signs={}
                        for who in ('a','d'):
                            self.assertEqual(step(who,'INSPECT',desk)['status'],'PERFORMED')
                            w=r.ledger.world()[1]
                            signs[who]=deepcopy(next(c for c in w['cues'] if c.get('clock')==w['clock'] and 'own_wage_statement' in c.get('tags',[])))
                        self.assertEqual(signs['a']['own_service_wage_statement']['outstanding_arrears'],'0.15000')
                        self.assertEqual(signs['d']['own_service_wage_statement']['outstanding_arrears'],'0.25000')
                        self.assertLess(w['clock'],12);r.background(12-w['clock'])
                        w=r.ledger.world()[1];self.assertEqual(w['clock'],12)
                        rows=w['institutional_supply_history'];self.assertEqual(len(rows),2)
                        self.assertTrue(all(q['delivered_units']==1 and q['paid']==.1 for q in rows))
                        self.assertEqual(w['sites']['workshop']['stock'],3)
                        self.assertEqual(w['sites']['hall']['stock'],1);self.assertEqual(w['sites']['market']['stock'],1)
                        self.assertEqual(w['accounts']['a'],.175 if opt_in else .1)
                        self.assertEqual(w['accounts']['d'],.125 if opt_in else 0.)
                        self.assertEqual(w['accounts']['workshop_steward'],0. if opt_in else .2)
                        self.assertEqual(len(w.get('wage_arrears_settlements',[])),int(opt_in))
                        if opt_in:
                            q=w['wage_arrears_settlements'][0]
                            self.assertEqual(q['supply_boundary'],{'site':'workshop','clock':12})
                            self.assertEqual(q['paid_total'],.2)
                            self.assertEqual(q['actual_sale_revenue'],.2)
                            self.assertEqual({p['worker']:p['paid'] for p in q['payments']},{'a':.075,'d':.125})
                            trial=deepcopy(w)
                            with self.assertRaisesRegex(ValueError,'R19_ARREARS_SALE_ALREADY_SETTLED'):
                                settle_arrears_from_sale(trial,supply_boundary=q['supply_boundary'])
                            self.assertEqual(trial,w)
                            bad=deepcopy(w);bad['institutional_supply_history'][0]['paid']=.2
                            with self.assertRaises(ValueError):
                                service_wage_statement_at(bad,bad['work_regimes']['workshop'],'a',12)
                            bad=deepcopy(w);bad['work_regimes']['workshop'].pop('institutional_supply_arrears_policy')
                            with self.assertRaises(ValueError):
                                service_wage_statement_at(bad,bad['work_regimes']['workshop'],'a',12)
                        trial=deepcopy(w);settle_institutional_supply(trial);self.assertEqual(trial,w)
                        self.assertEqual(history(w)[4][window],original)
                        self.assertAlmostEqual(sum(w['accounts'].values()),cash)
                        for who in ('a','d'):
                            self.assertTrue(historical_service_wage_sign_matches(w,who,signs[who],'workshop'))
                            self.assertEqual(step(who,'INSPECT',desk)['status'],'PERFORMED')
                            w=r.ledger.world()[1]
                            sign=next(c for c in w['cues'] if c.get('clock')==w['clock'] and 'own_wage_statement' in c.get('tags',[]))
                            self.assertEqual(sign['own_service_wage_statement']['performed_service_count'],1)
                            self.assertEqual(sign['own_service_wage_statement']['received_service_wage_total'],
                                ('0.17500' if who=='a' else '0.12500') if opt_in else ('0.10000' if who=='a' else '0.00000'))
                        result=(w['accounts'],w['sites'],w['institutional_supply_history'],w.get('wage_arrears_settlements',[]))
                        if reverse:self.assertEqual(result,results[opt_in])
                        else:results[opt_in]=result
                        self.assertTrue(r.verify()['valid']);snap=(r.ledger.world(),r.ledger.actors())
                    finally:r.close()
                    r=ConstitutiveRuntime(str(db),semantic=svc)
                    try:
                        self.assertEqual((r.ledger.world(),r.ledger.actors()),snap)
                        self.assertTrue(r.verify()['valid'])
                    finally:r.close()
