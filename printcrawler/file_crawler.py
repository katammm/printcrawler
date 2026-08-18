"""
Directory crawling and data model for Scienion print run output.

This module builds a catalog of every file in a print run directory,
combining filesystem facts (path, size, extension) with metadata
parsed from filenames (see :mod:`printcrawler.parser`).
"""

from pathlib import Path

import pandas as pd

from .parser import parse_family, parse_structural_fields, parse_date, parse_time


class PrintFile:
    """
    A descriptive record of a single file within a print run directory.

    Instances are normally created by `PrintRun`, not directly.

    Parameters
    ----------
    path : pathlib.Path
        Full path to the file.
    filename : str
        The file's name, e.g. ``"1_print103_lyt0run1_..._Ok.jpg"``.
    extension : str
        Lowercase file extension without the leading dot, e.g. ``"jpg"``.
    size : int
        File size in bytes.
    subdirectory : str
        Name of the run subfolder the file is nested in, or ``"N/A"``
        if the file sits directly in the print run's root directory
        (e.g. manual-mode calibration files).
    family : str
        The file category, as returned by `printcrawler.parser.parse_family`.
    print_id : str
        Print job identifier parsed from the filename, e.g. ``"print103"``.
    lyt : str
        Layout identifier parsed from the filename, e.g. ``"lyt0"``.
    run : str
        Run identifier parsed from the filename, e.g. ``"run1"``.
    date : datetime.date or None
        Event date parsed from the filename.
    index : str
        Session index parsed from the filename.
    time : datetime.time or None
        Event time parsed from the filename.

    Attributes
    ----------
    path : pathlib.Path
    filename : str
    extension : str
    size : int
    subdirectory : str
    family : str
    print_id : str
    lyt : str
    run : str
    date : datetime.date or None
    index : str
    time : datetime.time or None
    """

    def __init__(self, path, filename, extension, size, subdirectory,
                 family, print_id, lyt, run, date, index, time):
        self.path = path
        self.filename = filename
        self.extension = extension
        self.size = size
        self.subdirectory = subdirectory
        self.family = family
        self.print_id = print_id
        self.lyt = lyt
        self.run = run
        self.date = date
        self.index = index
        self.time = time


class PrintRun:
    """
    Crawls a print run directory and builds a catalog of its files.

    Parameters
    ----------
    root_path : str or pathlib.Path
        Path to the print run directory to crawl.

    Attributes
    ----------
    root_path : pathlib.Path
        The crawled directory's root path.
    files : list of PrintFile
        One `PrintFile` record per file found under `root_path`.

    Examples
    --------
    >>> run = PrintRun("path/to/print103")
    >>> len(run.files)
    6273
    """

    def __init__(self, root_path):
        self.root_path = Path(root_path)
        self.files = []

        for path in self.root_path.rglob("*"):
            if path.is_file():
                filename = path.name
                extension = path.suffix.lstrip(".").lower()
                size = path.stat().st_size

                relative_parts = path.relative_to(self.root_path).parts

                if len(relative_parts) == 1:
                    subdirectory = "N/A"
                else:
                    subdirectory = relative_parts[0]

                family = parse_family(filename)
                structural_fields = parse_structural_fields(filename)

                pf = PrintFile(
                    path=path,
                    filename=filename,
                    extension=extension,
                    size=size,
                    subdirectory=subdirectory,
                    family=family or "N/A",
                    print_id=structural_fields["print_id"] or "N/A",
                    lyt=structural_fields["lyt"] or "N/A",
                    run=structural_fields["run"] or "N/A",
                    date=parse_date(structural_fields["date"]),
                    index=structural_fields["index"] or "N/A",
                    time=parse_time(structural_fields["time"]),
                )

                self.files.append(pf)

    def to_df(self, columns=None):
        """
        Convert the crawled files into a pandas DataFrame.

        Parameters
        ----------
        columns : list of str, optional
            Attribute names to include as columns. If None, all
            attributes are included.

        Returns
        -------
        pandas.DataFrame
            One row per file, indexed by a short, human-readable id
            (see `unique_ids`).
        """
        all_columns = ["path", "filename", "extension", "size",
                        "subdirectory", "family", "print_id", "lyt", "run",
                        "date", "index", "time"]
        selected = columns if columns else all_columns

        ids = unique_ids(self.files)

        records = []
        for f in self.files:
            record = {"id": ids[f]}
            for col in selected:
                record[col] = getattr(f, col)
            records.append(record)
        return pd.DataFrame(records).set_index("id")


def unique_ids(files):
    """
    Assign a short, readable, and stable id to each file.

    Files are sorted by ``(date, time, extension)`` before numbering,
    so that the same file receives the same id on every run regardless
    of filesystem traversal order. Ids are numbered within each file
    category and zero-padded to a consistent width, e.g. ``aud0001``.

    Parameters
    ----------
    files : list of PrintFile
        The files to assign ids to.

    Returns
    -------
    dict
        Mapping of each `PrintFile` object to its assigned id string.
    """

    def sort_key(f):
        return (f.date is None, f.date, f.time is None, f.time, f.extension)

    sorted_files = sorted(files, key=sort_key)

    # count total files per family, to know how many digits to pad to
    totals = {}
    for f in sorted_files:
        totals[f.family] = totals.get(f.family, 0) + 1
    widths = {family: len(str(total)) for family, total in totals.items()}

    short_names = {
        "AutoDrop": "aud",
        "ScanArea": "sca",
        "QC": "qc",
        "QC-Data": "qcd",
        "QC-Result": "qcr",
        "Logfile": "log",
        "TgtPos": "tgt",
    }

    counters = {}
    ids = {}
    for f in sorted_files:
        family = f.family
        counters[family] = counters.get(family, 0) + 1
        n = counters[family]
        width = widths.get(family, len(str(n)))
        short = short_names.get(family, family)
        ids[f] = f"{short}{n:0{width}d}"
    return ids
