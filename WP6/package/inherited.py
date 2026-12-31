"""Run WP-4's bounded synthetic checks from the extracted package."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import sys
from astra_wp4 import plain
from proofs import (audit,ledger_wp4,contingency_wp4,development,histories,
                    adversaries,frozen,seams,readings,social,policies,continuities,rooms,grounding)
from proofs.check import ROOT,check,hash_file,rejections


def evaluate(out=None):
    rejections.clear()
    safety=audit.run()
    controls=seams.run()
    ledger=ledger_wp4.conservation()
    courts=ledger_wp4.coupled()
    arms,courts['C-W2']=contingency_wp4.run()
    courts.update(development.run())
    courts.update(histories.run())
    for key,value in continuities.cases().items():
        courts[key]=dict(primary=courts[key],extension=value)
    courts['C25']['panel']=social.trajectories()
    courts.update(adversaries.run())
    legacy=courts['C-D1-13']=frozen.run()
    legacy['3']['exercise_removal']=grounding.surgery()
    legacy['6']=dict(custody=legacy['6'],absence=grounding.continuity())
    legacy['11']=dict(contrasts=legacy['11'],reopened=grounding.abduction())
    expected=({f'C-W{n}' for n in range(1,6)}|{f'C{n:02}' for n in (*range(1,15),19,20,21,22,25)}
        |{'AC-'+s for s in 'ABCDEF'}|{'ADV-LORDE','ADV-CHAPMAN','ADV-TIP-BLACKOUT',
                                     'ADV-WOOD-THEFT','C-D1-13'})
    check(set(courts)==expected and len(courts)==35,'court coverage')
    readings_data=readings.run()
    check(len(readings_data)==10,'readings')
    return dict(morphology=rooms.run(),rejections=rejections,policies=policies.check_law(),audit=safety,seams=controls,conservation=ledger,contingency=arms,
            readings=readings_data,plane4=histories.plane4(),vectors=adversaries.vectors(),
            courts=courts,parity=ledger_wp4.parity(out))


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--out',type=Path,required=True)
    parser.add_argument('--expect',type=Path)
    opts=parser.parse_args()
    opts.out.mkdir(parents=True,exist_ok=True)
    material=evaluate(opts.out)
    b=(json.dumps(plain(material),ensure_ascii=False,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
    if opts.expect:
        check(b==opts.expect.read_bytes(),'semantic drift')
    out=opts.out/'SEMANTICS.json'
    out.write_bytes(b)
    check(out.read_bytes()==b,'short write')
    print(json.dumps(dict(sha256=hash_file(out),bytes=len(b),courts=len(material['courts']),
          events=material['parity']['n'],fallbacks=material['parity']['fallbacks'],
          optimized=sys.flags.optimize,compared=bool(opts.expect)),sort_keys=True))


if __name__=='__main__':
    main()
