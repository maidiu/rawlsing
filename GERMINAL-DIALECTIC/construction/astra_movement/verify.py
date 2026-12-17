import json
import sys
from copy import deepcopy
from pathlib import Path

from germ import digest


def check(ok, msg):
    if not ok:
        raise AssertionError(msg)


def fork(world, remove, restore, exercise):
    control = deepcopy(world)
    broken = deepcopy(world)
    item = remove(broken)
    restored = deepcopy(broken)
    restore(restored, deepcopy(item))

    before = digest(world.state())
    check(before == digest(restored.state()), "restored prestate differs")
    check(before != digest(broken.state()), "cut prestate unchanged")

    whole = exercise(control)
    cut = exercise(broken)
    healed = exercise(restored)
    whole_json = json.dumps(whole, sort_keys=True)
    check(whole_json != json.dumps(cut, sort_keys=True), "cut observation matches whole")
    check(whole_json == json.dumps(healed, sort_keys=True), "restored observation differs")

    after = digest(control.state())
    cut_after = digest(broken.state())
    restored_after = digest(restored.state())
    check(after == restored_after, "restored poststate differs")

    return {
        "whole": whole,
        "cut": cut,
        "before": before,
        "after": after,
        "cut_after": cut_after,
        "restored_after": restored_after,
    }


if __name__ == "__main__":
    from movement import run

    root = Path(__file__).resolve().parent

    def load(name):
        return json.loads((root / name).read_text(encoding="utf-8"))

    first = run(load("life.json"), load("proposal.json"))
    second = run(load("life.json"), load("proposal.json"))
    text = json.dumps(first, sort_keys=True, indent=2) + "\n"
    check(text == json.dumps(second, sort_keys=True, indent=2) + "\n", "replay differs")

    target = root / "evidence.json"
    if "--write" in sys.argv[1:]:
        target.write_bytes(text.encode("utf-8"))
    else:
        check(target.exists(), "evidence.json missing")
        check(target.read_bytes() == text.encode("utf-8"), "evidence.json differs")
    print(digest(first))
