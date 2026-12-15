"""R37 exact owner symbolic participation subarms, separated for tool deadline."""
from pathlib import Path
import hashlib,sys
p=Path(__file__).resolve().parent.parent/'source/tests/test_m1_ruh_repeated_mediation.py'
b=p.read_bytes()
if hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()!='6a8e2e6faedb8dd8f8676991d343eda4289205d0':raise RuntimeError('fixture mismatch')
ns={'__name__':'owner_fixture'}
exec(compile(b,str(p),'exec'),ns)
for mode in sys.argv[1:]:
    print('OWNER_MODE',mode)
    ns['RepeatedConfiguration']().arm('APPROACH','admit',symbolic_mode='admit',participation_mode=mode)
    print('PASS',mode)
