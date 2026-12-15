"""Reconstruct exact D11 alternate-backend court from locally available Git pins.
No installation, survey access, actor/world issuance or production invocation.
"""
import hashlib,pathlib,subprocess,sys,tempfile
HERE=pathlib.Path(__file__).resolve().parent
ROOT=subprocess.check_output(["git","rev-parse","--show-toplevel"],cwd=HERE,text=True).strip()
BASE="PYAT_CONTROL_ROOM/PROGRAMMA_PYAT/05_ROADMAP/CONSTITUTIVE_EXECUTION/"
MASTRA="6fa7bfa24012f7a991f3407c9104c99f61b32bdd"
A24="5a52e505b038c64c341a64fbbeea8819006f98d4"
D10="682be41e83806ff1f29805f410ac2e803ea18fa2"
def sha(data):return hashlib.sha1(b"blob "+str(len(data)).encode()+b"\0"+data).hexdigest()
def checked(data,expected):
    assert sha(data)==expected,(sha(data),expected)
    return data
def read(pin,path,expected):
    return checked(subprocess.check_output(["git","show",pin+":"+path],cwd=ROOT),expected)
with tempfile.TemporaryDirectory(prefix="cei-d11-") as temp:
    p=pathlib.Path(temp);(p/"mastra").mkdir();(p/"mastra/__init__.py").touch()
    (p/"mastra/field.py").write_bytes(read(MASTRA,"mastra/field.py","1a213a8e7d26eb60669dfeab2e152aea051a1ac8"))
    (p/"z3.py").write_bytes(read("1d96a5a699d689fd5fc1295c02b467ee0ec12f84",BASE+"RETURNS/A/A26_ACTUAL_FINITE_COURT/z3.py","d81314d73a9728804bc9584af0521f2ace1c56cb"))
    (p/"exposure.py").write_bytes(read("73998fbd70d11f4354c13288148f3fc074348928",BASE+"RETURNS/A/A23_COMPOUND/exposure.py","6fc4f275eeca94f46c053c06f82d72778b27d87c"))
    for name,blob in (("c6_provisions.py","4471e32141988f1febd04118fd30b2a645ce98e4"),("history_recipient.py","647e7521e44db8761eaaa0e003424fa8ca1043d3")):
        (p/name).write_bytes(read(D10,BASE+"RETURNS/D/D10_HISTORICAL_C6_PROVISION/"+name,blob))
    (p/"event_batch.py").write_bytes(read("afa92084e269631d135df92387b4f257833caa8f",BASE+"RETURNS/D/D08_SHARED_HISTORY_GUARD/event_batch.py","e6ecaf195405ee3154e0469af223880415987c21"))
    owner=read(MASTRA,"mastra/recipient.py","12c2750498640c2b5dada43977c4594f64d716b1").decode()
    add=read(A24,BASE+"RETURNS/A/A23_COMPOUND/refine_many.py","f49bd60b4b90b717ac41113f6de2219c72dff087").decode()
    header="""from dataclasses import dataclass
from fractions import Fraction as F
from mastra.families import Held
from json import dumps

# Generated fixture boundary; real source refs/JSON workspace not loaded.
def canonical_json(x): return dumps(x,sort_keys=True,separators=(',',':'))
def exact_ref(x): return x

"""
    excerpt=header+owner[owner.index("@dataclass(frozen=True)\nclass Situated:"):owner.index("def repertoire(")]+owner[owner.index("def refine("):owner.index("@dataclass(frozen=True)\nclass Calibration:")]+add
    (p/"mastra/recipient.py").write_bytes(checked(excerpt.encode(),"ec90575502e0de726847bb3c1c10ae872f26823b"))
    stub="""\"""Only generated fixture guard; event calculations are deliberately unavailable.\""" 
class Held(Exception): pass
class Inconsistent(Exception): pass
class Event: pass
class Range: pass
def match(): return None
def identify(*a,**kw): raise AssertionError('event solver outside this court')
"""
    stub=stub.replace('unavailable.""" \n','unavailable."""\n')
    (p/"mastra/families.py").write_bytes(checked(stub.encode(),"72386c8b28d2bbdb99aa0dc0da4158cf578a3ce7"))
    (p/"test_actual_material_join.py").write_bytes(checked((HERE/"test_actual_material_join.py").read_bytes(),"7845173a05d252db63eecea38a78ff1c7ace4b94"))
    subprocess.run([sys.executable,"-m","pytest","-q","-s","test_actual_material_join.py"],cwd=p,check=True)
