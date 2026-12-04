"""Adverse approval checks only: never produces an operative owner decision."""
import json, tempfile, os, sys
from pathlib import Path
import family_repair as r
req=r.load(Path(__file__).with_name('OWNER_FAMILY_REQUEST.json'))
with tempfile.TemporaryDirectory() as temp:
    p=Path(temp)/'test.json';os.umask(0o077)
    template={'status':'COMPETENT_OWNER_APPROVED_EXACT_REQUEST','request_sha256':r.sha(r.jb(req)),'currentness':'CURRENT_GRANTED','revoked':False,'user_decision_ref':'TEST_ONLY','issued_at':'TEST_ONLY','candidate_refs':[c['record_ref']['content_hash'] for c in req['candidates']]}
    for n in ('adjudicator_ref','adjudication_authority_ref','seal_attestation_ref'):template[n]={'kind':'TEST_ONLY','object_id':'urn:test:'+n,'content_hash':r.sha(n.encode())}
    controls=[('wrong pin',template,'INDEPENDENT_OWNER_APPROVAL_PIN_REQUIRED'),('partial',template|{'candidate_refs':template['candidate_refs'][:1]},'BOTH_EXACT_CANDIDATES_MUST_BE_APPROVED'),('wrong request',template|{'request_sha256':'0'*64},'EXACT_CURRENT_OWNER_APPROVAL_REQUIRED'),('revoked',template|{'revoked':True},'EXACT_CURRENT_OWNER_APPROVAL_REQUIRED'),('test only',template,'TEST_ONLY_AUTHORITY_NOT_ADMISSIBLE')]
    for n,d,expected in controls:
        p.write_bytes(r.jb(d));pin='0'*64 if n=='wrong pin' else r.digest(p)
        try:r.actual_approval(p,pin,req)
        except RuntimeError as e:r.need(str(e)==expected,(n,str(e)));print(n,'REFUSED',str(e))
        else:raise RuntimeError('Unexpected pass: '+n)
