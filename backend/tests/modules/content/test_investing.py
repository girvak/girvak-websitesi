"""
Module: tests/modules/content/test_investing.py
Layer: Test
Purpose: How `founderone` rows become the investing page.

Dependencies: none
Called by: pytest
Calls: girvak/modules/content/investing.py
"""

from __future__ import annotations

from girvak.infra.airtable.client import AirtableRecord
from girvak.modules.content import investing, seeds
from girvak.modules.content.fragments import Fragments


def _table(*rows: dict[str, object]) -> Fragments:
    return Fragments([AirtableRecord(id=f"rec{i}", fields=row) for i, row in enumerate(rows)], {})


def test_an_empty_table_keeps_the_seed() -> None:
    assert investing.build(seeds.investing(), _table(), _table()) == seeds.investing()


def test_figures_keep_the_way_the_editor_wrote_them() -> None:
    page = _table(
        {"name": "founderone_impact_2", "text": "$54.4M\nimpact\n"},
        {"name": "founderone_impact_1", "text": "278,568\npeople fed\n", "hover text": "up."},
        {"name": "founderone_impact_3", "text": "%42\nfemale founders"},
        {"name": "founderone_impact_headline", "text": "at a glance"},
    )

    first, second, third = investing.build(seeds.investing(), page, _table()).impact

    assert (first.count, first.grouped, first.desc, first.color) == (278568, True, "up.", "teal")
    assert (second.prefix, second.count, second.decimals, second.suffix) == ("$", 54.4, 1, "M")
    assert (third.prefix, third.count, third.col) == ("%", 42, 3)


def test_the_words_before_the_comma_are_accented() -> None:
    page = _table({"name": "founderone_about_headline", "text": "Backing impact, early.\n"})

    content = investing.build(seeds.investing(), page, _table())

    assert (content.hero_accent, content.hero_rest) == ("Backing impact", ", early.")


def test_a_partner_takes_its_logo_and_link_from_the_partner_table() -> None:
    page = _table({"name": "founderone_about_headline", "text": "A, b."})
    partner = _table(
        {
            "organization": "Türkiye Bilişim Vakfı",
            "link": "https://example.org",
            "positive_logo": [
                {"id": "att1", "url": "https://v5.airtableusercontent.com/x", "filename": "a.svg"}
            ],
        }
    )

    (shown,) = investing.build(seeds.investing(), page, partner).partners

    assert shown.href == "https://example.org"
    assert shown.logo.startswith("https://v5.airtableusercontent.com/")
