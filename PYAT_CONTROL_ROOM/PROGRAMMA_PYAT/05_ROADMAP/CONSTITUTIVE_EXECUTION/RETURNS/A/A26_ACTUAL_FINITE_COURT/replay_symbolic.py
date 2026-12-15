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
    original=read(MASTRA,"mastra/families.py","95b351e88815fedfa3ff86cdfe4591ed52927c32").decode()
    b=original.rindex("@dataclass",0,original.index("class Separation"))
    end=original.rindex("@dataclass",0,original.index("class Envelope"))
    f+="\n\n"+original[b:end].rstrip()+"\n"
    (p/"mastra/families.py").write_bytes(checked(f.encode(),"f71f02f3297dd9ce48527dfbaff31cb3145f487b"))
    r=read(MASTRA,"mastra/participation.py","4e5012bfebdec745de650ffc80022f3cdafb25a7").decode()
    r=r[:r.index("\n\ndef ",r.index("def reach")+5)].rstrip()+"\n"
    (p/"mastra/participation.py").write_bytes(checked(r.encode(),"c4555bcada2a5c8108b6c27f167f9a90ef82aa10"))
    (p/"exposure.py").write_bytes(read("73998fbd70d11f4354c13288148f3fc074348928",BASE+"RETURNS/A/A23_COMPOUND/exposure.py","6fc4f275eeca94f46c053c06f82d72778b27d87c"))
    (p/"historical_transfer.py").write_bytes(read("f70fe9521ddfd004e32c01356c3a20aeb9856cd3",BASE+"RETURNS/A/historical_transfer.py","d8e46fa0cfefe3f3f432b7a75f1af0ccc8ac1381"))
    (p/"C24_INCREMENTAL_HISTORICAL_QUOTIENT.py").write_bytes(read("1012ae1d0acec7d52be3b4dd69afc88e82a1a5c5",BASE+"RETURNS/C/C24_INCREMENTAL_HISTORICAL_QUOTIENT.py","887f804aac67ec71d0be27f0436e719b5f6bc457"))
    for file,expected in (("z3.py","d81314d73a9728804bc9584af0521f2ace1c56cb"),("test_actual_reach_finite.py","572502324f5db13f550067afa4bba6bde5253ab8")):
        (p/file).write_bytes(checked((HERE/file).read_bytes(),expected))
    with (p/"z3.py").open("ab") as handle:
        handle.write(b"def BoolVal(x): return to_expr(x)\n")
    checked((p/"z3.py").read_bytes(),"c8babc37b368345fd369a186dd700d02ece49e6f")
    c=read("9d138e5c16f6f49d031a631b8207771d400df941",BASE+"RETURNS/C/C25_CONTRAST_PROFILE.py","4e14e8de57e02cb83271e1f41e3f0c34ac83907d").decode()
    c=c[:c.index("def discriminate")]+c[c.index("def test_simpson_reversal"):]
    (p/"C25_CONTRAST_PROFILE.py").write_bytes(checked(c.encode(),"6e156b8716dde133df2428d4837282e7e6244e8d"))
    for file,expected in (("directional_material.py","1f1a9eb26892b569a76450a39508e7c729bc8682"),("test_directional_material.py","aea4a4ae708a1ddb7f71d17d0c8d1d66255f0b0b")):
        (p/file).write_bytes(checked((HERE/file).read_bytes(),expected))
    for file,expected in (("symbolic_directional_material.py","716b2eddfeb39524bff4c8384fa8170f5ca73cc7"),("test_symbolic_directional_material.py","9ae9272e7c6a1c70138889e9eee5959705d1271e")):
        (p/file).write_bytes(checked((HERE/file).read_bytes(),expected))
    subprocess.run([sys.executable,"-m","pytest","-q","-s","test_actual_reach_finite.py","C24_INCREMENTAL_HISTORICAL_QUOTIENT.py","C25_CONTRAST_PROFILE.py","test_directional_material.py","test_symbolic_directional_material.py"],cwd=p,check=True)
