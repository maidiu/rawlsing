"""Small process boundary. No research module, model or carrier is mounted here."""
import sys
from astra_wp3.compiler import compile_edition
from astra_wp3.contracts import wire

# All imports are over. No filesystem, process, network, code loading, dynamic
# evaluation or private handle in the computation. This is test instrumentation,
# not a general-purpose sandbox against arbitrary native code.
blocked=[]
def audit(event,args):
    if event in ('open','import','exec','compile','os.system','ctypes.dlopen') or event.startswith(
            ('subprocess.','socket.','os.','shutil.','urllib.','http.','sqlite3.')):
        blocked.append(event)
        raise PermissionError('sealed')
sys.addaudithook(audit)
try:
    open('swapped_target','rb')
except PermissionError:
    pass
if blocked!=['open']:
    raise RuntimeError('resource gate not active')
packet=compile_edition(sys.stdin.buffer.read())
if blocked!=['open']:
    raise RuntimeError('unexpected access')
sys.stdout.buffer.write(wire(packet))
