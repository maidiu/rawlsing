"""H356–359: changed material observations can acquire optional local meaning."""
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from um_sorok_organism.types import blank_world,adult
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.material_provisioning import STOCK_POLICY,SUPPLY_GRANT_POLICY,stock_input_notice_ref
from um_sorok_organism.historical_formation import historical_form_standing,contextual_meaning_issuers
from um_sorok_organism.inference_lab_admission import _issued_from_packet,_recorded_issued

class StockInputMeaning(unittest.TestCase):
    def test_native_optional_formation_from_actual_changed_observations(self):
        for mode in ('accept','decline','unchanged','injected'):
            with self.subTest(mode=mode),TemporaryDirectory() as d:
                stage={'read':True,'offers':[],'packets':[]};db=str(Path(d)/'life')
                notice=stock_input_notice_ref('workshop')
                def policy(task,p):
                    if task=='actor_attempt':
                        rows=[q for q in p['practical_options'] if q.get('grounds_status')=='ACTOR_ACCESSIBLE_UNREAD_PUBLIC_NOTICE'
                              and q['world_request']['material_object_ref']==notice]
                        return {'task':task,'practical_option_id':rows[0]['option_id']} if stage['read'] and rows else {'task':task,'action':'WAIT'}
                    if task=='development':
                        rows=p.get('historically_possible_stock_input_changes',[])
                        stage['offers'].extend(deepcopy(rows))
                        if rows:stage['packets'].append(deepcopy(p))
                        if mode=='accept' and rows:
                            candidate={'kind':'ADD_FORM',
                                'form':{'id':'changing-input','kind':'MEDIATOR','content':'The material available for work can change.',
                                    'cues':['local_stock_input_inquiry'],'enables':[],'scope':{'locations':['workshop']},'access':'tacit'},
                                'formation_basis':rows[0]['formation_basis']}
                            from test_inference_contextual_meaning import rule_for,lower,indexed
                            rule=rule_for('STOCK_INPUT_CHANGE',candidate['form'])
                            self.assertEqual(lower(p,rule),[candidate])
                            self.assertEqual(indexed(p,rule),[candidate])
                            for cut in ('missing','duplicate','wrong_receipt','foreign'):
                                bad=deepcopy(p)
                                field='historically_possible_stock_input_changes'
                                if cut=='missing':bad.pop(field)
                                elif cut=='duplicate':bad[field]+=deepcopy(bad[field])
                                elif cut=='wrong_receipt':bad['evidence_path']['received_cue_refs']=[]
                                else:bad['experience']['actor']='foreign'
                                self.assertEqual(lower(bad,rule),[],cut)
                                with self.assertRaisesRegex(ValueError,'DEVELOPMENT_RECEIPT_CONSTRUCT_UNMET'):
                                    indexed(bad,rule)
                            # Actual admission consumes the indexed lowering,
                            # not a separately recreated native candidate.
                            return {'task':task,'candidates':indexed(p,rule)}
                        return {'task':task,'candidates':[]}
                    if task=='expression':return {'task':task,'surface':'Ordinary life.'}
                    raise AssertionError(task)
                svc=ValidatingSemanticService(CallbackLLMProvider(policy))
                w=blank_world();s=w['sites']['workshop'];s.pop('controller');w['institutions'].pop('workshop_steward')
                s.update(stock=0.,stock_production_input=0.,controllerless_stock_input_notice_ref=notice,
                    controllerless_stock_production={'policy':STOCK_POLICY,'source_ref':'fictional finite work means',
                        'stock_units_per_hour':.5,'stock_units_per_detailed_act':2.})
                w['public_notices']=[{'id':notice,'location':'workshop','public':True,
                    'public_terms':['local_stock_input_inquiry'],'public_text':'Local work input may be inspected.'}]
                w['sites']['hall']['stock']=0. if mode=='unchanged' else 2.
                w['institutional_supply_contracts']=[{'id':'grant','source_ref':'independent supply premise',
                    'policy':SUPPLY_GRANT_POLICY,'supplier_site':'hall','supplier':'hall_board','buyer_site':'workshop',
                    'buyer':None,'commodity':'stock','first_due':2,'last_due':2,'interval':1,'units_per_delivery':2.,'unit_price':0.}]
                r=ConstitutiveRuntime(db,semantic=svc)
                try:
                    r.ledger.initialize(w,[adult('a','A','workshop')])
                    self.assertEqual(r.step('a')['attempt'],'INSPECT')
                    self.assertFalse(stage['offers'])
                    stage['read']=False;self.assertEqual(r.step('a')['attempt'],'WAIT')
                    stage['read']=True
                    x=r.step('a',requested_action='INSPECT',object_ref=notice) if mode=='injected' else r.step('a')
                    self.assertEqual((x['attempt'],x['status']),('INSPECT','PERFORMED'))
                    actor=r.ledger.actor('a')[1];w=r.ledger.world()[1]
                    self.assertEqual(len(stage['offers']),int(mode in ('accept','decline')))
                    if stage['offers']:
                        offer,=stage['offers'];self.assertEqual(offer['prior_received_input_snapshot']['available_input_units_as_received'],0.)
                        self.assertEqual(offer['current_received_input_snapshot']['available_input_units_as_received'],2.)
                        self.assertNotIn('grant',str(offer))
                        # Exact real native packet through both existing
                        # profile formats, plain and indexed. No dispatch.
                        from dataclasses import replace
                        from test_inference_handoffs_r1 import SONNET,DEEP,system,body
                        from um_sorok_organism.inference_handoffs import compile_wire
                        packet,=stage['packets']
                        for profile in (SONNET,DEEP):
                            for indexed in (False,True):
                                p=replace(profile,development_scaffold=indexed)
                                data={'task':'development','actor_source_packet':packet}
                                wire,_=compile_wire(p,'development',packet,'Native contract.',data,8192,'max_tokens')
                                self.assertEqual(body(wire),data)
                                self.assertIn('STOCK INPUT CHANGE:',system(wire))
                                self.assertIn('complete exact supplied formation_basis',system(wire))
                                self.assertIn('no tendencies or new undertaking',system(wire))
                                if indexed:self.assertIn('Available source families: STOCK_INPUT_CHANGE',system(wire))
                                empty=deepcopy(packet);empty.pop('historically_possible_stock_input_changes')
                                other,_=compile_wire(p,'development',empty,'Native contract.',
                                    {'task':'development','actor_source_packet':empty},8192,'max_tokens')
                                self.assertNotIn('STOCK INPUT CHANGE:',system(other))
                    self.assertFalse(actor['projects'])
                    self.assertEqual('changing-input' in actor['forms'],mode=='accept')
                    if mode=='accept':
                        f=actor['forms']['changing-input']
                        self.assertEqual(f['enables'],[])
                        self.assertTrue(historical_form_standing(actor,f))
                        bad=deepcopy(actor);prior=stage['offers'][0]['formation_basis']['prior_episode_refs'][0]
                        bad['lived_genesis_episodes']=[q for q in bad['lived_genesis_episodes'] if q['id']!=prior]
                        self.assertFalse(historical_form_standing(bad,f))
                    self.assertEqual(w['sites']['workshop']['stock'],0.)
                    self.assertTrue(r.verify()['valid']);snap=(r.ledger.world(),r.ledger.actors())
                finally:r.close()
                r=ConstitutiveRuntime(db,semantic=svc)
                try:self.assertEqual((r.ledger.world(),r.ledger.actors()),snap);self.assertTrue(r.verify()['valid'])
                finally:r.close()

    def test_common_ordered_issuer_capture_empty_only_compatibility(self):
        keys=['historically_possible_household_purchase_reorganizations','historically_possible_procurement_formed_inquiries',
              'historically_possible_public_destination_arrivals','historically_possible_stock_input_changes']
        p={k:[{'formation_basis':{'source':k}}] for k in keys}
        issued=contextual_meaning_issuers(p)
        self.assertEqual([q['source_family'] for q in issued],['HOUSEHOLD_PURCHASE_REORGANIZATION',
            'PROCUREMENT_FORMED_INQUIRY','PUBLIC_DESTINATION_ARRIVAL','STOCK_INPUT_CHANGE'])
        exact=_issued_from_packet(p);self.assertEqual(exact['issued_contextual_meanings'],issued)
        self.assertEqual(_recorded_issued({'issued_psychological_evidence':exact},p),exact)
        bad=deepcopy(exact);bad.pop('issued_contextual_meanings')
        with self.assertRaises(ValueError):_recorded_issued({'issued_psychological_evidence':bad},p)
        bad=deepcopy(exact);bad['issued_contextual_meanings'].reverse()
        with self.assertRaises(ValueError):_recorded_issued({'issued_psychological_evidence':bad},p)
        empty=_issued_from_packet({});old=deepcopy(empty);old.pop('issued_contextual_meanings')
        self.assertEqual(_recorded_issued({'issued_psychological_evidence':old},{}),empty)
        with self.assertRaises(ValueError):contextual_meaning_issuers({keys[-1]:[{}]})
