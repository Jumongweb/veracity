"""Standalone offline verifier. Imports no Core, Hound, DIC, API, database or server package (brief 17)."""
from .check import check_bundle

__all__ = ["check_bundle"]
