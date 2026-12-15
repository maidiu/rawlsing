"""Replay C30 with actual finite owner excerpts and A26's test-only bridge.
Requires exact Git objects, Python, pytest, system libz3. No production run.
"""
from pathlib import Path
from tempfile import TemporaryDirectory
from hashlib import sha1
import subprocess,sys

HERE=Path(__file__).resolve().parent
ROOT=subprocess.check_output(["git","rev-parse","--show-toplevel"],cwd=HERE,text=True).strip()
BASE="PYAT_CONTROL_ROOM/PROGRAMMA_PYAT/05_ROADMAP/CONSTITUTIVE_EXECUTION/"
M="6fa7bfa24012f7a991f3407c9104c99f61b32bdd"
C="729e5371ac80ebcbf4a99a058d9b2e918290d4d4"
A="1d96a5a699d689fd5fc1295c02b467ee0ec12f84"
def checked(data,expected):
    if isinstance(data,str): data=data.encode()
    actual=sha1(b"blob "+str(len(data)).encode()+b"\0"+data).hexdigest()
    if actual!=expected: raise ValueError((actual,expected))
    return data
def read(pin,path,expected):
    return checked(subprocess.check_output(["git","show",pin+":"+path],cwd=ROOT),expected)
with TemporaryDirectory(prefix="cei-c30-") as temp:
    p=Path(temp)
    (p/"mastra").mkdir()
    (p/"mastra/__init__.py").touch()
    (p/"mastra/field.py").write_bytes(read(M,"mastra/field.py","1a213a8e7d26eb60669dfeab2e152aea051a1ac8"))
    f=read(M,"mastra/families.py","95b351e88815fedfa3ff86cdfe4591ed52927c32").decode()
    a=f.index("def separating_sets")
    f=f[:f.index("def identify")]+f[a:f.index("\n\n@dataclass",a)].rstrip()+"\n"
    (p/"mastra/families.py").write_bytes(checked(f,"6564ff8f6a6912bd768e9c0110028f24c7b1fb18"))
    s=read(M,"mastra/participation.py","4e5012bfebdec745de650ffc80022f3cdafb25a7").decode()
    head=s[:s.index("\n\ndef ",s.index("def reach")+5)].rstrip()+"\n"
    a=s.index("@dataclass(frozen=True)\nclass LinkChallenge:")
    b=s.index("@dataclass(frozen=True)\nclass Obstruction:")
    (p/"mastra/participation.py").write_bytes(checked(head+"\n\n"+s[a:b].rstrip()+"\n","92dbefea512db8a86b5891029e76eba23ec728bf"))
    s=read(M,"mastra/predict.py","f7489407f9b752f86db6671df0eec46d91e221bc").decode()
    a=s.index("def monotone_boundary("); b=s.index("\n\n@dataclass",a)
    (p/"mastra/predict.py").write_bytes(checked("from mastra.families import Held\n\n"+s[a:b].rstrip()+"\n","785fe7dfc132013c76f096bc4d4845a75e82885f"))
    (p/"z3.py").write_bytes(read(A,BASE+"RETURNS/A/A26_ACTUAL_FINITE_COURT/z3.py","d81314d73a9728804bc9584af0521f2ace1c56cb"))
    (p/"exposure.py").write_bytes(read("73998fbd70d11f4354c13288148f3fc074348928",BASE+"RETURNS/A/A23_COMPOUND/exposure.py","6fc4f275eeca94f46c053c06f82d72778b27d87c"))
    for n,h in (
        ("C26_INTERPENETRATION.py","e43cec82fc9bb589537dbaad40e1a685ca823875"),
        ("C27_JOINED_HISTORY.py","0caeb318bc73dd00d8f796b6f5cc993204068e68"),
        ("C28_JOINED_PARTICIPATION.py","b5fb44a842937b19629a5421da3249e2b4192b21"),
        ("C29_HYPOTHESIS_IDENTITY.py","85cf30d2b2fc87644516d19f36b806f44f289d98"),
        ("C30_JOINED_READER.py","5d619cb49fe59eb2b9b70b4b7b4924a7bf9ef31f"),
        ("test_C30_JOINED_READER.py","3c475e4f35f9030269ffb681f4e51d32ce257b3c")):
        (p/n).write_bytes(read(C,BASE+"RETURNS/C/"+n,h))
    tests=["-q","C26_INTERPENETRATION.py","C27_JOINED_HISTORY.py",
           "C29_HYPOTHESIS_IDENTITY.py","test_C30_JOINED_READER.py"]
    if "--horizon" in sys.argv:
        s=read(M,"mastra/horizon.py","869ff9296d22eda2d5fa939532cf6562ba6b5d8d").decode()
        a=s.index("def _certify("); b=s.index("@dataclass(frozen=True)\nclass Prospects:")
        e=s.index("@dataclass(frozen=True)\nclass DatedInquiry:")
        (p/"mastra/horizon.py").write_bytes(checked(s[:a]+s[b:e].rstrip()+"\n","7c9ababc4bbf6cf61030261c089ba6e76cb6f13f"))
        pin="2f42f2c7ff50e011b6737baa4d422c547b61c10d"
        for n,h in (
            ("C31_HORIZON_PARTICIPATION.py","3c0e2866b365188645a941599194db99d52fae06"),
            ("test_C31_HORIZON_PARTICIPATION.py","ea5921736c68a1790fe3e7d26a70d7462da40a2d"),
            ("C31_HORIZON_TEST_BRIDGE.py","96cea4594929814e56bf4d2a1e7dc72f1aef4538")):
            (p/n).write_bytes(read(pin,BASE+"RETURNS/C/"+n,h))
        tests.append("test_C31_HORIZON_PARTICIPATION.py")
        subprocess.run([sys.executable,"-c","import C31_HORIZON_TEST_BRIDGE as h; h.install(); import pytest,sys; raise SystemExit(pytest.main(sys.argv[1:]))",*tests],cwd=p,check=True)
    else:
        subprocess.run([sys.executable,"-m","pytest",*tests],cwd=p,check=True)
