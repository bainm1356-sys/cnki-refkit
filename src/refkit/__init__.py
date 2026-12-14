"""refkit: GB/T 7714 reference list checker and converter."""

from .core import Issue, Reference, clean_list, parse_entry, parse_text, to_bibtex, validate

__all__ = [
    "Issue",
    "Reference",
    "clean_list",
    "parse_entry",
    "parse_text",
    "to_bibtex",
    "validate",
]

__version__ = "0.1.0"
