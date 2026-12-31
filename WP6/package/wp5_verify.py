"""Offline WP-5 gate. A failed check never writes a passing receipt."""
import argparse
import ast
from hashlib import sha256
import json
from pathlib import Path
import sys

from astra_wp4 import plain
import inherited
from proofs import audit,boundary,institutions,crossings,longitudinal,registers
from proofs.check import check,ROOT,hash_file,rejections
from proofs.boundary import AUTH


LOCK='b32a3dd53818ebc8b2ddd2b859d1853e2e8b664afba3d824c3b5c8b41ef0325b'
NEW={'C15','C16','C17','C18','C23','C24','C26','ADV-AGE12','ADV-GALILEE','ADV-FANON',
     'ADV-DEMARTINO','ADV-BELOUSSOV','ADV-NORM-COHORTS','ADV-GRAVITY-278K',
     'ADV-BM-YE','ADV-OICOTYPE'}


def pure(source):
    audit.purity(source,True)
    blocked={'u_emp','ruh_points','hegemony_score','mastra','c26_interpenetration','enum',
             'cohort','policy','diagnosis','stage_enum','response_enum'}
    for n in ast.walk(ast.parse(source)):
        for key in ('id','name','attr','module','arg','value'):
            name=getattr(n,key,None)
            if isinstance(name,str):
                check(not set(name.casefold().split('.'))&blocked,'world vocabulary')
        check(not isinstance(n,(ast.AsyncFunctionDef,ast.Global)), 'hidden writer')


def locks():
    check(hash_file(AUTH/'lock.json')==LOCK,'changed custody manifest')
    table=json.loads((AUTH/'lock.json').read_bytes())
    for name,h in table.items():
        check(hash_file(ROOT.parent/name)==h,name)
    for folder in ('astra_wp4','dunya_wp4','astra_wp3','base'):
        actual={'package/'+str(p.relative_to(ROOT)) for p in (ROOT/folder).rglob('*') if p.is_file()}
        check(actual=={p for p in table if p.startswith('package/'+folder+'/')},folder)
    check(len(list((ROOT/'astra_wp4').glob('*.py')))==9,'organ custody')
    reports={}
    for folder in ('dunya_wp5','cei_wp5'):
        for path in sorted((ROOT/folder).rglob('*.py')):
            pure(path.read_text())
            reports[str(path.relative_to(ROOT))]=hash_file(path)
    canaries=('from enum import Enum','import mastra','from C26_INTERPENETRATION import q',
              'U_emp=0','ruh_points=0','w.germ(a)','w._people','w._stream','w.centers',
              'w._rows','w.bounds','w.history','assert n','x=1/2','x=0.2','cohort=2','policy=1')
    for probe in canaries:
        try:
            pure(probe)
        except AssertionError:
            continue
        raise AssertionError(probe)
    return dict(locked=table,world=reports,rejected=len(canaries))


def dump(obj):
    return (json.dumps(plain(obj),ensure_ascii=False,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()


def evaluate(out):
    custody=locks()
    baseline=inherited.evaluate(out)
    sources=json.loads((AUTH/'inputs.json').read_bytes())
    before=sha256(dump(baseline)).hexdigest()
    check(before==sources['WP4_semantics'] and len(baseline['courts'])==35,'WP-4 drift')
    check(baseline['parity']['n']==5000 and not baseline['parity']['fallbacks']
          and baseline['audit']['canaries_rejected']==15,'legacy gate')
    baseline['rejections']=dict(rejections)
    rejections.clear()
    offers=boundary.run()
    courts,experiments,apparatus=institutions.run()
    courts.update(crossings.run())
    courts.update(longitudinal.run())
    courts['ADV-OICOTYPE']=registers.run()
    check(set(courts)==NEW and not set(courts)&set(baseline['courts']),'court registry')
    return dict(inputs=sources,locks=custody,wp4_sha256=before,
                inherited={k:v for k,v in baseline.items() if k!='courts'},
                courts=baseline['courts']|courts,assigned=sorted(NEW),
                structural=offers,experiments=experiments,apparatus=apparatus,
                refusals=dict(rejections))


def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--out',type=Path,required=True)
    ap.add_argument('--expect',type=Path)
    opts=ap.parse_args()
    opts.out.mkdir(parents=True,exist_ok=True)
    material=evaluate(opts.out)
    data=dump(material)
    if opts.expect:
        check(opts.expect.read_bytes()==data,'semantic drift')
    target=opts.out/'SEMANTICS.json'
    target.write_bytes(data)
    check(target.read_bytes()==data,'short write')
    print(json.dumps(dict(sha256=hash_file(target),bytes=len(data),courts=len(material['courts']),
        events=material['inherited']['parity']['n'],fallbacks=material['inherited']['parity']['fallbacks'],
        optimized=sys.flags.optimize,compared=bool(opts.expect)),sort_keys=True))


if __name__=='__main__':
    main()
