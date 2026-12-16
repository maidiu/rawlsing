from fractions import Fraction as F
from test_B73_ADAPTIVE_JOINT_POLICY import run
from B71_JOINT_INQUIRY import Budget


def test_terminal_solver_hold_is_not_exhaustive():
    for opts in (dict(depth=0),dict(cost_cap=F(0)),dict(sizes=(99,))):
        p=run(solver_options={'variable_cap':1},**opts)['root']
        assert not p['guaranteed'] and not p['exhaustive']
        assert p['status'].startswith('HELD')
        assert any(s=='HELD' for _,s in p['classification'])


def test_proved_children_do_not_erase_unknown_cheaper_stop(monkeypatch):
    original=Budget.ask
    def ask(self,p,claims):
        if any(len(ss)>1 for ss,_ in p.groups):
            # Only block an unresolved node; fully measured leaves stay real.
            return dict(status='HELD',reason='DEMONSTRATION_OF_LOCAL_SOLVER_HOLD')
        return original(self,p,claims)
    monkeypatch.setattr(Budget,'ask',ask)
    r=run(depth=1,sizes=('ALL',))['root']
    assert r['guaranteed'] and r['status']=='PROVED_POLICY'
    assert not r['exhaustive'] and r['worst_cost']==3
