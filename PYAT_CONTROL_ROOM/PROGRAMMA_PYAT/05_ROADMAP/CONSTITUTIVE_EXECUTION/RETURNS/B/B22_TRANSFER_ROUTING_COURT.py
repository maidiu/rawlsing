"""Detached control-flow court; no native owner, Z3, or source issuance.
Run against an exact original or patched participation.py via argv.
"""
import ast
from dataclasses import dataclass
from itertools import combinations_with_replacement, product
from pathlib import Path
from types import SimpleNamespace as NS, ModuleType
import sys

@dataclass(frozen=True)
class TransferRound:
    discovery: object
    tests: tuple
    request: object


def load(path):
    tree = ast.parse(Path(path).read_text())
    node = next(n for n in tree.body if isinstance(n, ast.FunctionDef)
                and n.name == 'investigate_transfer')
    env = dict(TransferRound=TransferRound, prod=__import__('math').prod)
    exec(compile(ast.Module(body=[node],type_ignores=[]), str(path), 'exec'), env)
    return env


def mathematical_witness():
    cells = tuple(product(range(2), repeat=3))
    laws = [rows for rows in combinations_with_replacement(cells,4)
            if all(sum(c[i] for c in rows)==2 for i in range(3))]
    signature = lambda rows: tuple(sum(c[:2]==xy for c in rows) for xy in product(range(2), repeat=2))
    decisions = {}
    for rows in laws:
        decisions.setdefault(signature(rows),set()).add((1,1,1) in rows)
    assert any(v=={False,True} for v in decisions.values())
    assert decisions[(0,2,2,0)]=={False}
    return len(laws),len(decisions)


def trial(path, mode):
    env=load(path)
    log=[]
    q=('X','Y'); other=('X','Z')
    class Study:
        panels={('X',):None,('Y',):None,('Z',):None}
        def evidence(self): return None,dict.fromkeys('XYZ',(0,1)),None
        def project(self, axes):
            log.append(('project',axes))
            return {'answer': object() if mode in ('retained','retained_preferred') and axes==q else None}
    study=Study(); study.panels=dict(study.panels)
    rival=NS(narrow='n',broad='b',unseen=NS(cells=()))
    discovery=NS(rivals=(rival,))
    def discover(*a,**kw): return discovery
    def reach(*args,**kw):
        resolved=q in study.panels or other in study.panels or mode=='settled'
        return NS(conclusion='IMPOSSIBLE' if resolved else 'DEPENDS_ON_COHORT',
                  packages=() if resolved or mode in ('retained','no_offer','settled') else ((other,),))
    def portfolio(pending, menu, cost, jobs, remaining, **kw):
        log.append(('plan',jobs))
        return (other,) if jobs else ()
    def receive(s, request, issuer):
        if mode in ('retained','retained_preferred') and request==q:
            log.append(('retained',request)); s.panels[q]=None; return True,0
        if issuer is None: return False,0
        log.append(('fresh',request)); s.panels[request]=None; return True,1
    for name, fn, attr in [('mastra.referrals',portfolio,'_portfolio'),('mastra.rivals',receive,'_receive')]:
        module=ModuleType(name); setattr(module,attr,fn); sys.modules[name]=module
    env.update(discover_profiles=discover,reach=reach)
    jobs=1 if mode in ('fresh','retained_preferred') else 0
    trail=env['investigate_transfer'](None,study,None,None,None,admitted=(),min_excluded=1,
            offers=(q,other),jobs=jobs,issuer=(lambda q: object()) if jobs else None)
    return [r.request for r in trail],log,trail[-1].tests[0][0].conclusion


if __name__=='__main__':
    print('finite laws, offered signatures:',mathematical_witness())
    path=sys.argv[1]; old='--old' in sys.argv
    q=('X','Y'); other=('X','Z')
    for mode, expected in [('retained',([q,None],'IMPOSSIBLE')),
            ('retained_preferred',([q,None],'IMPOSSIBLE')),
            ('no_offer',([None],'DEPENDS_ON_COHORT')),
            ('settled',([None],'IMPOSSIBLE')),
            ('fresh',([other,None],'IMPOSSIBLE')),
            ('preview',([other],'DEPENDS_ON_COHORT'))]:
        requests,log,conclusion=trial(path,mode)
        if old and mode=='retained':
            assert (requests,conclusion)==([None],'DEPENDS_ON_COHORT')
            print('ADVERSE reproduced:',mode,requests,conclusion); continue
        if old and mode=='retained_preferred':
            assert (requests,conclusion)==([other,None],'IMPOSSIBLE')
            print('ADVERSE unnecessary fresh:',mode,log); continue
        assert (requests,conclusion)==expected,(mode,requests,conclusion,log)
        if mode.startswith('retained'): assert not any(a=='fresh' for a,_ in log)
        if mode=='settled': assert not log
        if mode=='preview': assert not any(a=='fresh' for a,_ in log)
        print('PASS',mode,requests,conclusion,log)
