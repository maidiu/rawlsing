"""Exact R4 independent court. No actual native authority or selection.
Stage immutable A source in a/, 8 pinned registers and agenda in cuts/, receipt
bytes under evidence/<commit>/<path>. The actual CLI uses a disposable git show
replay of those verified connector-fetched bytes, not a live repository.
"""
import copy, json, pathlib, sys, unittest, subprocess, os, tempfile
from unittest.mock import patch
ROOT=pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'a'))
import cei_slice as a
import cei_views as v

def rows(table, side):
    key,old,new=a.TABLES[table]; raw=(ROOT/'cuts'/(a.BASE,a.CANDIDATE)[side]/table).read_bytes()
    return a.load(raw,key,(old,new)[side])

def lookup(root,*args):
    assert args[0]=='show' and len(args)==2
    cut,path=args[1].split(':',1)
    if path.startswith(a.G4) and pathlib.Path(path).name in (*a.TABLES,v.AGENDA):
        return (ROOT/'cuts'/cut/pathlib.Path(path).name).read_bytes()
    return (ROOT/'evidence'/cut/path).read_bytes()

class ActualCourt(unittest.TestCase):
    def test_every_exact_relation_and_endpoint_on_both_cuts(self):
        total=0; scopes=0
        for side in (0,1):
            s=rows(v.SEAMS,side); idx=rows(v.INDEX,side);lock=a.source_lock(v.SEAMS,side)
            ids=set(s)|{e for _,r in s.values() for e in (r['original_G2'].get('from'),r['original_G2'].get('to'),r['original_G2'].get('from_section'),r['original_G2'].get('to_section')) if e in idx}
            for id in sorted(ids):
                whole=v.impact(s,idx,id,lock,a.blob,limit=100)
                expected=[k for k,(_,r) in s.items() if k==id] if id in s else [k for k,(_,r) in s.items() if id in (r['original_G2'].get('from'),r['original_G2'].get('to'),r['original_G2'].get('from_section'),r['original_G2'].get('to_section'))]
                self.assertEqual([e['id'] for e in whole['relations']['items']],expected)
                self.assertEqual(whole['relations']['total'],len(expected))
                got=[]
                for off in range(0,len(expected),3):
                    got.extend(v.impact(s,idx,id,lock,a.blob,offset=off,limit=3)['relations']['items'])
                self.assertEqual(got,whole['relations']['items'])
                for group in whole['required_groups']:
                    self.assertEqual({x['edge'] for x in group['members']},{k for k,(_,r) in s.items() if r['original_requiredness']=='MUST' and r['original_G2']['to']==group['destination']})
                    self.assertEqual(group['satisfaction'],'NOT_ESTABLISHED__NO_CROSS_CUT_OR_GRADE_PROMOTION')
                for e in whole['relations']['items']:
                    self.assertEqual(e['source_occurrence']['row_blob'],a.blob(s[e['id']][0])); self.assertFalse(e['actual_operation_verified_by_view'])
                self.assertFalse(whole['execution_authorized']);total+=len(expected);scopes+=1
        print('actual scopes',scopes,'relation occurrences',total)

    def test_actual_frontier_pins_and_residuals_both_cuts(self):
        agenda=(ROOT/'cuts'/a.BASE/v.AGENDA).read_bytes()
        for side in (0,1):
            s=rows(v.SEAMS,side);idx=rows(v.INDEX,side);lock=a.source_lock(v.SEAMS,side)
            result=v.frontier(s,idx,'PYAT:ASTRA:N4',lock,a.blob,agenda,a.BASE,limit=100)
            self.assertEqual(result['agenda']['planning_front'],'UNFILLED_AT_EXACT_DESIGNATED_CUT')
            ids={x['id'] for x in result['residuals']['items']}
            for item in result['shared_exact_frontier_occurrences']:
                for id in item['edges']:
                    self.assertIn(id,ids)
                    self.assertTrue(any(all(x.get(k)==item[k] for k in ('head','path','blob')) for x in s[id][1]['functional_succession_r3']['frontier']))
            for item in result['shared_exact_residual_text']:
                for id in item['edges']:
                    r=s[id][1];self.assertIn(item['text'],r.get('functional_succession_r3',{}).get('remaining',[r['smallest_next_work']]))
            self.assertFalse(result['production_certified'])

    def test_real_receive_previews_no_mutation_and_exact_receipt_bytes(self):
        for filename,table in [('B03_I03_PROPOSAL.json',v.SEAMS),('B03_S04_4_PROPOSAL.json','COMPONENT_STATUS.jsonl')]:
            proposal=a.strict_json((ROOT/'a'/filename).read_bytes());rr=rows(table,1);prior=copy.deepcopy(rr[proposal['id']]);lock=a.source_lock(table,1)
            result=v.receive_preview(rr,proposal,lock,a.blob,a.same_value)
            for item in proposal['evidence']:
                self.assertEqual(a.blob(lookup(ROOT,'show',item['commit']+':'+item['path'])),item['blob'])
            self.assertEqual(rr[proposal['id']],prior); self.assertFalse(result['execution_authorized'])
            self.assertEqual(result,v.receive_preview(rr,proposal,lock,a.blob,a.same_value))
            with self.assertRaisesRegex(ValueError,'STALE_OR_CROSS_CUT'):v.receive_preview(rows(table,0),proposal,a.source_lock(table,0),a.blob,a.same_value)
            print('exact receipt preview',filename,result['preview_semantic_sha256'])

    def test_actual_r4_explicit_nonpromotion(self):
        s=rows(v.SEAMS,1);idx=rows(v.INDEX,1);lock=a.source_lock(v.SEAMS,1)
        view=v.impact(s,idx,'PYAT:ASTRA:N10W',lock,a.blob,limit=100)
        self.assertEqual({m['producer'] for g in view['required_groups'] if g['destination']=='PYAT:ASTRA:N10W' for m in g['members']},{'PYAT:ASTRA:N9','PYAT:ASTRA:N10E'})
        self.assertFalse(view['production_certified'])
        with self.assertRaisesRegex(ValueError,'UNKNOWN_NATIVE_SCOPE'):v.impact(s,idx,'invented-native',lock,a.blob)

if __name__=='__main__':unittest.main(verbosity=2)
