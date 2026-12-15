"""Exact D12 finite alternate-backend court; requires local Git object store.
No source acquisition or production execution. Uses existing C30/A26 court.
"""
from pathlib import Path
from tempfile import TemporaryDirectory
from hashlib import sha1
import subprocess,sys
HERE=Path(__file__).resolve().parent
ROOT=subprocess.check_output(['git','rev-parse','--show-toplevel'],cwd=HERE,text=True).strip()
BASE='PYAT_CONTROL_ROOM/PROGRAMMA_PYAT/05_ROADMAP/CONSTITUTIVE_EXECUTION/'
M='6fa7bfa24012f7a991f3407c9104c99f61b32bdd';C='729e5371ac80ebcbf4a99a058d9b2e918290d4d4';A='1d96a5a699d689fd5fc1295c02b467ee0ec12f84'
def checked(data,expected):
    if isinstance(data,str):data=data.encode()
    actual=sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()
    assert actual==expected,(actual,expected)
    return data
def read(pin,path,expected):return checked(subprocess.check_output(['git','show',pin+':'+path],cwd=ROOT),expected)
with TemporaryDirectory(prefix='cei-d12-') as temp:
    p=Path(temp);(p/'mastra').mkdir();(p/'mastra/__init__.py').touch()
    (p/'mastra/field.py').write_bytes(read(M,'mastra/field.py','1a213a8e7d26eb60669dfeab2e152aea051a1ac8'))
    f=read(M,'mastra/families.py','95b351e88815fedfa3ff86cdfe4591ed52927c32').decode();a=f.index('def separating_sets');f=f[:f.index('def identify')]+f[a:f.index('\n\n@dataclass',a)].rstrip()+'\n';(p/'mastra/families.py').write_bytes(checked(f,'6564ff8f6a6912bd768e9c0110028f24c7b1fb18'))
    f=read(M,'mastra/participation.py','4e5012bfebdec745de650ffc80022f3cdafb25a7').decode();head=f[:f.index('\n\ndef ',f.index('def reach')+5)].rstrip()+'\n';a=f.index('@dataclass(frozen=True)\nclass LinkChallenge:');b=f.index('@dataclass(frozen=True)\nclass Obstruction:');(p/'mastra/participation.py').write_bytes(checked(head+'\n\n'+f[a:b].rstrip()+'\n','92dbefea512db8a86b5891029e76eba23ec728bf'))
    f=read(M,'mastra/predict.py','f7489407f9b752f86db6671df0eec46d91e221bc').decode();a=f.index('def monotone_boundary(');b=f.index('\n\n@dataclass',a);(p/'mastra/predict.py').write_bytes(checked('from mastra.families import Held\n\n'+f[a:b].rstrip()+'\n','785fe7dfc132013c76f096bc4d4845a75e82885f'))
    (p/'z3.py').write_bytes(read(A,BASE+'RETURNS/A/A26_ACTUAL_FINITE_COURT/z3.py','d81314d73a9728804bc9584af0521f2ace1c56cb'))
    (p/'exposure.py').write_bytes(read('73998fbd70d11f4354c13288148f3fc074348928',BASE+'RETURNS/A/A23_COMPOUND/exposure.py','6fc4f275eeca94f46c053c06f82d72778b27d87c'))
    for n,h in (('C26_INTERPENETRATION.py','e43cec82fc9bb589537dbaad40e1a685ca823875'),('C27_JOINED_HISTORY.py','0caeb318bc73dd00d8f796b6f5cc993204068e68'),('C28_JOINED_PARTICIPATION.py','b5fb44a842937b19629a5421da3249e2b4192b21'),('C29_HYPOTHESIS_IDENTITY.py','85cf30d2b2fc87644516d19f36b806f44f289d98'),('test_C30_JOINED_READER.py','3c475e4f35f9030269ffb681f4e51d32ce257b3c')):
        (p/n).write_bytes(read(C,BASE+'RETURNS/C/'+n,h))
    for n,h in (('C30_JOINED_READER.py','2f9c8229db912b2569138488ec90242aa43d42c0'),('compound_profile_recipient.py','1ec7fc3d46990aa138ca33cbec1e443494c8c06d'),('test_compound_profile_recipient.py','7f678a297266ea420f95cad91c151edfc5a5a90e')):
        (p/n).write_bytes(checked((HERE/n).read_bytes(),h))
    (p/'c6_provisions.py').write_bytes(read('682be41e83806ff1f29805f410ac2e803ea18fa2',BASE+'RETURNS/D/D10_HISTORICAL_C6_PROVISION/c6_provisions.py','4471e32141988f1febd04118fd30b2a645ce98e4'))
    owner=read(M,'mastra/recipient.py','12c2750498640c2b5dada43977c4594f64d716b1').decode();add=read('5a52e505b038c64c341a64fbbeea8819006f98d4',BASE+'RETURNS/A/A23_COMPOUND/refine_many.py','f49bd60b4b90b717ac41113f6de2219c72dff087').decode()
    header="""from dataclasses import dataclass
from fractions import Fraction as F
from mastra.families import Held
from json import dumps

# Generated fixture boundary; real source refs/JSON workspace not loaded.
def canonical_json(x): return dumps(x,sort_keys=True,separators=(',',':'))
def exact_ref(x): return x

"""
    excerpt=header+owner[owner.index('@dataclass(frozen=True)\nclass Situated:'):owner.index('def repertoire(')]+owner[owner.index('def refine('):owner.index('@dataclass(frozen=True)\nclass Calibration:')]+add
    (p/'mastra/recipient.py').write_bytes(checked(excerpt,'ec90575502e0de726847bb3c1c10ae872f26823b'))
    subprocess.run([sys.executable,'-m','pytest','-q','-s','C26_INTERPENETRATION.py','C27_JOINED_HISTORY.py','C29_HYPOTHESIS_IDENTITY.py','test_C30_JOINED_READER.py','test_compound_profile_recipient.py'],cwd=p,check=True)
