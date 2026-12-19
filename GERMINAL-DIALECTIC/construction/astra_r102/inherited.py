"""Rebuild and verify all 14 unified suites (9 inherited + 5 new horizon suites) in normal and -O modes."""
from checks import verify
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
    )


if __name__ == '__main__':
    verify(run)
