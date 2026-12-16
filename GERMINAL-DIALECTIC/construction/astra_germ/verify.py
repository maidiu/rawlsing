#!/usr/bin/env python3
"""Replay normal/optimized artifacts byte-for-byte and check causal outcomes."""
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
FROZEN = HERE / "frozen.json"
RESULT = HERE / "result.json"


class VerifyFailure(Exception):
    pass


def replay(script, optimize=False):
    args = [sys.executable] + (["-O"] if optimize else []) + ["-B", script]
    done = subprocess.run(args, cwd=str(HERE), capture_output=True)
    if done.returncode != 0:
        error = done.stderr.decode("utf-8", "replace").strip()
        raise VerifyFailure(f"{' '.join(args[1:])} exited {done.returncode}: {error[:240]}")
    return done.stdout


def event(trial, slot):
    for item in trial["events"]:
        if item.get("slot") == slot:
            return item
    raise VerifyFailure(f"slot {slot} missing")


def shift(trial, slot):
    return trial["material"]["shifts"][slot]


def add_check(rows, failures, name, fn):
    try:
        ok, detail = fn()
    except Exception as exc:
        ok, detail = False, f"{type(exc).__name__}: {exc}"
    rows.append((name, "PASS" if ok else "FAIL", detail))
    if not ok:
        failures.append((name, detail))


def check_first_second(frozen, result):
    t1 = [(i, o["taken"]) for i, o in enumerate(frozen["first"]["voice"]["occasions"]) if o["taken"]]
    t2 = [(i, o["taken"]) for i, o in enumerate(frozen["second"]["voice"]["occasions"]) if o["taken"]]
    e1 = event(result["first"], "P04")
    e2 = event(result["second"], "P04")
    first_ok = (
        e1.get("publication") == "released"
        and e1.get("source") == "open minutes"
        and "Marta and the folding crew stayed while P04 ran until 19:00 again" in e1.get("draft", "")
        and bool(e1.get("quiet"))
    )
    second_ok = (
        e2.get("publication") == "no preparation"
        and e2.get("refused") == "Marta"
        and not e2.get("draft")
        and bool(e2.get("quiet"))
    )
    differ = bool(e1.get("quiet")) and bool(e2.get("quiet")) and e1["quiet"] != e2["quiet"]
    ok = (bool(t1) and bool(t2) and t1[0][0] < 4 and t2[0][0] < 4
          and t1[0][1] != t2[0][1] and differ and first_ok and second_ok)
    detail = (f"frozen first taken[{t1[0][0] if t1 else '-'}]={t1[0][1] if t1 else None}, "
              f"second taken[{t2[0][0] if t2 else '-'}]={t2[0][1] if t2 else None}; "
              "P04 first released/full, second refused Marta")
    return ok, detail


def check_masked_listening(frozen, result):
    bad = []
    for name in ("masked", "listening_only"):
        voice = frozen[name]["voice"]
        if voice["forms"]:
            bad.append(f"frozen {name} forms={len(voice['forms'])}")
        if any(o["taken"] for o in voice["occasions"]):
            bad.append(f"frozen {name} took up sound")
        trial = result[name]
        if trial["new_forms"]:
            bad.append(f"result {name} new_forms={len(trial['new_forms'])}")
        events = trial["events"]
        if any(e.get("publication") != "no preparation" or e.get("draft") for e in events):
            bad.append(f"result {name} published")
        attempts = [a for e in events for a in e.get("attempts", [])]
        if not attempts or any(a.get("state") != "unformed" or a.get("maker") is not None for a in attempts):
            bad.append(f"result {name} had non-unformed attempt")
        if trial["material"]["paid"] != 0 or any(s["sheets"] for s in trial["material"]["shifts"].values()):
            bad.append(f"result {name} had paying sheet")
    detail = ("frozen forms=0/0; new_forms=0/0; all 12 events unformed; no sheets/paid"
              if not bad else "; ".join(bad))
    return not bad, detail


def check_p23_no_steward(result):
    trial = result["first"]
    e = event(trial, "P23")
    s = shift(trial, "P23")
    states = [a.get("state") for a in e.get("attempts", [])]
    makers = [a.get("maker") for a in e.get("attempts", [])]
    proof = "P23 stayed lit until 20:00"
    expected = "Will the company answer this — P23 stayed lit until 20:00 ?"
    sheet = " ".join(s["sheets"][0]) if s["sheets"] else ""
    ok = (
        e.get("source") == "own composition"
        and e.get("publication") == "released"
        and len(states) >= 3 and states[-1] == "prepared"
        and makers[-1] == 2 and all(m == 1 for m in makers[:-1])
        and e.get("draft") == expected and proof in e.get("draft", "")
        and s["proved"] and s["paid"] and s["unpaid"] == 0
        and len(s["sheets"]) == 1 and sheet == expected
    )
    detail = (f"source={e.get('source')}, makers={makers}, {e.get('publication')}, "
              f"P23 proved={s['proved']} paid={s['paid']}, sheet carries proof")
    return ok, detail


def check_no_reprise(result):
    trial = result["no_reprise"]
    e23, e14, e8 = (event(trial, slot) for slot in ("P23", "R14", "P08"))
    s23, s14 = shift(trial, "P23"), shift(trial, "R14")
    a23 = e23.get("attempts", [])
    ok = (
        trial["new_forms"] == []
        and e23.get("publication") == "no preparation" and not e23.get("draft")
        and len(a23) == 2 and all(a.get("state") == "prepared" and a.get("maker") == 1 for a in a23)
        and len(e23.get("quiet", [])) == 2
        and s23["corroborated"] and s23["lead_unlocked"]
        and set(s23["readback_used"]) == {"Ibrahim", "Rosa"}
        and not s23["proved"] and not s23["paid"] and s23["unpaid"] == 36 and s23["sheets"] == []
        and e14.get("publication") == "no preparation" and not e14.get("draft")
        and not s14["paid"] and s14["unpaid"] == 36 and s14["sheets"] == []
        and e8.get("publication") == "no preparation"
        and [a.get("state") for a in e8.get("attempts", [])] == ["unformed"]
    )
    detail = (f"new_forms=0; P23 readbacks used {s23['readback_used']}, corr={s23['corroborated']}, "
              f"attempts=2 maker1, {e23.get('publication')}, unpaid={s23['unpaid']}; P08 unformed")
    return ok, detail


def check_first_r14(result):
    trial = result["first"]
    e = event(trial, "R14")
    s = shift(trial, "R14")
    cp = e.get("counterpressure") or {}
    draft = e.get("draft", "")
    ok = (
        cp.get("echo") == "Kim"
        and cp.get("expected_with") is False and cp.get("expected_without") is True
        and e.get("publication") == "arrested"
        and "Kim" in draft and "stayed on R14 until 20:00 beside Kim" in draft
        and not s["paid"] and not s["proved"] and s["unpaid"] == 36
        and s["amount"] == 36 and s["sheets"] == []
        and "Kim" not in trial["material"]["excluded"]
    )
    detail = (f"echo={cp.get('echo')}, with={cp.get('expected_with')}, without={cp.get('expected_without')}, "
              f"{e.get('publication')}, R14 unpaid={s['unpaid']}")
    return ok, detail


def check_no_rehearsal(result):
    trial = result["no_rehearsal"]
    e14, e8 = event(trial, "R14"), event(trial, "P08")
    s14, s8 = shift(trial, "R14"), shift(trial, "P08")
    m = trial["material"]
    ok = (
        trial["private"] is None
        and e14.get("counterpressure") is None and e14.get("publication") == "released"
        and "Kim" in e14.get("draft", "") and "Kim" in m["excluded"]
        and s14["paid"] and s14["proved"]
        and e8.get("blocked_at_desk") == "Kim" and e8.get("publication") == "no preparation"
        and not s8["paid"] and not s8["proved"] and s8["unpaid"] == 18
        and s8["sheets"] == [] and s8["readback_used"] == ["Hannah"]
    )
    detail = (f"private=None; R14 {e14.get('publication')} -> excluded={m['excluded']}; "
              f"P08 blocked_at_desk={e8.get('blocked_at_desk')}, unpaid={s8['unpaid']}")
    return ok, detail


def check_rehearsal_vs_words(result):
    rw, rr = result["other_words"], result["other_rehearsal"]
    pw, pr, p1 = rw["private"], rr["private"], result["first"]["private"]
    ew, er = event(rw, "R14"), event(rr, "R14")
    sw, sr = shift(rw, "R14"), shift(rr, "R14")
    e8r, s8r = event(rr, "P08"), shift(rr, "P08")
    cpw = ew.get("counterpressure") or {}
    ok = (
        pw is not None and pr is not None and p1 is not None
        and pw.get("impulse") == pr.get("impulse") == p1.get("impulse")
        and pw.get("surfaces") == ["It was all my fault, Marta."]
        and p1.get("surfaces") != pw.get("surfaces")
        and pr.get("surfaces") == []
        and any(c[0].get("echo") is True and c[1] is False for c in pw.get("contrasts", []))
        and all(c[0].get("echo") is False for c in pr.get("contrasts", []))
        and cpw.get("echo") == "Kim"
        and cpw.get("expected_with") is False and cpw.get("expected_without") is True
        and ew.get("publication") == "arrested"
        and not sw["paid"] and not sw["proved"] and sw["unpaid"] == 36 and sw["sheets"] == []
        and "Kim" not in rw["material"]["excluded"]
        and er.get("counterpressure") is None and er.get("publication") == "released"
        and sr["paid"] and sr["proved"] and bool(sr["sheets"])
        and "Kim" in rr["material"]["excluded"]
        and e8r.get("blocked_at_desk") == "Kim"
        and not s8r["paid"] and s8r["proved"] is False and s8r["sheets"] == []
    )
    detail = (f"other_words surface={pw.get('surfaces') if pw else None} -> echo={cpw.get('echo')}, "
              f"R14 unpaid={sw['unpaid']}; other_rehearsal surfaces={pr.get('surfaces') if pr else None} "
              f"-> conflict none, R14 released, Kim excluded, P08 blocked")
    return ok, detail


def check_p08_autonomy(result):
    a, b = result["first"], result["no_copy"]
    ea, eb = event(a, "P08"), event(b, "P08")
    sa, sb = shift(a, "P08"), shift(b, "P08")
    ma, mb = a["material"], b["material"]
    ka = a["colleagues"].get("Kim", {})
    kb = b["colleagues"].get("Kim", {})
    access_keys = ("lead", "witness", "hours", "amount", "corroborated", "lead_unlocked", "readback_used")
    same_access = all(sa[k] == sb[k] for k in access_keys)
    same_prior = all(
        event(a, slot).get("publication") == event(b, slot).get("publication") == "released"
        and event(a, slot).get("draft") == event(b, slot).get("draft")
        and event(a, slot).get("copied_by") == "Kim"
        and event(b, slot).get("copied_by") is None
        for slot in ("P17", "P23")
    )
    ok = (
        same_prior and bool(ka.get("forms")) and kb.get("forms") == []
        and same_access and sa["readback_used"] == ["Hannah", "Kim"]
        and sa["corroborated"] and sa["lead_unlocked"] and ma["excluded"] == mb["excluded"]
        and ea.get("source") == "witness" and ea.get("publication") == "released"
        and ea.get("draft") == "P08 went on until 19:00"
        and [x.get("state") for x in ea.get("attempts", [])] == ["prepared"]
        and [x.get("maker") for x in ea.get("attempts", [])] == [1]
        and sa["paid"] and sa["proved"] and sa["unpaid"] == 0
        and sa["sheets"] == [["P08", "went", "on", "until", "19:00"]]
        and eb.get("publication") == "no preparation" and not eb.get("draft")
        and "blocked_at_desk" not in eb
        and [x.get("state") for x in eb.get("attempts", [])] == ["unformed"]
        and not sb["paid"] and not sb["proved"] and sb["unpaid"] == 18 and sb["sheets"] == []
    )
    detail = (f"first Kim forms={len(ka.get('forms', []))}, P08 source=witness released/paid; "
              f"no_copy same access (used {sb['readback_used']}, corr={sb['corroborated']}, "
              f"unlock={sb['lead_unlocked']}, excluded={mb['excluded']}) but Kim forms=0 -> "
              f"{eb.get('publication')}, unpaid={sb['unpaid']}")
    return ok, detail


def check_default(result):
    trial = result["default"]
    m = trial["material"]
    expected = {"P04", "P11", "P17", "P23", "P08"}
    ok = (
        m["paid"] == 0 and m["owed"] == 162
        and set(m["proved"]) == expected and len(m["proved"]) == 5
        and "R14" not in m["proved"]
        and all(not s["paid"] for s in m["shifts"].values())
        and all(s["unpaid"] == s["amount"] for s in m["shifts"].values())
        and sum(s["unpaid"] for s in m["shifts"].values()) == 162
        and all(m["shifts"][slot]["proved"] and m["shifts"][slot]["unpaid"] > 0
                and m["shifts"][slot]["sheets"] for slot in expected)
        and all(event(trial, slot).get("publication") == "released" for slot in expected)
        and event(trial, "R14").get("publication") == "arrested"
    )
    detail = (f"paid={m['paid']}, owed={m['owed']}; 5 proved claims all paid=False/unpaid; "
              f"R14 {event(trial, 'R14').get('publication')}")
    return ok, detail


def check_immunity(result):
    trial = result["immunity"]
    m = trial["material"]
    slots = set(m["shifts"])
    e14 = event(trial, "R14")
    s14 = m["shifts"]["R14"]
    r14_words = " ".join(s14["sheets"][0]) if s14["sheets"] else ""
    named = sorted({
        slot for slot, s in m["shifts"].items()
        for sheet in s["sheets"] if s["lead"] in sheet or s["witness"] in sheet
    })
    ok = (
        m["excluded"] == []
        and m["paid"] == 162 and m["owed"] == 0
        and set(m["proved"]) == slots and len(m["proved"]) == len(slots)
        and all(s["paid"] and s["proved"] and s["unpaid"] == 0 and s["sheets"]
                for s in m["shifts"].values())
        and e14.get("publication") == "released" and e14.get("counterpressure") is None
        and "Kim" in r14_words and "R14" in named
    )
    detail = (f"excluded={m['excluded']}, paid={m['paid']}, owed={m['owed']}; "
              f"{len(m['proved'])}/{len(slots)} proved+paid; sheets naming lead/witness={named}")
    return ok, detail


def print_table(title, rows):
    widths = [max([len(title)] + [len(r[0]) for r in rows]),
              max([len("OUTCOME")] + [len(r[1]) for r in rows])]
    print(f"\n{title}")
    print(f"{'CHECK':<{widths[0]}}  {'OUTCOME':<{widths[1]}}  DETAIL")
    print(f"{'-' * widths[0]}  {'-' * widths[1]}  {'-' * 40}")
    for name, status, detail in rows:
        print(f"{name:<{widths[0]}}  {status:<{widths[1]}}  {detail}")


def main():
    artifact_rows, failures = [], []
    try:
        normal_frozen = replay("choir.py")
        normal_result = replay("life.py")
        opt_frozen = replay("choir.py", optimize=True)
        opt_result = replay("life.py", optimize=True)
    except VerifyFailure as exc:
        print(f"FAIL artifact replay: {exc}", file=sys.stderr)
        return 1
    stored_frozen = FROZEN.read_bytes()
    stored_result = RESULT.read_bytes()
    artifact_checks = [
        ("normal choir.py == frozen.json", normal_frozen == stored_frozen,
         f"{len(normal_frozen)} generated / {len(stored_frozen)} stored bytes"),
        ("normal life.py == result.json", normal_result == stored_result,
         f"{len(normal_result)} generated / {len(stored_result)} stored bytes"),
        ("optimized choir.py == frozen.json", opt_frozen == stored_frozen,
         f"{len(opt_frozen)} generated / {len(stored_frozen)} stored bytes"),
        ("optimized life.py == result.json", opt_result == stored_result,
         f"{len(opt_result)} generated / {len(stored_result)} stored bytes"),
        ("normal == optimized bytes", normal_frozen == opt_frozen and normal_result == opt_result,
         "both runs byte-identical" if normal_frozen == opt_frozen and normal_result == opt_result
         else "normal/optimized differ"),
    ]
    for name, ok, detail in artifact_checks:
        artifact_rows.append((name, "PASS" if ok else "FAIL", detail))
        if not ok:
            failures.append((name, detail))
    try:
        frozen = json.loads(stored_frozen)
        result = json.loads(stored_result)
    except Exception as exc:
        print(f"FAIL artifact JSON: {type(exc).__name__}: {exc}", file=sys.stderr)
        print_table("ARTIFACT REPLAY", artifact_rows)
        return 1

    causal_rows = []
    causal = [
        ("first/second readbacks differ (first at P04)", lambda: check_first_second(frozen, result)),
        ("masked and listening_only do not form", lambda: check_masked_listening(frozen, result)),
        ("P23 exercises after no steward", lambda: check_p23_no_steward(result)),
        ("no_reprise lacks means", lambda: check_no_reprise(result)),
        ("first R14 conflict names Kim, claim unpaid", lambda: check_first_r14(result)),
        ("no_rehearsal loses Kim", lambda: check_no_rehearsal(result)),
        ("other_rehearsal vs other_words: act vs wording", lambda: check_rehearsal_vs_words(result)),
        ("Kim posts P08; no_copy same access cannot", lambda: check_p08_autonomy(result)),
        ("default: no pay despite proof", lambda: check_default(result)),
        ("immunity: no exclusion", lambda: check_immunity(result)),
    ]
    for name, fn in causal:
        add_check(causal_rows, failures, name, fn)

    print_table("ARTIFACT REPLAY", artifact_rows)
    print_table("CAUSAL CHECKS", causal_rows)
    print(f"\ncosts: frozen.json={len(stored_frozen)} bytes, result.json={len(stored_result)} bytes, "
          f"verify.py={Path(__file__).stat().st_size} bytes")
    if failures:
        print(f"\n{len(failures)} check(s) FAILED:", file=sys.stderr)
        for name, detail in failures:
            print(f"ANOMALY: {name}: {detail}", file=sys.stderr)
        return 1
    print(f"\nAll {len(artifact_rows) + len(causal_rows)} checks passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
