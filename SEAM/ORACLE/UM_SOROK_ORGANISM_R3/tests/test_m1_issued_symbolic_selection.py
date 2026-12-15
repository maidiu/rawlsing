"""Selected issued source requalification, isolated from native history readers."""
import unittest
from unittest.mock import patch
from um_sorok_organism.types import stable_id, digest
from um_sorok_organism.slow_recurrence import (
    requalify_issued_symbolic_recognition,requalify_issued_symbolic_participation)

class IssuedSourceSelection(unittest.TestCase):
    def test_recognition_exact_target_not_bounded_roster(self):
        actor={'id':'a'}
        words='received words'
        experience={'actor':'a','ref':'ex','status':'OBSERVED','own_action':None,
                    'clock':9,'location':'site','perceived_cues':[
                    {'id':'sign','kind':'performed_speak','spoken_text':words,
                    'utterance_text_hash':digest(words),'clock':9,'location':'site',
                    'lexical_acquisition_route':'VOLUNTARILY_ADDRESSED_TO_SELF',
                    'utterance_grade':'SOURCEFREE_REALIZED_LEXICAL_OCCURRENCE'}]}
        body={'actor':'a','event_ref':'ev','experience_ref':'ex','current_sign_ref':'sign',
              'targets':[{'form_ref':'chosen','meaning':'a'},{'form_ref':'other','meaning':'b'}]}
        b={'id':stable_id('symbolic_recognition_source',body),**body}
        live={**body,'targets':[body['targets'][0]]}
        live={'id':stable_id('symbolic_recognition_source',live),**live}
        with patch('um_sorok_organism.slow_recurrence.symbolic_recognition_sources',return_value=[live]) as reader:
            call=lambda issued,refs:requalify_issued_symbolic_recognition(actor,experience,'ev',issued,b['id'],refs)
            self.assertEqual(call([b],['chosen']),b)
            reader.assert_called_once_with(actor,'ev','ex',words,'sign',only_targets={'chosen'})
            self.assertIsNone(call([],['chosen']))
            self.assertIsNone(call([b,b],['chosen']))
            self.assertIsNone(call([b],['unknown']))
            self.assertIsNone(call([b],['chosen','chosen']))
            self.assertIsNone(call([{**b,'actor':'forged'}],['chosen']))
            reader.return_value=[{**live,'targets':[{'form_ref':'chosen','meaning':'changed'}]}]
            self.assertIsNone(call([b],['chosen']))
            reader.return_value=[live,live]
            self.assertIsNone(call([b],['chosen']))
            reader.return_value=[{**live,'targets':[live['targets'][0],live['targets'][0]]}]
            self.assertIsNone(call([b],['chosen']))
            reader.return_value=[{**live,'targets':None}]
            self.assertIsNone(call([b],['chosen']))
            experience['status']='PERFORMED'
            self.assertIsNone(call([b],['chosen']))

    def test_participation_exact_witness_not_bounded_roster(self):
        actor={'id':'a'}
        experience={'actor':'a','ref':'ex','status':'PERFORMED','participated':True}
        b={'id':'offer','event_ref':'ev','experience_ref':'ex','source_event_ref':'prior'}
        with patch('um_sorok_organism.slow_recurrence.symbolic_participation_sources',return_value=[b]) as reader:
            call=lambda issued:requalify_issued_symbolic_participation(actor,experience,'ev',issued,'offer')
            self.assertEqual(call([b]),b)
            reader.assert_called_once_with(actor,'ev','ex',expected=b)
            self.assertIsNone(call([]))
            self.assertIsNone(call([b,b]))
            self.assertIsNone(call([{**b,'event_ref':'foreign'}]))
            reader.return_value=[]
            self.assertIsNone(call([b]))
            reader.return_value=[b,b]
            self.assertIsNone(call([b]))
            experience['participated']=False
            self.assertIsNone(call([b]))

if __name__=='__main__':unittest.main()
