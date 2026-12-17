"""Exact mixtures of feasible contingent courses for a finite Horizon.

A column is a complete nonanticipating course across all supplied histories.
Generate only courses needed to settle the question. Never multiply the
frequencies of independently optimized offices or histories.
"""
from dataclasses import dataclass
from fractions import Fraction as F

import z3 as z

from mastra.families import Held, rational


@dataclass(frozen=True)
class Optimum:
    value: F
    # A sparse mathematical witness. Each column contains active keys per
    # historical branch. Weights refer to model mass, never historical odds.
    mixture: tuple
    # Nonzero multipliers for (hard lower bounds, optimized scores).
    # Their weighted sum is at most value * denominator on EVERY course.
    hard: tuple
    scores: tuple


@dataclass(frozen=True)
class Conflict:
    reason: str
    certificate: Optimum


@dataclass(frozen=True)
class Limits:
    lower: F
    upper: F
    proofs: tuple
    # A None entry means a sharp limit unattainable with required supports.
    attained: tuple


def _dot(coefficients, values):
    return z.Sum([a*b for a,b in zip(coefficients,values,strict=True)]+[z.RealVal(0)])


def _check(solver):
    result = solver.check()
    if result==z.unknown:
        raise Held(solver.reason_unknown())
    return result==z.sat


class Courses:
    """Internal master for scores compiled solely from the supplied rows."""
    def __init__(self,horizon,*,withdrawn=(),budget=256,timeout_ms=10000):
        if type(budget) is not int or budget<1 or type(timeout_ms) is not int or timeout_ms<1:
            raise ValueError("finite policy and solve budgets required")
        self.rows = horizon.rows
        self.budget = budget
        self.timeout_ms = timeout_ms
        self.oracle = z.Solver()
        self.oracle.set(timeout=timeout_ms)
        self.oracle.add(*horizon.solver.assertions())
        self.oracle.add(*(z.Not(horizon.controls[k]) for k in withdrawn if k in horizon.controls))
        self.columns = []
        self.checks = 0
        if not self._add(z.BoolVal(True)):
            raise Held("no feasible base course")

    def _add(self,violation):
        self.oracle.push()
        try:
            self.checks += 1
            self.oracle.add(violation)
            if not _check(self.oracle):
                return False
            if len(self.columns)>=self.budget:
                raise Held("course budget exhausted before certification")
            m = self.oracle.model()
            keys = tuple(frozenset(k for k,x in row.items()
                                   if z.is_true(m.eval(x,model_completion=True)))
                         for row in self.rows)
            self.columns.append((keys,m))
            return True
        finally:
            self.oracle.pop()

    def _maximize(self,hard,scores,denom):
        """Max min_j E[score_j]/E[denom] subject to E[hard_i]>=0.

        Nonnegative denominator. Caller has established a feasible restricted
        mixture with positive denominator. Fractional objectives are bounded.
        """
        a = [z.FreshReal("price") for _ in hard]
        b = [z.FreshReal("score") for _ in scores]
        u = z.FreshReal("value")
        # Equality of primal and dual objectives replaces numerical LP
        # tolerances. Only the last, universal inequality needs an oracle.
        dual = _dot(a,hard)+_dot(b,scores)
        vectors = []
        weights = []
        while True:
            for _,m in self.columns[len(vectors):]:
                vectors.append(tuple(rational(m.eval(x)) for x in (*hard,*scores,denom)))
                weights.append(z.FreshReal("weight"))
            lp = z.Solver()
            lp.set(timeout=self.timeout_ms)
            lp.add(*(x>=0 for x in (*a,*b,*weights)),z.Sum(b)==1)
            for row in vectors:
                lp.add(_dot((*a,*b),row[:-1])<=u*row[-1])
            for i,values in enumerate(zip(*vectors)):
                mass = _dot(weights,values)
                if i==len(hard)+len(scores):
                    lp.add(mass==1)
                else:
                    lp.add(mass>=(0 if i<len(hard) else u))
            if not _check(lp):
                raise Held("restricted primal/dual certificate unavailable")
            answer = lp.model()
            priced = z.substitute(dual-u*denom,*[(x,answer.eval(x)) for x in (u,*a,*b)])
            if self._add(z.simplify(priced>0)):
                continue
            value = lambda x:rational(answer.eval(x))
            mass = sum(map(value,weights))
            witness = tuple((p/mass,self.columns[i][0]) for i,x in enumerate(weights)
                            if (p:=value(x)))
            nonzero = lambda xs:tuple((i,q) for i,x in enumerate(xs) if (q:=value(x)))
            return Optimum(value(u),witness,nonzero(a),nonzero(b))

    def envelope(self,hard,supports,n,d):
        """Sharp event ratio over one family. Strict support is simultaneous."""
        hard = tuple(map(z.simplify,hard))
        supports = (*supports,d)
        one = z.RealVal(1)
        if hard:
            feasible = self._maximize((),hard,one)
            if feasible.value<0:
                return Conflict("INCOMPATIBLE_RESTRICTIONS",feasible)
        positive = self._maximize(hard,supports,one)
        if positive.value<=0:
            return Conflict("NO_SIMULTANEOUS_SUPPORT",positive)
        def end(sign):
            proof = self._maximize(hard,(sign*n,),d)
            # Preserve exact equality at the endpoint while requiring all
            # previous denominators to remain positive in the same model.
            gap = sign*n - z.RealVal(proof.value)*d
            face = self._maximize((*hard,gap,-gap),supports,one)
            return sign*proof.value,proof,face.mixture if face.value>0 else None
        lo,left,lw = end(-1)
        hi,right,rw = end(1)
        return Limits(lo,hi,(left,right),(lw,rw))
