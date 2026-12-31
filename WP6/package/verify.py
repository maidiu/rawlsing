"""WP-6 gate. Remeasure live costs separately from the sealed, reproducible decision."""
import argparse
from collections import Counter
from hashlib import sha256
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
from time import perf_counter_ns
import wp5_verify
from astra_wp4 import digest
from proofs import scale_wp6 as suite
from proofs.check import ROOT,check,hash_file,refuse,rejections
from scale_wp6 import freeze,population
from scale_wp6.storage import ARMS,B,D,key

AUTH=ROOT.parent/'authority'
LOCK='2ba5b2a3076341fc79ccc17a0f8ea83b86d5f8b5dc7fe610aef2597e17dc00c2'
WP5='d7b89e292ff9f34f6cea15d34ca93ac71db515032ac218ad41e5db0149731629'
WP4='2b0137e62c99795b05c4be362058fc20576c67f73d6da976873188151893b5a9'
GIB=1<<30


def locked():
    f=AUTH/'WP5_LOCK.json'
    check(hash_file(f)==LOCK,'WP5 lock')
    lock=json.loads(f.read_bytes())
    for name,h in lock.items():
        check(hash_file(ROOT.parent/name)==h,name)
    for path in sorted((ROOT/'scale_wp6').rglob('*.py')):
        wp5_verify.pure(path.read_text())
    probes=('x.germ','x.bounds','a._people','x=1.2','x=a/b','assert x','import dunya_i',
            'import mastra','from enum import Enum','policy=1','cohort=1','a.history','x._rows',
            'import C26_INTERPENETRATION','U_emp=2','ruh_points=1','getattr(x,"centers")')
    for code in probes:
        try:
            wp5_verify.pure(code)
        except AssertionError:
            continue
        raise AssertionError(code)
    return dict(wp5_lock=LOCK,locked=len(lock),world_probes=len(probes),
                modules=freeze.modules(ROOT))


def collect(folder):
    suite.offsets(folder)
    statements=[]
    profiles=[]
    counters=Counter()
    for i in range(11):
        order=[B,D] if i%2==0 else [D,B]
        left,right=[suite.launch('window',folder,kind,i) for kind in order]
        check(left['semantic']==right['semantic'],('durable drift',i))
        statement=left['semantic']
        statements.append(statement)
        counters.update(statement['counters'])
        profiles.append(dict(order=order,**{f:r['benchmark'] for f,r in zip(order,(left,right))}))
        if i in (0,5,10):
            print('Paired windows completed',i+1,'of 11',flush=True)
    check(counters['preparations']==365000 and counters['promotions']==counters['demotions']==100
          and counters['commits']==365 and counters['discarded'] and counters['retries'],'work')
    stamps=[i for p in statements for d,i,h in p['transfers']]
    check(len(set(stamps))==100,'identity')
    check(statements[0]['flood']==statements[1]['flood'] and statements[0]['flood'],'cold flood')
    return dict(windows=statements,work=dict(counters),flood=statements[0]['flood'][0]),profiles


def gate_checks(pairs):
    from copy import deepcopy
    trial=deepcopy(pairs)
    for p in trial:
        p[D]=deepcopy(p[B])
        for arm in ARMS:
            p[D]['samples_ns'][arm]=[max(1,n//2) for n in p[B]['samples_ns'][arm]]
            p[D]['arms'][arm].update(suite.profile(p[D]['samples_ns'][arm]))
    cert=freeze.certificate(trial)
    check(cert['default']==D,'positive cost control')
    arm=next(a for a in ARMS if a!=cert['bottleneck'])
    for p in trial:
        p[D]['arms'][arm]['peak_rss_bytes']*=2
    check(freeze.certificate(trial)['default']==B,'tail control')
    refuse(lambda:freeze.certificate(pairs[:10]))


def evaluate(folder,out):
    audit=locked()
    # Independent inherited regression and macro preparation share no inputs or state.
    flags=['-B']+(['-O'] if sys.flags.optimize else [])
    start=perf_counter_ns()
    proc=subprocess.Popen([sys.executable,*flags,'-m','proofs.scale_wp6','prep',str(folder)],
                          cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
    try:
        prior=wp5_verify.evaluate(out)
        check(sha256(wp5_verify.dump(prior)).hexdigest()==WP5 and prior['wp4_sha256']==WP4,'baseline')
        check(len(prior['courts'])==51,'inherited courts')
        print('Reproduced WP-4.1 and WP-5',flush=True)
        rejections.clear()
        archived,replay_cost=suite.replay5000(out/'EVENTS_5000.jsonl.gz')
        worker=suite.recover_workers(folder)
        suite.parity_failure(folder)
        seam=suite.witness_clock()
        refuse(lambda:population.membership([20,50,90]))
        data,err=proc.communicate()
        if proc.returncode:
            raise RuntimeError(err.decode()[-1500:])
    finally:
        if proc.poll() is None:
            proc.terminate()
            proc.wait()
    prepared=json.loads(data)
    s=prepared['semantic']
    stats=prepared['benchmark']
    check(s['preparations']==s['receipts']==365000 and s['days']==365 and s['actors']==1000,
          'population size')
    check(s['max_jobs']-s['min_jobs']<=1 and s['allocations']==328500 and len(s['fields'])==13,'availability')
    check(hash_file(folder/'offers')==s['tape'],'tape integrity')
    print('Prepared',s['preparations'],'actor-days',flush=True)
    store,windows=collect(folder)
    run_time=perf_counter_ns()-start
    check(store['windows'][-1]['state']['receipts']==s['preparations'],'lost receipts')
    gate_checks(windows)
    measured=freeze.certificate(windows)
    costs=[p[k] for p in windows for k in (B,D)]+[stats]
    peak=max([suite.rss()]+[p['peak_rss_bytes'] for p in costs])
    disk=min(p['free_disk_bytes'] for p in costs)
    check(peak<=6*GIB and disk>=8*GIB,'resource envelope')
    check(stats['total_ns']<=300*10**9,'preparation envelope')
    summary={}
    for mode in (B,D):
        vals=[p[mode] for p in windows]
        summary[mode]=dict(arms={a:suite.profile([n for p in vals for n in p['samples_ns'][a]])
                           for a in ARMS},peak_rss_bytes=max(p['peak_rss_bytes'] for p in vals),
                           durable_bytes=vals[-1]['durable_bytes'],
                           peak_footprint_bytes=max(p['peak_footprint_bytes'] for p in vals))
    bench=dict(population=stats,peak_rss_bytes=peak,free_disk_bytes=disk,
        trace5000=replay_cost,live_gate=measured,pairs=windows,storage=summary,
        full_gate_ns=run_time,largest_conserved=dict(actors=s['actors'],days=s['days'],preps=s['preparations']))
    c=dict(population=s,storage=store,trace5000=archived,workers=worker,clock=seam,
           refusals=dict(rejections))
    return prior['courts']|{'C-W6':c},audit,bench


def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--out',required=True,type=Path)
    ap.add_argument('--expect',type=Path)
    args=ap.parse_args()
    out=args.out.resolve()
    out.mkdir(exist_ok=True,parents=True)
    seal_path=AUTH/'MODEL_FREEZE.json'
    official=ROOT.parent/'trials/F5/BENCHMARK.json'
    sealed=seal_path.exists()
    if sealed:
        seal=json.loads(seal_path.read_bytes())
        check(seal['modules']==freeze.modules(ROOT),'module drift')
        baseline=json.loads(official.read_bytes())
        pairs=baseline.get('selection_pairs',baseline['pairs'])
    else:
        check(out==official.parent and not args.expect and not official.exists()
              and os.environ.get('PYTHONHASHSEED')=='5' and not sys.flags.optimize,'initial freeze only')
    with TemporaryDirectory(prefix='wp6_',dir='/tmp') as folder:
        courts,audit,bench=evaluate(Path(folder),out)
    if not sealed:
        pairs=bench['pairs']
        seal=freeze.manifest(ROOT,courts,pairs)
    elif out==official.parent:
        bench['selection_pairs']=pairs
    seal_hash=freeze.verify(ROOT,seal,courts,pairs)
    refuse(lambda:freeze.verify(ROOT,dict(seal,RETUNING_PERMITTED_IN_WP7=True),courts,pairs))
    result=dict(courts=courts,WP4=WP4,WP5=WP5,freeze=seal_hash,audit=audit,
                certificate=seal['gate'],held=seal['held'])
    data=wp5_verify.dump(result)
    for field in (b'p50_ns',b'p95_ns',b'p99_ns',b'total_ns',b'peak_rss_bytes',b'free_disk_bytes',
                  b'durable_bytes',b'perf_counter_ns',b'ru_maxrss'):
        check(field not in data,'timing leak')
    if args.expect:
        check(data==args.expect.read_bytes(),'semantic drift')
    (out/'BENCHMARK.json').write_bytes(wp5_verify.dump(bench))
    if not sealed:
        seal_path.write_bytes(wp5_verify.dump(seal))
    check(freeze.verify(ROOT,json.loads(seal_path.read_bytes()),courts,pairs)==seal_hash,'seal')
    (out/'SEMANTICS.json').write_bytes(data)
    print(json.dumps(dict(sha256=hash_file(out/'SEMANTICS.json'),courts=len(courts),
        freeze=hash_file(seal_path),selected=seal['default'],compared=bool(args.expect),
        optimized=sys.flags.optimize,live=bench['live_gate']['default'])),flush=True)


if __name__=='__main__':
    main()
