"""Pass 3.1 Remont fail-closed release, AST noun-free & pure-membrane audit, severed forms-monolith check, and tree checks preserving frozen controls, Pass 1, and Pass 2."""
import ast
import hashlib
import inspect
import json
import os
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
C = HERE.parent
ROOT = C.parents[1]
if str(ROOT / 'SEAM/ORACLE/UM_SOROK_ORGANISM_R3') not in sys.path:
    sys.path.insert(0, str(ROOT / 'SEAM/ORACLE/UM_SOROK_ORGANISM_R3'))
if str(ROOT / 'SEAM/NEIGHBORMULCH') not in sys.path:
    sys.path.insert(0, str(ROOT / 'SEAM/NEIGHBORMULCH'))
if str(C) not in sys.path:
    sys.path.insert(0, str(C))

KERNEL = 'cdd68bb7a5f4f1801d25c90949dca95dd8acebbb'
D1 = '462ffae6dbe79faa5c36b2cdc1083c8c98d42440'
OWNER = '20011085314017b997bc0ec93e328d0b5980ce02'
PASS1_EVIDENCE_SHA256 = '43d5da0e547a173bfd53fa72bfdd345f4b73bfb78e3f6d7c4dd0ebba0f21d436'
PASS2_EVIDENCE_SHA256 = 'c5046f3990488461340b9d39a795b62de7b78262656774ab2c1533751e70a686'
BASE = 'GERMINAL-DIALECTIC/construction/'
TREES = {
    KERNEL: {
        BASE + k: v
        for k, v in {
            'astra_reopen': 'db5d220ade677bc75676b46601e06dee362bcdad',
            'astra_r102': 'ff9a9c3588d1a46a445ac15c5ef23dc1e223caa4',
            'astra_smr': '88c05b97eae2a2a222c6f0a318f935da0265eccc',
            'astra_reciprocal': '00128155e0e3c5435113da4d0023ed42d7f5d19b',
            'astra_nucleus': 'ca4db34873e2d69d4fe1f075d774420033ff981e',
            'carbon_confrontation': 'ccef1010aafbd07d858327eb34e267195279c419',
        }.items()
    },
    D1: {BASE + 'dunya_i': '63fec671a05e47da387aaf7edc40de616881e7f8'},
    OWNER: {
        'SEAM/ORACLE/UM_SOROK_ORGANISM_R3': 'fe6e4f8185f99edf6fba419b178bca20b56f01a1',
        'SEAM/NEIGHBORMULCH': '8ec894e81027fb89c0227ef57a49593b24adec3c',
    },
}

FORBIDDEN_KERNEL_IMPORTS = frozenset({
    'dunya_i',
    'dunya_ii',
    'dunya_ii_pass2',
    'dunya_ii_pass3',
    'um_sorok_organism',
    'neighbor_runtime',
    'sqlite3',
    'openai',
    'anthropic',
    'google',
})

FORBIDDEN_MEMBRANE_WORLD_NOUNS = frozenset({
    'inflammatory_load',
    'anesthetic_masking',
    'chronic_siege_ticks',
    'consecutive_wake_hours',
})

FORBIDDEN_KERNEL_DOMAIN_LITERALS = frozenset({
    'embodied_shared_provision',
    'cloth_stock',
    'purses_lbp',
    'questionnaire',
    'survey_answers',
    'arabbar',
    'manic',
    'pickup_truck',
    'han_solo',
    'mariam',
    'salwa',
    'rima',
    'nadia',
    'tariq',
})

FORBIDDEN_CRUSTY_FORMS_MONOLITHS = frozenset({
    'relational_metabolism',
    'expectation_afterlife',
    'co_regulation_history',
    'historical_private_self',
    'cultural_mediation',
    'artifact_activity',
    'psychodynamics',
    'parents',
    'historical_parent_bridge',
})


def need(value, why):
    if not value:
        raise AssertionError(why)


def git(*args):
    return subprocess.run(
        ['git', '--no-replace-objects', '-C', str(ROOT), *args],
        check=True,
        stdout=subprocess.PIPE,
    ).stdout


def pins():
    need(Path(os.fsdecode(git('rev-parse', '--show-toplevel').strip())).resolve() == ROOT, 'root')
    for sha, paths in TREES.items():
        need(git('rev-parse', '--verify', sha + '^{commit}').decode().strip() == sha, sha)
        for path, expected in paths.items():
            need(git('rev-parse', '--verify', sha + ':' + path).decode().strip() == expected, path)
        for flags in ([], ['--cached']):
            git('diff', '--exit-code', '--no-ext-diff', '--no-textconv', *flags, sha, '--', *paths)
        need(not git('ls-files', '--others', '--exclude-standard', '--', *paths), 'untracked control')
        sparse = {
            line[2:]
            for line in git('ls-files', '-t', '-z', '--', *paths).split(b'\0')
            if line.startswith(b'S ')
        }
        for line in git('ls-tree', '-r', '-z', sha, '--', *paths).split(b'\0'):
            if not line:
                continue
            meta, raw = line.split(b'\t', 1)
            mode, kind, oid = meta.split()
            f = ROOT / os.fsdecode(raw)
            if (
                not f.exists()
                and not f.is_symlink()
                and sha == OWNER
                and raw in sparse
                and (b'/docs/' in raw or b'/tests/' in raw)
            ):
                continue
            need(kind == b'blob' and f.is_symlink() == (mode == b'120000'), f)
            data = os.fsencode(os.readlink(f)) if f.is_symlink() else f.read_bytes()
            actual = hashlib.sha1(b'blob %d\0' % len(data) + data).hexdigest().encode()
            need(actual == oid, f'byte drift {f}')

    # Verify frozen Pass 1 and frozen Pass 2 remain 0-byte untouched
    for label, ev_rel, expected_sha, folders in (
        ('Pass 1', 'dunya_ii/evidence.json', PASS1_EVIDENCE_SHA256, ('astra_engage', 'dunya_ii')),
        ('Pass 2', 'dunya_ii_pass2/evidence.json', PASS2_EVIDENCE_SHA256, ('astra_engage_ii', 'dunya_ii_pass2')),
    ):
        ev_path = C / ev_rel
        need(ev_path.is_file(), f'missing {label} evidence.json')
        ev_bytes = ev_path.read_bytes()
        need(hashlib.sha256(ev_bytes).hexdigest() == expected_sha, f'{label} evidence drifted')
        bank = json.loads(ev_bytes)
        actual = {
            str(f.relative_to(C)): hashlib.sha256(f.read_bytes()).hexdigest()
            for folder in (C / x for x in folders)
            for f in sorted(folder.glob('*.py'))
        }
        need(actual == bank['sources'], f'{label} source files mutated')
    return TREES


def ast_noun_free_audit() -> dict:
    """Verifies astra_engage_iii is pure/noun-free (including membrane identifiers) & dunya_ii_pass3 imports 0 crusty forms monoliths."""
    kernel_dir = C / 'astra_engage_iii'
    checked_kernel = []
    for py_file in sorted(kernel_dir.glob('*.py')):
        src = py_file.read_text(encoding='utf-8')
        tree = ast.parse(src, filename=str(py_file))
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    top = alias.name.split('.')[0]
                    need(top not in FORBIDDEN_KERNEL_IMPORTS, f'forbidden import {top} in {py_file.name}')
            elif isinstance(node, ast.ImportFrom) and node.module:
                top = node.module.split('.')[0]
                need(top not in FORBIDDEN_KERNEL_IMPORTS, f'forbidden from-import {top} in {py_file.name}')
            elif isinstance(node, ast.Name):
                need(node.id not in FORBIDDEN_MEMBRANE_WORLD_NOUNS, f'world/medical membrane noun {node.id} in {py_file.name}')
            elif isinstance(node, ast.Attribute):
                need(node.attr not in FORBIDDEN_MEMBRANE_WORLD_NOUNS, f'world/medical membrane attr {node.attr} in {py_file.name}')
            elif isinstance(node, ast.arg):
                need(node.arg not in FORBIDDEN_MEMBRANE_WORLD_NOUNS, f'world/medical membrane arg {node.arg} in {py_file.name}')
            elif isinstance(node, ast.Constant) and isinstance(node.value, str):
                low = node.value.casefold()
                for bad in FORBIDDEN_KERNEL_DOMAIN_LITERALS:
                    need(bad not in low, f'domain-bearing string literal {node.value!r} in {py_file.name}')
        checked_kernel.append(py_file.name)

    checked_host = []
    for py_file in sorted(HERE.glob('*.py')):
        if py_file.name == 'controls.py':
            checked_host.append(py_file.name)
            continue
        tree = ast.parse(py_file.read_text(encoding='utf-8'), filename=str(py_file))
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    parts = set(alias.name.split('.'))
                    need(not (parts & FORBIDDEN_CRUSTY_FORMS_MONOLITHS), f'crusty monolith import {alias.name} in {py_file.name}')
            elif isinstance(node, ast.ImportFrom) and node.module:
                parts = set(node.module.split('.')) | {a.name for a in node.names}
                need(not (parts & FORBIDDEN_CRUSTY_FORMS_MONOLITHS), f'crusty monolith from-import {node.module} in {py_file.name}')
        checked_host.append(py_file.name)

    return {
        'checked_kernel_modules': checked_kernel,
        'checked_host_modules': checked_host,
        'zero_forbidden_imports': True,
        'pure_algebraic_membrane_verified': True,
        'zero_crusty_forms_monoliths_imported': True,
    }


def origins_p3(rt, aid):
    from astra_engage_iii import GermP3, ParticipantP3, RuhP3
    import germ
    import material
    import neighbor_runtime
    import nucleus
    from um_sorok_organism import storage, world

    p = rt.person(aid)
    need(type(p) is ParticipantP3 and type(p) is not nucleus.Participant, 'pass3 participant')
    need(Path(inspect.getfile(type(rt))).resolve() == HERE / 'runtime.py', 'pass3 runtime')
    need(Path(inspect.getfile(type(p))).resolve() == C / 'astra_engage_iii/participant_p3.py', 'participant_p3')
    need(Path(inspect.getfile(type(p.germ))).resolve() == C / 'astra_engage_iii/germ_p3.py' and type(p.germ) is GermP3, 'germ_p3')
    need(Path(inspect.getfile(type(p.ruh))).resolve() == C / 'astra_engage_iii/ruh_p3.py' and type(p.ruh) is RuhP3, 'ruh_p3')
    for mod, rel in [
        (nucleus, BASE + 'astra_reopen/nucleus.py'),
        (germ, BASE + 'astra_r102/germ.py'),
        (material, BASE + 'astra_reciprocal/material.py'),
        (neighbor_runtime, 'SEAM/NEIGHBORMULCH/neighbor_runtime.py'),
        (world, 'SEAM/ORACLE/UM_SOROK_ORGANISM_R3/um_sorok_organism/world.py'),
        (storage, 'SEAM/ORACLE/UM_SOROK_ORGANISM_R3/um_sorok_organism/storage.py'),
    ]:
        need(Path(mod.__file__).resolve() == ROOT / rel, rel)
    return type(p).__module__


def graduated_p3():
    bank = json.loads((C / 'astra_reopen/evidence.json').read_text())['result']
    flags = ['-B'] + (['-O'] if sys.flags.optimize else [])
    rows = {}
    for group in ('regression', 'priority', 'confront', 'inherit_all'):
        raw = subprocess.check_output(
            [sys.executable, *flags, str(HERE / 'substitution.py'), group],
            cwd=C / 'astra_reopen',
        )
        value = json.loads(raw)
        if group == 'inherit_all':
            need(value == bank[group], group)
            rows[group] = value
        else:
            need(value == bank['groups'][group], 'pass3 drift ' + group)
            rows[group] = {k: len(v) for k, v in value.items()}
    return rows


def pass3_files():
    return {
        str(f.relative_to(C)): hashlib.sha256(f.read_bytes()).hexdigest()
        for folder in (C / 'astra_engage_iii', HERE)
        for f in sorted(folder.glob('*.py'))
    }
