from dataclasses import replace
from fractions import Fraction as F
from json import dumps,loads
import subprocess,sys
import pytest
from B102_PROOF_WIRE import encode,decode,digest
from B101_QUANTITATIVE_PROOF_REPLAY import certify,verify,receipt,verify_receipt
from B100_QUANTITATIVE_INQUIRY import policy
from B98_QUANTITATIVE_RIVALS import Claim,Rival,classify
from test_B100_QUANTITATIVE_INQUIRY import fixture
from test_B92_FIXED_DENOMINATOR_FEASIBILITY import build
from test_B88_JOINT_CONTEXT_CONCLUSIONS import fixture as cells
from B96_FIXED_ASSESSMENT_RECEIPTS import extract,verify as verify_sign
from B92_FIXED_DENOMINATOR_FEASIBILITY import classify as sign_classify


def test_roundtrip_policy_cross_process():
    args,opts=fixture(); c=certify(policy(*args,**opts),*args,**opts)['certificate']; raw=encode(c)
    output=subprocess.check_output([sys.executable,'-c','import sys; from B102_PROOF_WIRE import encode,decode; sys.stdout.buffer.write(encode(decode(sys.stdin.buffer.read())))'],input=raw)
    assert output==raw and digest(output)==digest(raw) and verify(decode(output),*args,**opts)
    assert not verify(decode(encode(replace(c,worst_cost=F(999)))),*args,**opts)


def test_sign_and_quantitative_receipt_roundtrip():
    p,_=build(*cells()); a=extract(p,sign_classify(p)); assert verify_sign(p,decode(encode(a)))==verify_sign(p,a)
    rs=(Rival('positive',(Claim(((0,F(1)),),'GT'),)),); q=receipt(p,rs,classify(p,rs)); assert verify_receipt(p,rs,decode(encode(q)))==(('positive','CONTINGENT'),)


def test_wire_refuses_unknown_records_noncanonical_and_inexact():
    args,opts=fixture(); c=certify(policy(*args,**opts),*args,**opts)['certificate']; raw=encode(c); obj=loads(raw)
    for bad in (b' '+raw,raw+b'\n',b'["CEI-PROOF-1",["r","os.system"]]',b'["CEI-PROOF-1",NaN]',b'["CEI-PROOF-1",1.0]',b'["CEI-PROOF-1",true]',b'["CEI-PROOF-1",["q",2,2]]',b'["CEI-PROOF-1",{}]'):
        with pytest.raises(ValueError): decode(bad)
    obj[1][1]='unknown';
    with pytest.raises(ValueError): decode(dumps(obj,separators=(',',':')).encode())
    with pytest.raises(ValueError): encode(replace(c,nodes=True))


def test_wire_caps():
    args,opts=fixture(); c=certify(policy(*args,**opts),*args,**opts)['certificate']; raw=encode(c)
    for caps in ({'byte_cap':len(raw)-1},{'node_cap':1},{'depth_cap':1},{'int_bits':1}):
        with pytest.raises(ValueError): decode(raw,**caps)
        with pytest.raises(ValueError): encode(c,**caps)
    with pytest.raises(ValueError): decode(b'['*2000+b']'*2000)
