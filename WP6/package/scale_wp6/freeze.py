"""Exact order-statistic test and the immutable, pre-unsealing selection."""
from fractions import Fraction
from hashlib import sha256
from math import comb
from pathlib import Path
import json
from astra_wp4 import digest
from dunya_wp4.ledger import require
from .storage import B,D,ARMS,wire

SIZES={'base':7,'astra_wp3':3,'astra_wp4':9,'dunya_wp4':6,'cei_wp5':5,'dunya_wp5':4}
HELD=['AC-%02d'%i for i in range(1,16)]+['H-CE%d'%i for i in range(1,6)]


def fraction(q):
    return [q.numerator,q.denominator]


def rank(n):
    # Exact sign test, one-sided. P(X < k) <= .05 at the population median.
    numerator=0
    for i in range(n):
        if (numerator+comb(n,i))*20>2**n:
            return i,Fraction(numerator,2**n)
        numerator+=comb(n,i)
    raise ValueError('rank')


def certificate(pairs):
    n=len(pairs)
    require(n>=11,'insufficient pairs')
    for i,pair in enumerate(pairs):
        require(pair['order']==([B,D] if i%2==0 else [D,B]),'alternation')
        for family in (B,D):
            for arm in ARMS:
                rec=pair[family]['arms'][arm]
                samples=sorted(pair[family]['samples_ns'][arm])
                require(all(type(x) is int and x>0 for x in samples),'timing')
                for pc in (50,95,99):
                    require(rec['p%d_ns'%pc]==samples[(pc*len(samples)+99)//100-1],'order statistic')
                require(all(type(rec[k]) is int and rec[k]>0 for k in
                            ('peak_rss_bytes','durable_bytes')),'footprint')
    # Bottleneck declared by B's median window p95, before looking at D's improvement.
    def median95(arm):
        return sorted(p[B]['arms'][arm]['p95_ns'] for p in pairs)[(n-1)//2]
    slow=max(ARMS,key=median95)
    k,tail=rank(n)
    differences={}
    for a in ARMS:
        series=[]
        for p in pairs:
            base=p[B]['arms'][a]['p95_ns']
            series.append(Fraction(base-p[D]['arms'][a]['p95_ns'],base))
        differences[a]=dict(paired=[fraction(x) for x in series],lower=fraction(sorted(series)[k-1]))
    lower=Fraction(*differences[slow]['lower'])
    def metric(family,arm,m):
        if m=='p99':
            vals=sorted(v for p in pairs for v in p[family]['samples_ns'][arm])
            return vals[(len(vals)*99+99)//100-1]
        return max(p[family]['arms'][arm][m] for p in pairs)
    caps={}
    for a in ARMS:
        if a==slow:
            continue
        row={}
        for m in ('p99','peak_rss_bytes','durable_bytes'):
            x,y=[metric(f,a,m) for f in (B,D)]
            row[{'p99':'p99','peak_rss_bytes':'rss','durable_bytes':'durable'}[m]]=fraction(Fraction(y-x,x))
        caps[a]=row
    fits=all(Fraction(*v)<=Fraction(1,10) for r in caps.values() for v in r.values())
    chosen=D if lower>=Fraction(1,5) and fits else B
    return dict(pairs=n,rank=k,tail=fraction(tail),confidence=fraction(1-tail),bottleneck=slow,
                lower95=fraction(lower),p95_reductions=differences,other_changes=caps,
                min_reduction=[1,5],max_cost=[1,10],cost_ok=fits,default=chosen)


def modules(root):
    files={}
    for folder in (*SIZES,'scale_wp6'):
        paths=sorted(root.joinpath(folder).rglob('*.py'))
        if folder in SIZES:
            require(len(paths)==SIZES[folder],'module count '+folder)
        for f in paths:
            files[f.relative_to(root).as_posix()]=sha256(f.read_bytes()).hexdigest()
    files['reader.py']=sha256(root.joinpath('reader.py').read_bytes()).hexdigest()
    return files


def manifest(root,courts,pairs):
    require(len(courts)==52 and 'C-W6' in courts and not set(courts).intersection(HELD),
            'registry')
    cert=certificate(pairs)
    return dict(modules=modules(root),gate=cert,default=cert['default'],
                paired_input_sha256=sha256(wire(pairs).encode()).hexdigest(),
                passed={k:digest(v) for k,v in sorted(courts.items())},held=HELD,
                survey_respondent_rows_read=0,WP3B_D8_D9_UNSEALED=False,RETUNING_PERMITTED_IN_WP7=False,
                ARCHITECTURE_ADMISSION='CLOSED',A124_UPSTREAM_ADMISSION='NONE_PROVEN',
                THREE_RESPONDENTS='OBSERVED_RAW_SAMPLE_MODALITY__NOT_PERSONAL_TRAIT')


def verify(root,seal,courts,pairs):
    require(manifest(root,courts,pairs)==seal,'model freeze mismatch')
    return digest(seal)
