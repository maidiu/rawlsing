"""Explicit non-executable inquiry history record types for B102 wire."""
from dataclasses import dataclass
from fractions import Fraction
from B84_ATTEMPT_POLICY_REPLAY import Certificate

@dataclass(frozen=True)
class Stage:
    certificate: Certificate
    history: tuple
    minimum: Fraction

@dataclass(frozen=True)
class InquiryChain:
    stages: tuple
