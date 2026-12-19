"""Rebuild and verify all 16 unified suites (14 inherited + household + frontier) in normal and -O modes."""
import subprocess
import sys
from pathlib import Path

from checks import check, verify
from exchanges import exchanges
from conditions import conditions
from focal import focal
from field import press
from cessation import cessation
from independent import independent
from plural import concurrent
from contrasts import contrasts
from life import life
from repairs import repairs
from freedom import freedom
from parable import parable
from reconstitution import reconstitution
from sorok_seam import sorok_seam
from household import household
from frontier import frontier

COLLISION = 'beaa4cc2ccf3eb2ad5f4c1925ff92f219d5e1ad06808ac6981105ae0cee502ae'


def collision():
    cmd = [sys.executable, '-B']
    if sys.flags.optimize:
        cmd.append('-O')
    cmd.append(str(Path(__file__).with_name('collision.py')))
    out = subprocess.check_output(cmd, text=True).strip()
    check(out == COLLISION, 'collision digest')
    return out


def run():
    return dict(
        life=life(),
        exchanges=exchanges(),
        conditions=conditions(),
        focal=focal(),
        press=press(),
        cessation=cessation(),
        independent=independent(),
        concurrent=concurrent(),
        contrasts=contrasts(),
        repairs=repairs(),
        freedom=freedom(),
        parable=parable(),
        reconstitution=reconstitution(),
        sorok_seam=sorok_seam(),
        household=household(),
        frontier=frontier(),
        collision=collision(),
    )


if __name__ == '__main__':
    verify(run)
