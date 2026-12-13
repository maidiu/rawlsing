"""R5 author court over actual pinned G4 bytes. No live network/owner claims."""
import contextlib
import io
import json
import pathlib
import sys
import unittest
from unittest.mock import patch
import cei_slice as a
import cei_views as v

ROOT=pathlib.Path(__file__).resolve().parents[1]

def replay(root,*args):
    # Only external Git transport is replayed. Each actual source read is hash-checked
    # by the unchanged owner read_table; this does not pretend to be a real checkout.
    assert args[0]=='show' and len(args)==2
    cut,path=args[1].split(':',1)
    if path.startswith(a.G4) and pathlib.Path(path).name in (*a.TABLES,v.AGENDA):
        return (ROOT/'cuts'/cut/pathlib.Path(path).name).read_bytes()
    return (ROOT/'evidence'/cut/path).read_bytes()

def cli(*args):
    out=io.StringIO()
    with patch.object(a,'git',replay),patch.object(sys,'argv',['cei_slice.py',str(ROOT),*args]),contextlib.redirect_stdout(out):
        a.main()
    return out.getvalue(),json.loads(out.getvalue())

class BriefCourt(unittest.TestCase):
    def test_actual_c11_query_scope_and_expansion(self):
        full,f=cli('BUILD','--id','S-C11','--source','SRC04')
        brief,b=cli('BUILD','--brief','--id','S-C11','--source','SRC04','--mode','query')
        self.assertLess(len(brief.encode()),len(full.encode())*.55)
        self.assertEqual(b['source_specific']['holds'],f['source_specific']['record']['holds_by_mode']['query'])
        self.assertEqual(b['source_specific']['rights'],f['source_specific']['record']['rights']['query'])
        self.assertEqual(b['candidate']['protected_baseline'],f['recorded_baseline'])
        self.assertFalse(b['candidate']['field_authority']['operational_selection'])
        self.assertFalse(b['execution_authorized'])
        self.assertFalse(b['production_certified'])
        self.assertEqual(b['baseline']['source_lock'],f['baseline_source_lock'])
        _,raw=cli('FIELD','--id','S-C11','--field',b['expansion']['source_record'])
        self.assertEqual(raw['value']['holds_by_mode']['query'],b['source_specific']['holds'])
        self.assertEqual(raw['row_blob'],b['row_blob'])
        _,front=cli('FIELD','--id','S-C11','--field',b['expansion']['frontier'])
        self.assertEqual(front['value'],f['frontier'])
        _,receipts=cli('FIELD','--id','S-C11','--field',b['expansion']['receipts'])
        self.assertEqual(receipts['value'],f['receipts'])
    def test_real_i05_producer_and_exact_dynamic_reader(self):
        _,b=cli('BUILD','--brief','--id','S-I05','--source','SRC04','--mode','query')
        self.assertEqual(b['source_specific']['grade'],'NO_RECORD_AT_THIS_CUT_NOT_DENIAL')
        self.assertEqual(b['candidate']['work_disposition']['status'],'PRESERVED_PAUSED_FORGE__NO_NEW_EXECUTION_SELECTION')
        self.assertIn('CarrierNeutralResearchExecutor',b['actual_recorded']['producer_or_boundary'])
        _,f=cli('FIELD','--id','S-I05','--field',b['expansion']['frontier'])
        hit=next(x for x in f['value'] if x['path']=='rawlsing_next/pre553_s04_dynamic_research.py')
        self.assertEqual(hit['blob'],'248b231277c7a9a2803d0ec9f0efc134a2afcb88')
        self.assertEqual(hit['head'],'b27ef12958e3760c36bc6aff890ae57083ea5b4b')
        self.assertFalse(f['execution_authorized'])
    def test_base_occurrence_and_missing_field(self):
        _,b=cli('BUILD','--brief','--cut','base','--id','S-I05')
        self.assertNotIn('baseline',b)
        self.assertEqual(b['source_lock']['cut'],a.BASE)
        with self.assertRaisesRegex(ValueError,'UNKNOWN_FIELD_AT_EXACT_CUT'):
            cli('FIELD','--cut','base','--id','S-I05','--field','/functional_succession_r3/frontier')
        _,f=cli('FIELD','--cut','base','--id','S-I05','--field','/actual/first_import_call_or_absence')
        self.assertEqual(f['value'],b['actual_recorded']['first_import_call_or_absence'])
        self.assertEqual(f['row_blob'],b['row_blob'])
    def test_pointer_strictness(self):
        row=(b'example',{'a/b':{'~': [None,True,1]}})
        lock=a.source_lock(v.SEAMS,1)
        for index,expected in [(0,None),(1,True),(2,1)]:
            r=v.exact_field(row,f'/a~1b/~0/{index}',lock,a.blob)
            self.assertEqual(type(r['value']),type(expected));self.assertEqual(r['value'],expected)
        for pointer in ('/a~1b/~0/01','/a~1b/~0/-1','/missing','/a~1b/~0/3'):
            with self.subTest(pointer=pointer),self.assertRaisesRegex(ValueError,'UNKNOWN_FIELD_AT_EXACT_CUT'):
                v.exact_field(row,pointer,lock,a.blob)
        for pointer in ('a','/a~2b','/a~'):
            with self.subTest(pointer=pointer),self.assertRaisesRegex(ValueError,'INVALID_FIELD_POINTER'):
                v.exact_field(row,pointer,lock,a.blob)
    def test_unknown_mode_no_permission(self):
        _,b=cli('BUILD','--brief','--id','S-C11','--source','SRC04','--mode','not-a-mode')
        self.assertEqual(b['source_specific']['mode_record'],'NO_MODE_RECORD_AT_THIS_CUT_NOT_PERMISSION')
        self.assertIsNone(b['source_specific']['holds'])
        self.assertIsNone(b['source_specific']['rights'])
        self.assertFalse(b['execution_authorized'])
    def test_explicit_receive_identity_and_real_previews(self):
        for table, ident, name in [('COMPONENT_STATUS.jsonl','ROADMAP:S04.3','B05_S04_3_PROPOSAL.json'),
                                   ('CURRENT_SEAM_STATES.jsonl','S-I05','B05_I05_PROPOSAL.json'),
                                   ('CURRENT_SEAM_STATES.jsonl','S-F5','B05_F5_PROPOSAL.json')]:
            path=str(pathlib.Path(__file__).with_name(name))
            _,r=cli('RECEIVE','--table',table,'--id',ident,'--proposal',path)
            self.assertEqual(r['id'],ident)
            self.assertFalse(r['execution_authorized'])
            self.assertTrue(r['field_delta']['new'].startswith(r['field_delta']['old']+'\n'))
            with contextlib.redirect_stderr(io.StringIO()),self.assertRaises(SystemExit):
                cli('RECEIVE','--table',table,'--id','not-the-proposal','--proposal',path)

    def test_b05_exact_evidence_on_all_previews(self):
        for table, ident, name in [('COMPONENT_STATUS.jsonl','ROADMAP:S04.3','B05_S04_3_PROPOSAL.json'),
                                   ('CURRENT_SEAM_STATES.jsonl','S-I05','B05_I05_PROPOSAL.json'),
                                   ('CURRENT_SEAM_STATES.jsonl','S-F5','B05_F5_PROPOSAL.json')]:
            args=('RECEIVE','--table',table,'--id',ident,'--proposal',str(pathlib.Path(__file__).with_name(name)))
            _,preview=cli(*args)
            _,verified=cli(*args,'--verify-evidence')
            self.assertEqual(verified['preview_semantic_sha256'],preview['preview_semantic_sha256'])
            self.assertEqual(verified['evidence_verification'],'EXACT_LOCATOR_BYTES_CHECKED__QUALIFICATION_NOT_PROMOTED')
            self.assertFalse(verified['execution_authorized'])
            self.assertFalse(verified['production_certified'])
            self.assertEqual(len(verified['evidence']),2)
    def test_component_field_and_wrong_blob(self):
        _,r=cli('FIELD','--table','COMPONENT_STATUS.jsonl','--id','ROADMAP:S04.3','--field','/g4_missing_task')
        self.assertIn('native minority',r['value'])
        self.assertEqual(r['row_blob'],'8c9b8fbc5e4a840e4e13287218a52efeedf2e426')
        def corrupted(root,*args):return replay(root,*args)+b'!'
        with patch.object(a,'git',corrupted):
            with self.assertRaisesRegex(ValueError,'WRONG_BLOB'):
                a.read_table(ROOT,'COMPONENT_STATUS.jsonl',1)

if __name__=='__main__':unittest.main()
