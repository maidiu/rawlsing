"""Rawlsing Next namespace package with R13 owner compatibility attachment."""
from . import pre553_empirical_authority as _authority

if not hasattr(_authority, "require_positive_authority_for_sources"):
    from .r13_authority_compat import require_positive_authority_for_sources
    _authority.require_positive_authority_for_sources = require_positive_authority_for_sources
