"""Exact #1524 direct-owner test subset; no runtime replacement or mock.
Usage: PYTHONPATH=<exact UM_SOROK_ORGANISM_R3> python this.py <exact test file>
The original module's runtime/constitution imports and unrelated test classes
are omitted by AST selection, not changed in the production source. All ten
selected method bodies and original fixtures are unchanged.
"""
import ast, hashlib, pathlib, sys, unittest, json

def load_test_subset(path):
    raw=path.read_bytes()
    assert hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()=='46e3f2fbe24208f5fdd0d963e5fb59c9c5432a5a'
    tree=ast.parse(raw); keep=[]
    for n in tree.body:
        if isinstance(n,ast.ImportFrom) and n.module in ('um_sorok_organism.constitution','um_sorok_organism.runtime'): continue
        if isinstance(n,ast.ClassDef):
            if n.name!='R18WorldPower': continue
            n.body=[x for x in n.body if not (isinstance(x,ast.FunctionDef) and x.name=='test_compressed_provisioning_must_cross_actual_enforcement_boundary')]
        if isinstance(n,ast.If): continue
        keep.append(n)
    tree.body=keep; d={'__name__':'__a14_subset__'}
    exec(compile(tree,str(path),'exec'),d)
    return d

if __name__=='__main__':
    d=load_test_subset(pathlib.Path(sys.argv[1]))
    suite=unittest.defaultTestLoader.loadTestsFromTestCase(d['R18WorldPower'])
    assert suite.countTestCases()==10
    result=unittest.TextTestRunner(verbosity=2).run(suite)
    print(json.dumps(dict(tests=result.testsRun,failures=len(result.failures),errors=len(result.errors),skipped=len(result.skipped),scope='EXACT_DIRECT_MATERIAL_TEST_BODIES_ONLY__NO_RUNTIME_OR_COMPRESSION_COURT'),sort_keys=True))
    if not result.wasSuccessful(): sys.exit(1)
    # Matched forks from the same authored material state; no survey needed
    # for this direct world question, and no empirical law or actor selection issued.
    from um_sorok_organism.types import copy,digest
    w,a=d['initial']();d['enact'](w,a);w['holdings']['mother']['food']=0;w['clock']=3
    initial_digest=digest({'world':w,'actors':a});rows=[]
    for paid in (False,True):
        v,b=copy(w),copy(a); assert digest({'world':v,'actors':b})==initial_digest
        renewal=d['maintain_gate'](v,b,'father','home',d['AUTONOMOUS']) if paid else None
        if paid: assert renewal['status']=='PERFORMED'
        v['clock']=7;board=v['institutions']['household_food_board']
        before=v['sites']['home']['food']; nutrition=b['nadia']['body']['nutrition']; allowed=d['can_draw_shared_food'](v,'mother','home')
        result=d['perform_one_actual_feeding'](v,b,'mother','nadia','home',d['AUTONOMOUS'])
        assert board['food_rights']=='CONTROLLED' and before==14 and nutrition==0.78
        assert b['nadia']['self_model']=={}
        rows.append(dict(paid_renewal=paid,renewal=renewal,formal_rule=board['food_rights'],enforced_through=board['r18_enforced_through'],clock=v['clock'],controller_cash=v['accounts']['father'],allowed=allowed,feed=result,stock_before=before,stock_after=v['sites']['home']['food'],nutrition_before=nutrition,nutrition_after=b['nadia']['body']['nutrition']))
    assert rows[0]['feed']['status']=='PERFORMED' and rows[0]['stock_after']==13 and rows[0]['nutrition_after']==0.9
    assert rows[1]['feed']['status']=='BLOCKED' and rows[1]['stock_after']==14 and rows[1]['nutrition_after']==0.78
    assert rows[0]['formal_rule']==rows[1]['formal_rule'] and rows[0]['allowed'] and not rows[1]['allowed']
    print(json.dumps(dict(scope='MATCHED_AUTHORED_MATERIAL_FORKS__NO_EMPIRICAL_INPUT_OR_ACTOR_AUTHORITY',initial_digest=initial_digest,rows=rows),sort_keys=True))
