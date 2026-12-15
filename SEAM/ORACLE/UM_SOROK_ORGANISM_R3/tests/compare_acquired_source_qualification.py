"""Exact H48 baseline vs one-pass source qualification, actual life courses."""
import ast,sys,unittest
from pathlib import Path
from collections import Counter
from dataclasses import asdict
from um_sorok_organism import constitution as co, historical_formation as hf
from um_sorok_organism.types import digest
from unittest.mock import patch
import um_sorok_organism.runtime as rt

REFERENCE=Path(sys.argv[1]);source=REFERENCE.read_text();node=next(x for x in ast.parse(source).body if isinstance(x,ast.FunctionDef) and x.name=='compose')
node.name='reference_compose';tree=ast.Module(body=[node],type_ignores=[]);ast.fix_missing_locations(tree);env=dict(co.__dict__);exec(compile(tree,str(REFERENCE),'exec'),env);reference=env['reference_compose'];candidate=co.compose
counts=Counter();calls=Counter();original=hf.historical_form_standing
phase=['idle']
def tally(*a,**kw):
    calls[phase[0]]+=1;return original(*a,**kw)
def compare(constitution,access,limit=50):
    identity=digest({'constitution':asdict(constitution),'access':asdict(access)})
    phase[0]='reference';x=reference(constitution,access,limit)
    if identity!=digest({'constitution':asdict(constitution),'access':asdict(access)}):raise AssertionError('REFERENCE_MUTATED_INPUT')
    phase[0]='candidate';y=candidate(constitution,access,limit)
    if x!=y:raise AssertionError('COMPOSITION_NOT_IDENTICAL')
    if identity!=digest({'constitution':asdict(constitution),'access':asdict(access)}):raise AssertionError('COMPOSITION_MUTATED_INPUT')
    phase[0]='idle';counts['compares']+=1
    return y
# Import actual owner tests after patching compose, including runtime's alias.
with patch.object(co,'compose',compare),patch.object(rt,'compose',compare),patch.object(hf,'historical_form_standing',tally):
    import test_h21_m1_contrary_encounter as h21
    import test_h48_m1_private_product_access as h48
    suite=unittest.TestSuite([h21.ContraryEncounter('test_changed_lived_course_can_differentiate_without_erasing'),h48.PrivateProductAccess('test_continuing_product_access_and_activity')]);result=unittest.TextTestRunner(verbosity=2).run(suite)
if not result.wasSuccessful() or counts['compares']==0 or calls['candidate']>=calls['reference']:raise SystemExit(1)
print('MATCHED_COMPOSITIONS',dict(counts),'HISTORICAL_STANDING_CALLS',dict(calls),flush=True)
