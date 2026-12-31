"""Successor surface. Commit through Chronicle."""
from .base import Result
from .forms import View, digest, encode, form, plain
from .chronicle import Chronicle

__all__ = ('Chronicle', 'Result', 'View', 'digest', 'encode', 'form', 'plain')
