"""
Filename parsing utilities for Scienion print run output.

Every function in this module takes a raw filename string and returns
pieces of metadata extracted from it. Nothing in this module touches
the filesystem -- that's the job of :mod:`printcrawler.file_crawler`.
"""

import re
from datetime import datetime


CATEGORY_PATTERN = re.compile(
    r"(AutoDrop|ScanArea|QC-Data|QC-Result|QC|Logfile|TgtPos)"
)

print_id = re.compile(r"(print\d+)")
lyt_ = re.compile(r"(lyt\d+)")
run_ = re.compile(r"(run\d+)")
date_ = re.compile(r"(20\d{6})")
index_ = re.compile(r"print\d+_lyt\d+run\d+_\d{8}_(\d+)_")

time_after_keyword = {"AutoDrop", "ScanArea", "QC"}
time_before_keyword = {"Logfile", "TgtPos", "QC-Data", "QC-Result"}


def parse_family(filename):
    """
    Determine the file category encoded in a print output filename.

    Searches the filename for one of the known category keywords used
    by the Scienion printer software.

    Parameters
    ----------
    filename : str
        The filename to search, e.g.
        ``"1_print103_lyt0run1_20240923_18_AutoDrop_150219_Ok.jpg"``.

    Returns
    -------
    str or None
        One of ``"AutoDrop"``, ``"ScanArea"``, ``"QC"``, ``"QC-Data"``,
        ``"QC-Result"``, ``"Logfile"``, ``"TgtPos"``, or None if no
        known keyword is found in the filename.

    Examples
    --------
    >>> parse_family("1_print103_lyt0run1_20240923_18_AutoDrop_150219_Ok.jpg")
    'AutoDrop'
    >>> parse_family("some_totally_unrelated_file.txt")
    """
    match = CATEGORY_PATTERN.search(filename)
    if match:
        return match.group(1)
    else:
        return None


def extract_helper(pattern, filename):
    """
    Search a filename with a compiled regex pattern and return the match.

    Parameters
    ----------
    pattern : re.Pattern
        A compiled regular expression with exactly one capturing group.
    filename : str
        The filename to search.

    Returns
    -------
    str or None
        The text captured by the pattern's first group, or None if the
        pattern does not match anywhere in the filename.
    """
    match = pattern.search(filename)
    if match:
        return match.group(1)
    else:
        return None


def parse_structural_fields(filename):
    """
    Extract structural metadata fields encoded in a print output filename.

    Parses the print job id, layout, run, date, session index, and
    event time out of the filename. The position of the time field
    relative to the category keyword differs by file category (some
    categories place it after the keyword, others before), so this
    function first determines the category via `parse_family` in order
    to pick the correct time pattern.

    Parameters
    ----------
    filename : str
        The filename to parse.

    Returns
    -------
    dict
        Dictionary with keys ``"print_id"``, ``"lyt"``, ``"run"``,
        ``"date"``, ``"index"``, and ``"time"``. Any field that could
        not be parsed is set to None.

    Examples
    --------
    >>> parse_structural_fields(
    ...     "1_print103_lyt0run1_20240923_18_AutoDrop_150219_Ok.jpg"
    ... )
    {'print_id': 'print103', 'lyt': 'lyt0', 'run': 'run1',
     'date': '20240923', 'index': '18', 'time': '150219'}
    """
    family = parse_family(filename)

    fields = {
        "print_id": extract_helper(print_id, filename),
        "lyt": extract_helper(lyt_, filename),
        "run": extract_helper(run_, filename),
        "date": extract_helper(date_, filename),
        "index": extract_helper(index_, filename),
        "time": None,
    }

    if family in time_after_keyword:
        time_pattern = re.compile(rf"{re.escape(family)}_(\d+)_")
        fields["time"] = extract_helper(time_pattern, filename)
    elif family in time_before_keyword:
        time_pattern = re.compile(rf"_(\d+)_{re.escape(family)}")
        fields["time"] = extract_helper(time_pattern, filename)

    return fields


def parse_date(date_str):
    """
    Convert an 8-digit date string into a date object.

    Parameters
    ----------
    date_str : str or None
        Date string in ``YYYYMMDD`` format, or None.

    Returns
    -------
    datetime.date or None
        The parsed date, or None if `date_str` is None or does not
        match the expected format.
    """
    if date_str is None:
        return None
    try:
        return datetime.strptime(date_str, "%Y%m%d").date()
    except ValueError:
        return None


def parse_time(time_str):
    """
    Convert a time string into a time object.

    The first 6 digits are interpreted as ``HHMMSS``. An optional 7th
    digit, present for some file categories (e.g. ``ScanArea``),
    represents tenths of a second and is converted to microseconds.

    Parameters
    ----------
    time_str : str or None
        Time string, 6 or 7 digits, or None.

    Returns
    -------
    datetime.time or None
        The parsed time, or None if `time_str` is None or does not
        match the expected format.
    """
    if time_str is None:
        return None
    try:
        result = datetime.strptime(time_str[:6], "%H%M%S").time()
        if len(time_str) >= 7:
            tenths = int(time_str[6])
            result = result.replace(microsecond=tenths * 100000)
        return result
    except ValueError:
        return None
