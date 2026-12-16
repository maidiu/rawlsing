from dataclasses import dataclass
Conditional = object


class InquiryHold(RuntimeError):
    pass


@dataclass(frozen=True)
class Question:
    key: str
    kind: str  # 'empirical' (axes) or 'access' (original scope, activity)
    target: tuple
    warrant: str


@dataclass(frozen=True)
class Inquiry:
    base: Conditional
    questions: tuple[Question, ...]
    warrant: str


@dataclass(frozen=True)
class Receipt:
    inquiry: Inquiry
    question: Question
    value: object  # full projected count table or strict bool
    source: str
    warrant: str


def _count_row(v):
    if (type(v) is not tuple or any(type(x) is not tuple or len(x)!=2 or type(x[0]) is not tuple
            or type(x[1]) is not int or x[1]<0 for x in v) or len(dict(v))!=len(v)):
        raise InquiryHold('invalid empirical count receipt')
    return frozenset(v)

