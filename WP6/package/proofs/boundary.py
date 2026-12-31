"""The only WP-3 adapter. Closed data go in by value. No executable import from the world."""
import gzip
import json
import subprocess
import sys
from hashlib import sha256
from tempfile import TemporaryDirectory
from pathlib import Path

from astra_wp3 import contracts, compiler
from .check import ROOT, check, hash_file, refuse
from cei_wp5 import offers
from .fixtures import Room, route, scene, train, attest, digest
from astra_wp4 import encode

AUTH = ROOT.parent/'authority'


def blind():
    raw = gzip.decompress((AUTH/'APPROVED_INPUT.json.gz').read_bytes())
    controls = json.loads((AUTH/'holds.json').read_bytes())
    tables = contracts.open_edition(raw)
    catalog = json.loads((AUTH/'CONTRACT_0.json').read_bytes())
    envelope = json.loads(gzip.decompress((AUTH/'CONTRACT_1.json.gz').read_bytes()))
    check(catalog['sources'] == [s for s,_ in tables], 'source mismatch')
    check(envelope['open_conditions'] == compiler.RESIDUALS, 'lost residual')
    swapped = []
    with TemporaryDirectory() as chamber:
        for x in (b'{"responses":[1,2],"weights":[9,7]}', b'{"responses":[0],"tuning":-8}'):
            (Path(chamber)/'swapped_target').write_bytes(x)
            out = subprocess.run([sys.executable,'-B','-E','-s',str(ROOT/'reader.py')],
                                 cwd=chamber,input=raw,capture_output=True,check=True).stdout
            check(contracts.digest(out)==controls['combined'], 'blind swap')
            swapped.append(dict(dummy=contracts.digest(x),combined=contracts.digest(out)))
    check(json.loads(out)==dict(contract0=catalog,contract1=envelope,proof=controls['proof']),
          'compiled boundary drift')
    refuse(lambda:contracts.open_edition(raw+b' '))
    return catalog,envelope,controls,swapped


def head(w,a):
    g=w.book.germ(a)
    return [digest([e for e in w.book.stream if e.receipt.view.who==a]),
            digest((g.state(),g.bounds))]


def seam(env):
    def arm(role,i,side=0,deliver=False,allow=True):
        room=Room()
        for who in ('a','b'):
            train(room,who,'work',side if who=='a' else 0,items=2,outward=False)
        c=offers.Channel(env,role,i)
        before=c.state()
        private=[head(room,a) for a in ('a','b')]
        v=scene('work',('take','give'))
        if deliver:
            post=c.publish(room,'carrier')
            check(private==[head(room,a) for a in ('a','b')],'off channel')
            v=room.see(v,(post.at,))
        s=room.act('a',v,allowed=allow)
        c.settle(s)
        check(head(room,'b')==private[1],'bystander changed')
        return dict(before=before,initial=private,after=c.state(),actor=head(room,'a'),
                    activity=c.posts,seal=attest(room))
    results={}
    for role in sorted(env.facts):
        if role=='D8':
            continue
        x,y=[arm(role,i,deliver=True) for i in (0,1)]
        check(x['before']!=y['before'] and x['initial']==y['initial'] and x['actor']!=y['actor'],
              'offer intervention')
        results[role]=[x,y]
    x,y=[arm('D2',0,i) for i in range(2)]
    denied=[arm('D2',0,i,allow=False) for i in range(2)]
    check(x['initial'][0]!=y['initial'][0] and x['before']==y['before'] and
          x['activity']!=y['activity'] and x['after']!=y['after'] and
          all(z['after']==x['before'] for z in denied),'private intervention')
    return dict(delivery=results,private=[x,y],denied=denied)


def run():
    cat,data,holds,swaps=blind()
    env=offers.Envelope(cat,data,holds)
    r=env.report
    check((r['rows'],r['windows'],r['roles'],r['world'])==
          (46378,2086,holds['proof']['role_counts'],holds['proof']['world']),'edition counts')
    check((r['income_held'],r['missing_held'],r['left_censored_source'],r['left_censored_projected'],
           r['details_only'],r['amount_withheld'])==(1786,6145,202,23,1072,1024),'boundary holds')
    check(len(env.holds)==7 and len(r['iso3'])==7,'holds')
    for k in env.holds:
        refuse(lambda:env.request(k,0))
    for x in contracts.DOMAINS:
        for y in contracts.DOMAINS:
            if x!=y:
                refuse(lambda:offers.shared(x,y))
    for panel,col,new,attr in ((36,2,'',{}),(32,10,'MISSING',{}),(32,9,[1,1],{}),
                               (33,7,[0,1],dict(amount=[0,1])),(24,6,'CASE',dict(additive=True))):
        n,row,note=next((n,r,t) for v in env.facts.values() for n,r,t in v
                         if n==panel and (n!=32 or r[10]=='UPPER_OPEN'))
        row=row.copy()
        row[col]=new
        refuse(lambda:offers.inspect_fact(n,row,note|attr))
    refuse(lambda:offers.value([2,4]))
    share=offers.rosters('q',[60,1],[90,1],[('a',[90,1]),('b',[90,1])])
    check(len(share['branches'])==3 and max(t['required'] for t in share['branches'])==90,'double spend')
    partial=offers.intersection([7,10],[3,5],'U-M','U-M')
    check(partial==((offers.Fraction(3,10),offers.Fraction(3,5)),
                    (offers.Fraction(3,7),offers.Fraction(6,7))),'partial identification')
    return dict(edition=r,blocked=env.holds,blind=swaps,proof=holds['proof'],seam=seam(env),
                shared=share,partial=partial)
