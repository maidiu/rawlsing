"""Extracted-current-source court; not full compose or native settlement."""
import json, math, unittest
# Exact seven-line loop from C 76670279, constitution.py blob 45d7e11f, lines 773–779.
SOURCE = '''actions={}
for fid,f in active.items():
    for a in f.get('enables',[]):
        status,why=eligible(constitution.body,a)
        if status:
            q=actions.setdefault(a,{'action':a,'score':.1,'basis':[],'opportunity':'ACQUIRED'})
            q['score']+=.24*f.get('strength',.5);q['basis'].append(fid)'''
PROPOSED=SOURCE.replace("for a in f.get('enables',[]):", "for a in dict.fromkeys(f.get('enables',[])):")
class Constitution: body=None

def evaluate(code,forms,allowed=('REST','SING')):
    scope={'active':forms,'constitution':Constitution(),'eligible':lambda body,a:(a in allowed,'fixture')}
    exec(compile(code,'<extracted-loop>','exec'),scope)
    return scope['actions']

def history(n):return {'rest':{'strength':.4,'enables':['REST']*n},'sing':{'strength':.6,'enables':['SING']}}
class Court(unittest.TestCase):
    def test_duplicate_rank_reversal(self):
        expected=[.196,.292,.388,1.252]
        for n,score in zip([1,2,3,12],expected):
            a=evaluate(SOURCE,history(n));self.assertAlmostEqual(a['REST']['score'],score);self.assertAlmostEqual(a['SING']['score'],.244)
            b=evaluate(PROPOSED,history(n));self.assertEqual(b,evaluate(PROPOSED,history(1)))
        self.assertLess(evaluate(SOURCE,history(1))['REST']['score'],.244)
        self.assertGreater(evaluate(SOURCE,history(2))['REST']['score'],.244)
    def test_distinct_forms_and_operations(self):
        forms={'r1':{'strength':.4,'enables':['REST','SING','REST']},'r2':{'strength':.3,'enables':['REST']}}
        a=evaluate(PROPOSED,forms);self.assertAlmostEqual(a['REST']['score'],.268);self.assertEqual(a['REST']['basis'],['r1','r2']);self.assertEqual(a['SING']['basis'],['r1'])
        self.assertEqual(list(a),['REST','SING'])
    def test_body_ineligibility_and_empty(self):
        self.assertEqual(evaluate(PROPOSED,history(12),allowed=()),{})
        self.assertEqual(evaluate(PROPOSED,{}),{})
        self.assertEqual(evaluate(PROPOSED,history(12),allowed=('SING',)),evaluate(SOURCE,history(1),allowed=('SING',)))
    def test_no_mutation(self):
        f=history(12);before=json.dumps(f,sort_keys=True);evaluate(PROPOSED,f);self.assertEqual(before,json.dumps(f,sort_keys=True))
if __name__=='__main__':
    unittest.main(verbosity=2)
