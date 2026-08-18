"""
Tests for printcrawler.parser.

These tests only exercise the filename-parsing functions, since those
take plain strings and don't depend on any real files being present.
Crawler behavior against a real directory is validated separately,
outside the committed test suite, since real print run data isn't
checked into version control (see .gitignore).
"""

from datetime import date, time

from printcrawler.parser import (
    parse_family,
    parse_structural_fields,
    parse_date,
    parse_time,
)


def test_parse_family_known_categories():
    assert parse_family(
        "1_print103_lyt0run1_20240923_18_AutoDrop_150219_Ok.jpg"
    ) == "AutoDrop"
    assert parse_family(
        "print103_lyt0run1_20240919_6_ScanArea_1642249_Tgt3Fld1FrameIndex1_1.jpg"
    ) == "ScanArea"
    assert parse_family(
        "print103_lyt0run1_20240922_13_QC_1438295_Tgt3Frame1.jpg"
    ) == "QC"
    assert parse_family(
        "print103_lyt0run1_20240922_13_143810_QC-Data.txt"
    ) == "QC-Data"
    assert parse_family(
        "print103_lyt0run1_20240922_13_143810_QC-Result.txt"
    ) == "QC-Result"
    assert parse_family(
        "print103_lyt0run1_20240919_7_164909_Logfile.log"
    ) == "Logfile"
    assert parse_family(
        "print103_lyt0run1_20240919_7_164909_TgtPos.txt"
    ) == "TgtPos"


def test_parse_family_no_match_returns_none():
    assert parse_family("some_totally_unrelated_file.txt") is None


def test_parse_structural_fields_autodrop():
    fields = parse_structural_fields(
        "1_print103_lyt0run1_20240923_18_AutoDrop_150219_Ok.jpg"
    )
    assert fields == {
        "print_id": "print103",
        "lyt": "lyt0",
        "run": "run1",
        "date": "20240923",
        "index": "18",
        "time": "150219",
    }


def test_parse_structural_fields_logfile_time_before_keyword():
    fields = parse_structural_fields(
        "print103_lyt0run1_20240919_7_164909_Logfile.log"
    )
    assert fields["time"] == "164909"
    assert fields["index"] == "7"


def test_parse_structural_fields_no_match_returns_all_none():
    fields = parse_structural_fields("some_totally_unrelated_file.txt")
    assert all(value is None for value in fields.values())


def test_parse_date_valid():
    assert parse_date("20240923") == date(2024, 9, 23)


def test_parse_date_none_input():
    assert parse_date(None) is None


def test_parse_time_six_digits():
    assert parse_time("150219") == time(15, 2, 19)


def test_parse_time_seven_digits_tenths_of_second():
    assert parse_time("1642249") == time(16, 42, 24, 900000)


def test_parse_time_none_input():
    assert parse_time(None) is None
