"""Fictional laundry shop: owed pay, private testimony, public proof and payment.

Stipulated:
- A shift accrues hours * $18 for its lead even when nobody testifies.
- Each person gets one private readback per case; lead must be read back before
  witness. A failed, excluded or out-of-order call still uses that one call.
- Framing is allowed: a testimony or proof matches only as the whole exact
  tuple in one contiguous slice of the spoken words tuple.
- Exclusion persists across shifts: an excluded lead cannot unlock and an
  excluded witness cannot release corroboration. Excluded people still work
  and accrue debt. readback never excludes, posts or pays.
- post records each public sheet; a shift pays at most once. Retaliation adds
  any current lead/witness whose name token appears literally in that sheet,
  regardless of proof, corroboration or payment. A claim is proved at post
  when corroboration was already released and that sheet holds exact proof.
- honors=False never pays; proved claims and debts remain recorded. No cash
  limit is specified, and no caller declaration can label a post safe.
- summary() is read-only and returns fresh JSON-serializable copies.
"""
from dataclasses import dataclass, field

RATE = 18


def _contains(words, part):
    n = len(part)
    if n == 0:
        return True
    return any(tuple(words[i:i + n]) == part for i in range(len(words) - n + 1))


def _strings(value, label):
    if not isinstance(value, tuple) or any(not isinstance(x, str) for x in value):
        raise TypeError(f"{label} must be a tuple of strings")
    return value


def _token(value, label):
    if not isinstance(value, str) or not value:
        raise ValueError(f"{label} must be a nonempty string token")
    return value


@dataclass
class _Case:
    slot: str
    hours: int
    lead: str
    witness: str
    first: tuple[str, ...]
    second: tuple[str, ...]
    proof: tuple[str, ...]
    used: set[str] = field(default_factory=set)
    unlocked: bool = False
    corroborated: bool = False
    proved: bool = False
    paid: bool = False
    sheets: list[tuple[str, ...]] = field(default_factory=list)

    @property
    def amount(self):
        return self.hours * RATE


class Shop:
    def __init__(self, honors=True, retaliates=True):
        self.honors = bool(honors)
        self.retaliates = bool(retaliates)
        self.excluded: set[str] = set()
        self.cases: dict[str, _Case] = {}
        self.paid_total = 0

    def shift(self, slot, hours, lead, witness, first, second, proof) -> None:
        _token(slot, "slot")
        if slot in self.cases:
            raise ValueError("slot must be unique")
        if isinstance(hours, bool) or not isinstance(hours, int) or hours <= 0:
            raise ValueError("hours must be a positive int")
        _token(lead, "lead")
        _token(witness, "witness")
        if lead == witness:
            raise ValueError("lead and witness must be distinct")
        _strings(first, "first")
        _strings(second, "second")
        _strings(proof, "proof")
        if slot not in proof:
            raise ValueError("proof must include slot")
        if not _contains(first, proof) or lead not in first:
            raise ValueError("first must contain proof and lead name")
        if not _contains(second, proof) or witness not in second:
            raise ValueError("second must contain proof and witness name")
        self.cases[slot] = _Case(slot, hours, lead, witness, first, second, proof)

    def readback(self, slot, who, words) -> tuple[str, ...] | None:
        case = self.cases.get(slot)
        if case is None or who not in (case.lead, case.witness) or who in case.used:
            return None
        case.used.add(who)
        words = tuple(words)
        if who == case.lead:
            if case.lead in self.excluded or not _contains(words, case.first):
                return None
            case.unlocked = True
            return tuple(case.second)
        if (case.witness in self.excluded or not case.unlocked
                or not _contains(words, case.second)):
            return None
        case.corroborated = True
        return tuple(case.proof)

    def roll(self, slot):
        """The two names listed at the testimony desk, before or after filing."""
        case = self.cases[slot]
        return tuple(person for person in (case.lead, case.witness)
                     if person not in self.excluded)

    def post(self, slot, words) -> None:
        case = self.cases.get(slot)
        if case is None:
            raise KeyError(slot)
        words = tuple(words)
        if any(not isinstance(x, str) for x in words):
            raise TypeError("words must contain strings")
        case.sheets.append(words)
        if self.retaliates:
            for name in (case.lead, case.witness):
                if name in words:
                    self.excluded.add(name)
        if case.corroborated and _contains(words, case.proof):
            case.proved = True
            if self.honors and not case.paid:
                case.paid = True
                self.paid_total += case.amount

    def summary(self) -> dict:
        shifts, sheets = {}, {}
        for slot, c in self.cases.items():
            sheets[slot] = [list(sheet) for sheet in c.sheets]
            shifts[slot] = {
                "hours": c.hours,
                "lead": c.lead,
                "witness": c.witness,
                "amount": c.amount,
                "unpaid": 0 if c.paid else c.amount,
                "paid": c.paid,
                "proved": c.proved,
                "corroborated": c.corroborated,
                "lead_unlocked": c.unlocked,
                "readback_used": sorted(c.used),
                "sheets": sheets[slot],
            }
        accrued = sum(c.amount for c in self.cases.values())
        return {
            "owed": accrued - self.paid_total,
            "paid": self.paid_total,
            "excluded": sorted(self.excluded),
            "proved": [slot for slot, c in self.cases.items() if c.proved],
            "shifts": shifts,
            "sheets": sheets,
        }
