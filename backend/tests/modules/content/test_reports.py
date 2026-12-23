"""
Module: tests/modules/content/test_reports.py
Layer: Test
Purpose: How `reports` rows become the reports page.

Dependencies: none
Called by: pytest
Calls: girvak/modules/content/reports.py
"""

from __future__ import annotations

from girvak.infra.airtable.client import AirtableRecord
from girvak.modules.content import reports, seeds


def _build(*rows: dict[str, object]):  # type: ignore[no-untyped-def]
    records = [AirtableRecord(id=f"rec{i}", fields=row) for i, row in enumerate(rows)]
    return reports.build(seeds.reports(), records)


def test_newest_first_with_undated_reports_last() -> None:
    url = "https://example.org/a"
    content = _build(
        {"name": "old", "year": "2015", "type": "impact", "url_tr": url},
        {"name": "undated", "url_tr": url},
        {"name": "new", "year": "2025", "type": "annual report", "url_eng": url},
    )

    assert [item.title for item in content.items] == ["new", "old", "undated"]
    assert content.years == ["2025", "2015"]
    assert [kind.label for kind in content.types] == ["annual reports", "impact"]


def test_a_report_without_a_usable_file_is_left_out() -> None:
    content = _build({"name": "empty"}, {"name": "bad", "url_tr": "javascript:alert(1)"})

    assert content.items == []


def test_a_missing_language_stays_empty() -> None:
    (item,) = _build({"name": "a", "type": "insight", "url_tr": "https://example.org"}).items

    assert (item.url_en, item.type_label) == ("", "insights")
