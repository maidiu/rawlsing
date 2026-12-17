"""Replay bounded A26 court in an isolated temporary directory.
Requires local Git objects at exact pins, Python, pytest and native libz3.
No installation, retained-data acquisition or production invocation.
"""
import hashlib, pathlib, shutil, subprocess, sys, tempfile

HERE=pathlib.Path(__file__).resolve().parent
ROOT=subprocess.check_output(["git","rev-parse","--show-toplevel"],cwd=HERE,text=True).strip()
BASE="PYAT_CONTROL_ROOM/PROGRAMMA_PYAT/05_ROADMAP/CONSTITUTIVE_EXECUTION/"
MASTRA="6fa7bfa24012f7a991f3407c9104c99f61b32bdd"
def sha(data):
    return hashlib.sha1(b"blob "+str(len(data)).encode()+b"\0"+data).hexdigest()
def read(pin,path,expected):
    data=subprocess.check_output(["git","show",pin+":"+path],cwd=ROOT)
    assert sha(data)==expected,(path,sha(data),expected)
    return data
def checked(data,expected):
    assert sha(data)==expected,(sha(data),expected)
    return data
with tempfile.TemporaryDirectory(prefix="cei-a26-") as temp:
    p=pathlib.Path(temp)
    (p/"mastra").mkdir()
    (p/"mastra/__init__.py").touch()
    (p/"mastra/field.py").write_bytes(read(MASTRA,"mastra/field.py","1a213a8e7d26eb60669dfeab2e152aea051a1ac8"))
    f=read(MASTRA,"mastra/families.py","95b351e88815fedfa3ff86cdfe4591ed52927c32").decode()
    a=f.index("def separating_sets")
    f=f[:f.index("def identify")]+f[a:f.index("\n\n@dataclass",a)].rstrip()+"\n"
    (p/"mastra/families.py").write_bytes(checked(f.encode(),"6564ff8f6a6912bd768e9c0110028f24c7b1fb18"))
    r=read(MASTRA,"mastra/participation.py","4e5012bfebdec745de650ffc80022f3cdafb25a7").decode()
    r=r[:r.index("\n\ndef ",r.index("def reach")+5)].rstrip()+"\n"
    (p/"mastra/participation.py").write_bytes(checked(r.encode(),"c4555bcada2a5c8108b6c27f167f9a90ef82aa10"))
    (p/"exposure.py").write_bytes(read("73998fbd70d11f4354c13288148f3fc074348928",BASE+"RETURNS/A/A23_COMPOUND/exposure.py","6fc4f275eeca94f46c053c06f82d72778b27d87c"))
    (p/"historical_transfer.py").write_bytes(read("f70fe9521ddfd004e32c01356c3a20aeb9856cd3",BASE+"RETURNS/A/historical_transfer.py","d8e46fa0cfefe3f3f432b7a75f1af0ccc8ac1381"))
    (p/"C24_INCREMENTAL_HISTORICAL_QUOTIENT.py").write_bytes(read("1012ae1d0acec7d52be3b4dd69afc88e82a1a5c5",BASE+"RETURNS/C/C24_INCREMENTAL_HISTORICAL_QUOTIENT.py","887f804aac67ec71d0be27f0436e719b5f6bc457"))
    for file,expected in (("z3.py","d81314d73a9728804bc9584af0521f2ace1c56cb"),("test_actual_reach_finite.py","572502324f5db13f550067afa4bba6bde5253ab8")):
        (p/file).write_bytes(checked((HERE/file).read_bytes(),expected))
    subprocess.run([sys.executable,"-m","pytest","-q","-s","test_actual_reach_finite.py","C24_INCREMENTAL_HISTORICAL_QUOTIENT.py"],cwd=p,check=True)
