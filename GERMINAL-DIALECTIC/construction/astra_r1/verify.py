"""Verify byte-for-byte receipts in separate interpreters, including red probes."""
from hashlib import sha256
from pathlib import Path
from subprocess import run
import sys

HERE = Path(__file__).resolve().parent


def check(label, source, expected, args=(), status=0):
    data = expected.read_bytes()
    for flags in ([], ['-O']):
        task = run([sys.executable,'-B',*flags,str(source),*map(str,args)], capture_output=True)
        if task.returncode != status or task.stdout != data or task.stderr:
            sys.stderr.buffer.write(task.stderr)
            raise SystemExit(f'{label} {flags} exit={task.returncode} stdout={sha256(task.stdout).hexdigest()}')
    print(f'{label} normal = -O = published   exit {status}   {len(data)} bytes   {sha256(data).hexdigest()}')


if __name__ == '__main__':
    if len(sys.argv) != 2:
        raise SystemExit('give the path to an unmodified carbon_r1 at 3353f8c0b')
    original = Path(sys.argv[1]).resolve()
    check('Carbon', original/'adversarial_courts.py', original/'RESULT_CARBON_R1.json')
    check('Challenge', HERE/'attack.py', HERE/'attack.json', [original], status=1)
    check('Freeze', HERE/'freeze.py', HERE/'frozen.json')
    check('Astra', HERE/'probe.py', HERE/'result.json')
