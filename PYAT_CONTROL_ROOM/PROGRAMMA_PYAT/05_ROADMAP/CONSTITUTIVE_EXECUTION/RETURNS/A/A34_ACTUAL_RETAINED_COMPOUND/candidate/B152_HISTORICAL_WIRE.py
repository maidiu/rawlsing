"""Cold scientific continuation without serializing or creating an evidence owner.

Only hypotheses, response receipts and exact owner/support pins travel. The
receiving caller must independently reconstruct the qualified C91/C92 objects.
Wire integrity is not provenance authentication or admission.
"""
from dataclasses import asdict
import json
from B149_HISTORICAL_SCIENCE import ScienceHold
from B151_HISTORICAL_CONTINUATION import (Config,_config,_limits,_read,_revised,
    _evaluate,_receipt,_record,_json,_hash,replay_chain)
from B150_HISTORICAL_MEANING import context

VERSION='CEI-HISTORICAL-SCIENCE-1'


def _digest(v):
    from B125_SEMANTIC_ORIGINATION import digest
    return digest(v)


def _cap(n):
    if type(n) is not int or not 1<=n<=16_000_000:raise ScienceHold('invalid historical wire cap')


def _pin(v):
    return type(v) is str and len(v)==64 and all(c in '0123456789abcdef' for c in v)


def _encode(v,cap):
    try:raw=_json(v).encode('utf-8')
    except (RecursionError,ValueError,UnicodeError,TypeError) as e:raise ScienceHold('invalid historical wire values') from e
    if len(raw)>cap:raise ScienceHold('historical wire byte cap')
    return raw


def export_chain(history,*,admitted,byte_cap=4_000_000):
    _cap(byte_cap);replay_chain(history,admitted=admitted)
    first=history[0];rows=[]
    for r in history:
        rows.append(dict(id=r.record_id,parent=r.parent,
            revision=None if r.revision is None else _digest(r.revision),
            support=_digest(r.support),assessment=_hash(r.assessment),
            meaning=_hash(r.meaning),prompt=r.prompt,answer=r.answer,receipt=r.receipt))
    body=dict(version=VERSION,qualified=_digest(first.qualified),plan=_digest(first.plan),
              config=asdict(first.config),limits=first.limits,records=rows)
    return _encode(body,byte_cap)


def _decode(raw,cap):
    if type(raw) is not bytes or not raw or len(raw)>cap:raise ScienceHold('invalid bounded wire bytes')
    def pairs(items):
        d=dict(items)
        if len(d)!=len(items):raise ScienceHold('duplicate historical wire key')
        return d
    def const(v):raise ScienceHold('nonfinite historical wire value')
    try:body=json.loads(raw.decode('utf-8'),object_pairs_hook=pairs,parse_constant=const)
    except (RecursionError,ValueError,UnicodeError) as e:raise ScienceHold('invalid historical wire JSON') from e
    if type(body) is not dict or set(body)!={'version','qualified','plan','config','limits','records'} or body['version']!=VERSION:
        raise ScienceHold('unknown or changed historical wire schema')
    if _encode(body,cap)!=raw:raise ScienceHold('noncanonical historical wire bytes')
    if not _pin(body['qualified']) or not _pin(body['plan']) or type(body['config']) is not dict or set(body['config'])!=set(asdict(Config())) or type(body['limits']) is not str:
        raise ScienceHold('invalid historical wire root')
    records=body['records']
    if type(records) is not list or not 1<=len(records)<=128:raise ScienceHold('bounded historical wire lineage required')
    prior=None;seen=set()
    for r in records:
        if (type(r) is not dict or set(r)!={'id','parent','revision','support','assessment','meaning','prompt','answer','receipt'}
                or any(not _pin(r[k]) for k in ('id','support','assessment','meaning'))
                or r['id'] in seen or r['parent']!=prior or (r['revision'] is not None and not _pin(r['revision']))
                or any(type(r[k]) is not str or len(r[k].encode('utf-8'))>limit for k,limit in (('prompt',2_000_000),('answer',65_536),('receipt',128_000)))):
            raise ScienceHold('invalid historical wire record')
        seen.add(r['id']);prior=r['id']
    return body


def restore(raw,q,revisions,*,admitted,byte_cap=4_000_000):
    """No provider calls and no evidence inferred from stored wire fields."""
    _cap(byte_cap);body=_decode(raw,byte_cap)
    if _digest(q)!=body['qualified']:raise ScienceHold('changed independently reopened qualification')
    config=Config(**body['config']);_config(config)
    limits=_limits(json.loads(body['limits']))
    if _json(limits)!=body['limits']:raise ScienceHold('changed owner replay limits')
    p,initial=_read(q,admitted,config,limits)
    if _digest(p)!=body['plan']:raise ScienceHold('changed independently reopened original plan')
    if type(revisions) is not tuple or len(revisions)>128:raise ScienceHold('bounded independently received revisions required')
    known={_digest(r):r for r in revisions}
    if len(known)!=len(revisions) or set(known)!={r['revision'] for r in body['records'] if r['revision'] is not None}:
        raise ScienceHold('missing, duplicate or unexpected independent revision')
    meaning=_json(context(q,admitted=admitted));records=[]
    for row in body['records']:
        revision=None if row['revision'] is None else known[row['revision']]
        support=initial if revision is None else _revised(q,p,revision,admitted,config,limits)
        if _digest(support)!=row['support'] or _hash(meaning)!=row['meaning']:
            raise ScienceHold('changed live support or meaning pin')
        _receipt(row['prompt'],row['answer'],row['receipt'])
        assessment=_evaluate(q,support,row['answer'],admitted,config)
        if _hash(assessment)!=row['assessment']:raise ScienceHold('changed live assessment pin')
        record=_record(q,p,revision,config,body['limits'],support,meaning,row['prompt'],row['answer'],
                       row['receipt'],assessment,row['parent'])
        if record.record_id!=row['id']:raise ScienceHold('changed scientific record pin')
        records.append(record)
    history=tuple(records);replay_chain(history,admitted=admitted)
    return history
