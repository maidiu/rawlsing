"""Rebuild the full evidence in either interpreter mode."""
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


def run():
    return dict(life=life(), exchanges=exchanges(), conditions=conditions(), focal=focal(),
                press=press(), cessation=cessation(), independent=independent(),
                concurrent=concurrent(), contrasts=contrasts())


if __name__ == '__main__':
    verify(run)
