"""R37 owner-fixture derivative, distinct Other and lexical renewal.
Native package unchanged. The original selected formation receipt remains B.
"""
from pathlib import Path
import hashlib, unittest

p=Path(__file__).resolve().parent.parent/'source/tests/test_m1_ruh_repeated_mediation.py'
raw=p.read_bytes()
if hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()!='6a8e2e6faedb8dd8f8676991d343eda4289205d0':
    raise RuntimeError('fixture mismatch')
s=raw.decode()
def subst(old,new):
    global s
    if s.count(old)!=1:raise RuntimeError(('replacement count',old,s.count(old)))
    s=s.replace(old,new)
subst("if symbolic_mode and aid=='b':","if symbolic_mode and aid in ('b','c'):")
subst("if not phase['speech']:return {'task':task,'action':'WAIT'}","if not phase['speech'] or aid!=phase.get('speaker','b'):return {'task':task,'action':'WAIT'}")
subst("                    peers=[b]", "                    c=adult('c','C');c['forms']['ordinary-speech']=deepcopy(b['forms']['ordinary-speech']);c['forms']['ordinary-speech']['actor']='c'\n                    peers=[b,c]")
subst("for x,y in [('a','b'),('b','a')]]})","for x,y in [('a','b'),('b','a'),('a','c'),('c','a')]]})")
subst("                        phase.update(speech=True,subsequent=True,words='The weather is ordinary.')\n                        self.assertEqual(r.step('b')['status'],'PERFORMED')", "                        self.assertEqual(basis['source_actor'],'b')\n                        phase.update(speech=True,subsequent=True,speaker='c',words='You do not have to earn quiet.')\n                        self.assertEqual(r.step('c')['status'],'PERFORMED')")
subst("                        phase['words']=basis['received_words']\n                        self.assertEqual(r.step('b')['status'],'PERFORMED')", "                        phase['words']=basis['received_words']\n                        self.assertEqual(r.step('c')['status'],'PERFORMED')")
subst("                        if participation_mode:\n                            phase.update(speech=False,participation='elect')", "                        self.assertEqual(a['forms']['articulation']['historical_formation']['symbolic_recognition_basis'],basis)\n                        self.assertEqual(recognition_offers[-1][0]['source_actor'],'c')\n                        self.assertEqual(recognition_offers[-1][0]['words_digest'],basis['words_digest'])\n                        self.assertNotEqual(recognition_offers[-1][0]['event_ref'],basis['event_ref'])\n                        self.assertTrue(historical_form_standing(a,a['forms']['articulation']))\n                        print('OTHER_TRANSFER',basis['source_actor'],recognition_offers[-1][0]['source_actor'],'PARAPHRASE_NO_RECRUITMENT', 'EXACT_RECRUITMENT','ORIGINAL_BASIS_CONSERVED')\n                        if participation_mode:\n                            phase.update(speech=False,participation='elect')")
ns={'__name__':'fixture_derivative'}
exec(compile(s,str(p),'exec'),ns)
for mode in (__import__('sys').argv[1:] or ['admit']):
    print('MODE',mode)
    ns['RepeatedConfiguration']().arm('APPROACH','admit',symbolic_mode='admit',participation_mode=mode)
    print('PASS',mode)
