"""
printcrawler: metadata extraction for Scienion print run output.

Crawls a print run directory and builds a structured catalog of every
file in it -- what type of file it is, its path, timestamps, and the
metadata encoded in its filename -- without reading file content.
"""

from .parser import (
    parse_family,
    parse_structural_fields,
    parse_date,
    parse_time,
)
from .file_crawler import PrintFile, PrintRun, unique_ids

__all__ = [
    "parse_family",
    "parse_structural_fields",
    "parse_date",
    "parse_time",
    "PrintFile",
    "PrintRun",
    "unique_ids",
]
