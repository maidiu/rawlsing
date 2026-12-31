"""Execute the locked control in its own expected directory layout."""
import ast
import re
import unicodedata
from pathlib import Path
from tempfile import TemporaryDirectory
from types import ModuleType

from .check import check, ROOT, hash_file, lock_checks

EXTRA = frozenset("""
conscience_sidecar witness remorse deception seduction play fantasy habit reflection
private_tip_act private_tip_kind material_gravity_step force_winner mind_key
sociology ideology clinical health roman surveillance hegemony sovereignty
rhythm dialogue coordinate bodily respondent therapist therapy embryo mother
doctor diagnosis capitalism insulin family moral parenthood god religion
depression patient pathology emotional sickness
outcome disposition posture coercion punishment punitive desire rivalry
empire domination capital clinical covermask fantasy newborn childhood
adult kin hunger money payment remittance household appropriation alienation
motherhood speculation politics insurance fever shame sorrow hero mania
quota surgical hegemony command speculation loyalty shame love audit
toddler generosity refusal enclosure sanction command reciprocal church
archetype ideology identity compassion empathy empathy care craft lender
gravity wearer organismic regime motivation agency pathology spirit mask
uhud rapture clinician embryo christian marxist ideological worker sponsor
rehem nafs deity god womb satan appropriation survey endpoint
""".split())


def purity(code,world):
    forbidden={'dunya_i','um_sorok_organism','decision_d3_forms0_readonly_spec',
               'astra_wp3','astra_wp2','germinal_dialectic_frozen_462ffae6',
               'pickle','random','ctypes','socket','requests','subprocess'}
    banned={'germ','bounds','_people','history','_stream','centers','_rows',
            'motivation','personality','disposition','diagnosis','ideology',
            'winner_flag','covermask','trait','motive','force_winner','mind_key'}
    for node in ast.walk(ast.parse(code)):
        check(not isinstance(node,(ast.Assert,ast.Div)), 'nonintegral or removable')
        if isinstance(node,ast.Constant):
            check(type(node.value) not in (float,complex),'constant')
        if isinstance(node,(ast.Import,ast.ImportFrom)):
            names=([node.module or ''] if isinstance(node,ast.ImportFrom) else [])+[a.name for a in node.names]
            check(not any(set(n.split('.'))&forbidden for n in names), 'legacy or impure')
        if isinstance(node,ast.Call) and isinstance(node.func,ast.Name):
            check(node.func.id not in ('float','eval','exec','__import__'), 'dynamic')
        if world:
            for name in (getattr(node,'attr',None),getattr(node,'id',None),
                         getattr(node,'arg',None),getattr(node,'name',None),
                         getattr(node,'value',None)):
                if isinstance(name,str):
                    check(name.lower() not in banned,('world access',name))


def world_checks():
    probes=('x.germ','x.bounds','a._people','x=1.2','x=a/b','assert x',
        'import dunya_i','from um_sorok_organism import x','x.disposition','motive=2',
        'x=__import__("foo")','x=getattr(a,"history")')
    for code in probes:
        try:
            purity(code,True)
        except AssertionError:
            continue
        raise AssertionError(code)
    world={}
    for f in sorted((ROOT/'dunya_wp4').rglob('*.py')):
        purity(f.read_text(),True)
        world[f.name]=hash_file(f)
    check(world,'empty world')
    return dict(files=world,probes=len(probes))


def extended(kernel):
    ids = literals = 0
    for p in sorted(kernel.glob('*.py')):
        purity(p.read_text(),False)
        check(p.stem not in EXTRA, p.name)
        for n in ast.walk(ast.parse(p.read_text(encoding='utf-8'))):
            check(not isinstance(n, ast.Assert), 'removable control')
            names = []
            if isinstance(n, (ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)):
                names.append(n.name)
            elif isinstance(n, ast.keyword):
                names.append(n.arg or '')
            elif isinstance(n, ast.ImportFrom):
                names.append(n.module or '')
            elif isinstance(n, ast.Name):
                names.append(n.id)
            elif isinstance(n, ast.Attribute):
                names.append(n.attr)
            elif isinstance(n, ast.arg):
                names.append(n.arg)
            elif isinstance(n, ast.alias):
                names.extend((n.name, n.asname or ''))
            elif isinstance(n, ast.Constant) and type(n.value) is str:
                literals += 1
                names.append(n.value)
            for name in names:
                ids += 1
                unfolded = unicodedata.normalize('NFKD', name)
                raw = ''.join(ch for ch in unfolded if not unicodedata.combining(ch))
                split = re.sub('([a-z])([A-Z])', r'\1_\2', raw).casefold()
                tokens = set(re.findall('[a-z]+', split))
                if p.name == 'base.py' and name == 'astra_reciprocal':
                    # The immutable predecessor import namespace.
                    tokens.discard('reciprocal')
                deny = ('ruh_points','u_emp','force_winner','mind_key','private_tip',
                        'cover:', 'field_via_bond', 'treat_as', 'pre_graded',
                        'vitality_route','ground_truth','cover_mask')
                check(not (tokens & EXTRA) and raw.casefold() not in EXTRA
                      and not any(k in split for k in deny), (p.name, name))
            check(not isinstance(n, ast.Constant) or type(n.value) not in (float, complex),
                  (p.name, 'inexact constant'))
            if isinstance(n, ast.Compare):
                strings = [x.value for x in (n.left,*n.comparators)
                           if isinstance(x,ast.Constant) and type(x.value) is str]
                check(not strings or strings==['INTERPRET_ONLY'], (p.name,strings))
            if isinstance(n, (ast.Import, ast.ImportFrom)):
                mods = [n.module] if isinstance(n, ast.ImportFrom) else [a.name for a in n.names]
                for mod in mods:
                    check((mod or '').split('.')[0] not in {'enum', 'random', 'pickle', 'socket',
                                                             'ctypes', 'subprocess', 'requests'},
                          (p.name, mod))
    return {'identifiers_and_literals': ids, 'string_nodes': literals}


def run():
    locks = lock_checks()
    origin = ROOT/'proofs/authority/controls.py'
    code = origin.read_bytes()
    tree = ast.parse(code)
    body = [node for node in tree.body
            if (isinstance(node, ast.Assign)
                and getattr(node.targets[0], 'id', '').startswith('FORBIDDEN_'))
            or (isinstance(node, ast.FunctionDef)
                and node.name in {'need', 'ast_noun_free_audit'})]
    check(len(body) == 6, 'control dependencies')
    with TemporaryDirectory() as temp:
        root = Path(temp)
        kernel, host = root/'astra_engage_iii', root/'dunya_ii_pass3'
        kernel.mkdir()
        host.mkdir()
        (host/'controls.py').write_bytes(code)
        actual = {}
        for p in sorted((ROOT/'astra_wp4').glob('*.py')):
            (kernel/p.name).write_bytes(p.read_bytes())
            actual[p.name] = hash_file(p)
            check(hash_file(kernel/p.name) == actual[p.name], p.name)
        check(actual and not list((ROOT/'astra_wp4').glob('*/*.py')), 'kernel coverage')
        controls = ModuleType('controls')
        controls.__dict__.update(ast=ast, HERE=host, C=root)
        exec(compile(ast.Module(body=body, type_ignores=[]), str(origin), 'exec'),
             controls.__dict__)
        report = controls.ast_noun_free_audit()
        check(report['checked_kernel_modules'] == list(actual), 'control coverage')
        extra = extended(kernel)
        for rel in locks:
            if rel.startswith('base/'):
                (kernel/Path(rel).name).write_bytes((ROOT/rel).read_bytes())
        combined = controls.ast_noun_free_audit()
        check(len(combined['checked_kernel_modules']) == len(actual)+7, 'base coverage')
        failed = []
        probe = root/'extended'
        probe.mkdir()
        # Use a separate canary stage for the stricter successor-only extension.
        for j, sample in enumerate(('import sqlite3', 'x = "questionnaire"',
                                    'def f(inflammatory_load): pass', 'force_winner = 1',
                                    'class CovertPosture: pass', 'x = "cover:abc"',
                                    'from enum import Enum', 'z = 1e-9',
                                    'def f(ruh_points): pass','e = "Reḥem"',
                                    'o = dict(mind_key=True)', 'x = "SALVAGE_OUTCOME"',
                                    'class AppetiteDisposition: pass',
                                    'x = site == "x"', 'assert True')):
            (kernel/'canary.py').write_text(sample)
            try:
                if j < 3:
                    controls.ast_noun_free_audit()
                else:
                    (probe/'canary.py').write_text(sample)
                    extended(probe)
            except AssertionError:
                failed.append(j)
        check(failed == list(range(15)), ('inactive audit',failed))
    return {'world':world_checks(),'origin': locks['proofs/authority/controls.py'], 'applied': report,
            'including_immutable_base': combined, 'kernel_sha256': actual, 'extra': extra, 'canaries_rejected': len(failed),
            'export': locks, 'scope': 'inherited audit of successor and immutable base, extra audit of successor'}


if __name__ == '__main__':
    print(run()['applied'])
