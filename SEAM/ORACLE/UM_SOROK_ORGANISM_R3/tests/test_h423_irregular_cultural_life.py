"""A changing independent cultural calendar with conserved occurrence identity."""
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from test_h130_ordinary_cultural_series import repeated
from test_h122_open_ordinary_life import model
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.types import adult
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.ordinary_occasions import (charters,occasion_terms,history,
    drop_in_ref,drop_in_window,next_boundary,active_drop_in_ref,elapsed_drop_in_result,
    personally_lived_drop_in_participation)


def irregular():
    w=repeated();p=w['ordinary_occasion_charters']['evening']
    p['places']=2;p['series_occurrences']=4
    p['series_overrides']=[
        {'anchor':11,'source_ref':'authored-cancelled-week','cancelled':True},
        {'anchor':18,'source_ref':'authored-shifted-week','start':20,'end':23},
        {'anchor':25,'source_ref':'authored-later-week','start':29,'end':32}]
    w['public_notices'][0]['ordinary_occasion_terms']=occasion_terms(p)
    w['public_notices'][0]['public_text']='Singing on the first date; next date cancelled; later dates shifted.'
    return w


class IrregularCulturalLife(unittest.TestCase):
    def test_changed_windows_keep_program_and_visit_identity_with_actual_independent_choice(self):
        offered=[]
        def callback(task,packet):
            if task=='actor_attempt':
                who=packet['actor']['id']
                opts=[q for q in packet.get('practical_options',[]) if q.get('operation')=='SING'
                      and q.get('occasion_basis')=='OWN_INSPECTED_PUBLIC_TERMS']
                offered.append((who,deepcopy(opts)))
                if opts:return {'task':task,'practical_option_id':opts[0]['option_id']}
            return model(task,packet)
        svc=ValidatingSemanticService(CallbackLLMProvider(callback))
        with TemporaryDirectory() as d:
            db=Path(d)/'life';r=ConstitutiveRuntime(str(db),semantic=svc)
            try:
                w=irregular();r.ledger.initialize(w,[adult(a,a.upper()) for a in ('a','b','c')])
                first,cancelled,shifted,last=[drop_in_ref('evening',t) for t in (4,11,18,25)]
                def advance(t):
                    out=r.continue_mixed_history(t,ordinary_span=100,detail_beats=1,period_processes=[])
                    self.assertEqual(out['status'],'MODELED_HISTORY_CUT_REACHED')
                for who in ('a','b'):
                    self.assertEqual(r.step(who,requested_action='INSPECT',object_ref='song-poster')['status'],'PERFORMED')
                advance(4)
                x=r.step('a');self.assertEqual((x['attempt'],x['status']),('SING','PERFORMED'))
                first_receipt=deepcopy(history(r.ledger.world()[1])[-1][first]['a'])
                advance(11);w=r.ledger.world()[1];p=w['ordinary_occasion_charters']['evening']
                self.assertIsNone(drop_in_window(p,cancelled));self.assertIsNone(active_drop_in_ref(p,11))
                self.assertEqual(next_boundary(w,30)['at'],20)
                self.assertEqual(r.step('b')['attempt'],'WAIT')
                advance(18);w=r.ledger.world()[1]
                self.assertIsNone(active_drop_in_ref(w['ordinary_occasion_charters']['evening'],18))
                cut=(w,r.ledger.actors())
                with self.assertRaisesRegex(ValueError,'HISTORICAL_TIME_SPLIT_AT_ORDINARY_OCCASION'):r.background(3)
                self.assertEqual((r.ledger.world()[1],r.ledger.actors()),cut)
                advance(20);w=r.ledger.world()[1];p=w['ordinary_occasion_charters']['evening']
                self.assertEqual(active_drop_in_ref(p,20),shifted)
                self.assertEqual(drop_in_window(p,shifted),(20,23))
                self.assertIsNone(drop_in_window(p,drop_in_ref('evening',20)))
                x=r.step('a');self.assertEqual((x['attempt'],x['status']),('SING','PERFORMED'))
                own=offered[-1][1][0]
                self.assertTrue(own.get('prior_own_lived_occasion_refs'))
                self.assertEqual(own['world_request']['material_object_ref'],shifted)
                x=r.step('b');self.assertEqual((x['attempt'],x['status']),('SING','PERFORMED'))
                self.assertFalse(offered[-1][1][0].get('prior_own_lived_occasion_refs'))
                self.assertEqual(r.step('a')['attempt'],'WAIT')
                advance(32);w=r.ledger.world()[1];acts=history(w)[-1]
                self.assertEqual(acts[first]['a'],first_receipt);self.assertEqual(set(acts[shifted]),{'a','b'})
                self.assertNotIn(cancelled,acts);self.assertNotIn(last,acts)
                self.assertIsNone(elapsed_drop_in_result(w,'evening',cancelled,'home','SING'))
                self.assertEqual(elapsed_drop_in_result(w,'evening',last,'home','SING')['actual_performed_count'],0)
                self.assertEqual(len(personally_lived_drop_in_participation(w,r.ledger.actor('a')[1],'evening')),2)
                self.assertEqual(len(personally_lived_drop_in_participation(w,r.ledger.actor('b')[1],'evening')),1)
                self.assertEqual(personally_lived_drop_in_participation(w,r.ledger.actor('c')[1],'evening'),[])
                for mutation in ('changed_time','notice','cancelled_receipt'):
                    bad=deepcopy(w)
                    if mutation=='changed_time':bad['ordinary_occasion_charters']['evening']['series_overrides'][1]['end']=24
                    elif mutation=='notice':bad['public_notices'][0]['ordinary_occasion_terms'].pop('series_overrides')
                    else:bad['ordinary_occasion_history'][1]['offer_ref']=cancelled
                    with self.assertRaises(ValueError):history(bad)
                self.assertTrue(r.verify()['valid']);snap=(w,r.ledger.actors())
            finally:r.close()
            r=ConstitutiveRuntime(str(db),semantic=svc)
            try:self.assertEqual((r.ledger.world()[1],r.ledger.actors()),snap);self.assertTrue(r.verify()['valid'])
            finally:r.close()

    def test_malformed_or_overlapping_source_refused(self):
        for change in ('duplicate','overlap','bad_anchor','no_source','no_change','cancelled_false'):
            with self.subTest(change=change):
                w=irregular();w['positions']={'a':'home','b':'home','c':'home'}
                rows=w['ordinary_occasion_charters']['evening']['series_overrides']
                if change=='duplicate':rows.append(deepcopy(rows[0]))
                elif change=='overlap':rows[1]['end']=30
                elif change=='bad_anchor':rows[1]['anchor']=19
                elif change=='no_source':rows[1]['source_ref']=''
                elif change=='no_change':rows[1].update(start=18,end=21)
                else:rows[0]['cancelled']=False
                with self.assertRaises(ValueError):charters(w)


if __name__=='__main__':unittest.main()
